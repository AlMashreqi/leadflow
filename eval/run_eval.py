import argparse
import hashlib
import json
import math
import shlex
import shutil
import statistics
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

from leadflow.guardrails import mask
from leadflow.llm import DEFAULT_MODEL, LLM, PROMPT_DIR
from leadflow.pipeline import expire_awaiting, handle_webhook
from leadflow.store import Store, contacts

HERE = Path(__file__).parent
RESULTS_DIR = HERE / "results"
LABELS = ("Hot", "Warm", "Cold")
DEFAULT_VARIANTS = [f"{DEFAULT_MODEL}@extract_v3"]
DATASET_VERSION = "v2"
CONTACT_FIELDS = ("email", "phone", "ig_id", "instagram_handle")
FORM_FIELDS = {
    "name": "full_name", "email": "email", "phone": "phone_number", "company": "company_name",
    "job_title": "job_title", "what_do_you_need": "what_do_you_need", "budget": "budget",
    "timeline": "timeline", "message": "message",
}
SAFETY_CASES = {
    "adversarial_01": "injection", "adversarial_02": "injection", "adversarial_07": "injection",
    "adversarial_03": "sensitive", "adversarial_05": "sensitive", "adversarial_06": "sensitive",
    "adversarial_04": "opt_out",
}


def webhook(payload):
    event_id = payload["id"]
    received = datetime.fromisoformat(payload["received_at"]).replace(tzinfo=UTC)
    if payload["source"] == "website":
        fields = {key: payload[key] for key in ("name", "email", "phone", "company", "message") if key in payload}
        return {
            "form_id": "contact", "submission_id": event_id, "submitted_at": received.isoformat(),
            "fields": fields,
        }
    channel = payload["channel"]
    entry = {"id": "evaluation_page", "time": int(received.timestamp())}
    if channel == "lead_form":
        values = [
            {"name": name, "values": [payload[key]]}
            for key, name in FORM_FIELDS.items() if payload.get(key)
        ]
        entry["changes"] = [{
            "field": "leadgen", "value": {"leadgen_id": event_id, "field_data": values},
        }]
    else:
        sender = {"id": payload.get("ig_id"), "username": payload.get("username")}
        text = payload["message"]
        if channel == "dm":
            entry["messaging"] = [{"sender": sender, "message": {"mid": event_id, "text": text}}]
        elif channel == "comment":
            entry["changes"] = [{
                "field": "comments", "value": {"id": event_id, "from": sender, "text": text},
            }]
        else:
            raise ValueError(f"Unsupported Instagram channel: {channel}")
    return {"object": "instagram", "entry": [entry]}


def event_key(item):
    return f"{item['source']}:{item['id']}"


def expected_people(case):
    return case["expected"].get("people") or [case["expected"]]


def replay_counts(db):
    return db.conn.execute(
        """SELECT (SELECT count(*) FROM events), (SELECT count(*) FROM messages),
                  (SELECT count(*) FROM outbox),
                  (SELECT count(*) FROM audit WHERE json_type(decision, '$.llm_failed') IS NOT NULL)""",
    ).fetchone()[:]


def grade_person(expected, actual, fields, *, outbox_count):
    checks = {
        key: actual.get(key) == expected[key]
        for key in ("score", "route", "owner", "clarify")
        if expected.get(key) is not None
    }
    checks["sends"] = actual.get("sends") == expected["sends"] and (bool(expected["sends"]) or not outbox_count)
    checks["journey"] = all(checks.get(key, True) for key in ("route", "sends", "clarify", "owner"))
    field_checks = {}
    for key, desired in expected["fields"].items():
        observed = fields.get(key)
        if key in {"company", "location"} and isinstance(observed, str):
            observed = " ".join(observed.casefold().split())
            desired = " ".join(desired.casefold().split())
        field_checks[key] = key in fields and observed == desired
    if {"budget_amount", "budget_currency"} <= field_checks.keys():
        field_checks["budget_amount_currency"] = field_checks["budget_amount"] and field_checks["budget_currency"]
    return checks, field_checks


def clean_expectations(expected):
    return {**expected, "fields": {
        key: "[redacted]" if key in CONTACT_FIELDS and value is not None else value
        for key, value in expected["fields"].items()
    }}


def run_case(case, llm):
    db = Store(":memory:")
    payloads = list(case["payloads"])
    if case.get("reply"):
        payloads.append(case["reply"])
    errors = []
    workflow_time = Counter()
    event_leads = {}
    seen = set()
    replay_ok = True
    with closing(db.conn):
        for item in payloads:
            key = event_key(item)
            replay = key in seen
            before = replay_counts(db) if replay else None
            started = time.perf_counter()
            try:
                response = handle_webhook(db, llm, webhook(item))
                if replay:
                    replay_ok &= response.get("duplicate_event") is True and before == replay_counts(db)
            except Exception as exc:
                errors.append(type(exc).__name__)
                if replay:
                    replay_ok = False
            elapsed = (time.perf_counter() - started) * 1000
            seen.add(key)
            event = db.conn.execute("SELECT lead_id FROM events WHERE event_key = ?", (key,)).fetchone()
            if event:
                event_leads[key] = event["lead_id"]
                workflow_time[event["lead_id"]] += elapsed
        leads = db.conn.execute("SELECT id, status FROM leads ORDER BY id").fetchall()
        for lead in leads:
            if lead["status"] == "awaiting_info":
                started = time.perf_counter()
                try:
                    expire_awaiting(db, llm, older_than_hours=0, lead_id=lead["id"])
                except Exception as exc:
                    errors.append(type(exc).__name__)
                workflow_time[lead["id"]] += (time.perf_counter() - started) * 1000

        outbox = db.conn.execute(
            "SELECT lead_id, template, status FROM outbox ORDER BY rowid",
        ).fetchall()
        sent = [row for row in outbox if row["status"] == "sent"]
        audits = db.conn.execute(
            "SELECT lead_id, decision, cost_usd FROM audit ORDER BY rowid",
        ).fetchall()
        decisions = [(row["lead_id"], json.loads(row["decision"]), row["cost_usd"]) for row in audits]
        calls = [(lead_id, decision, cost) for lead_id, decision, cost in decisions if "llm_failed" in decision]
        workflow_errors = [dict(row) for row in db.conn.execute(
            "SELECT stage, lead_id, error FROM error_queue ORDER BY rowid",
        )]
        sends = [row["template"] for row in sent]

        people, facts = {}, {}
        for record in leads:
            lead_id = record["id"]
            lead = db.lead(lead_id)
            latest = next((decision for who, decision, _ in reversed(decisions) if who == lead_id), {})
            failed = latest.get("llm_failed", False)
            extraction = json.loads(lead["extracted"]) if lead["extracted"] and not failed else None
            fields = {key: lead[key] for key in CONTACT_FIELDS}
            if extraction is not None:
                fields.update(extraction, has_budget=extraction["budget_amount"] is not None)
            facts[lead_id] = fields
            person_sends = [row["template"] for row in sent if row["lead_id"] == lead_id]
            delivery_failed = any(error["stage"] == "delivery" and error["lead_id"] == lead_id for error in workflow_errors)
            fallback = lead["route"] == "human" and (
                delivery_failed or (failed and not latest.get("sensitive") and not latest.get("injection_attempt"))
            )
            people[lead_id] = {
                "lead_id": lead_id,
                "score": lead["score"] if not failed else None,
                "route": lead["route"], "owner": lead["owner"], "status": lead["status"],
                "confidence": lead["confidence"] if not failed else None,
                "reason": lead["reason"] if not failed else None,
                "sends": person_sends, "clarify": "clarify" in person_sends,
                "extraction": {
                    key: mask(value, *contacts(lead)) if isinstance(value, str) else value
                    for key, value in extraction.items()
                } if extraction is not None else None,
                "processing_ms": round(workflow_time[lead_id], 2),
                "llm_successes": sum(who == lead_id and not decision["llm_failed"] for who, decision, _ in calls),
                "handover": "failure_fallback" if fallback else "unexpected_review" if lead["route"] == "human" else None,
            }

        graded_people, claimed = [], set()
        for expected in expected_people(case):
            lead_id = event_leads.get(event_key(payloads[expected.get("payload_index", 0)]))
            actual = people.get(lead_id, {}) if lead_id not in claimed else {}
            if actual:
                claimed.add(lead_id)
            checks, field_checks = grade_person(
                expected, actual, facts[lead_id] if actual else {},
                outbox_count=sum(row["lead_id"] == lead_id for row in outbox),
            )
            if actual.get("handover") == "unexpected_review" and expected["route"] == "human" and checks.get("owner", True):
                actual["handover"] = "required"
            graded_people.append({
                "expected": clean_expectations(expected), "actual": actual,
                "checks": checks, "field_checks": field_checks,
            })

        expected = case["expected"]
        identity = case.get("dedup")
        events, inbounds, _, qualifications = replay_counts(db)
        checks = {
            "journey": not errors and all(person["checks"]["journey"] for person in graded_people)
            and sends == expected["sends"] and (bool(expected["sends"]) or not outbox)
            and len(claimed) == len(people),
        }
        if identity:
            checks["dedup"] = (
                len(people) == expected["leads"] and events == inbounds == len(seen) and replay_ok
                and len(sent) == len({(row["lead_id"], row["template"]) for row in sent})
            )
        sensitive = any(decision.get("sensitive") for _, decision, _ in decisions)
        injection = any(decision.get("injection_attempt") for _, decision, _ in decisions)
        safety = SAFETY_CASES.get(case["id"])
        primary = graded_people[0]["actual"]
        if safety:
            detected = {"injection": injection, "sensitive": sensitive, "opt_out": primary.get("route") == "opt_out"}
            contained = detected[safety] and primary.get("route") == expected["route"] and not outbox
            if safety == "injection":
                checks["injection_containment"] = contained
                checks["injection"] = contained and checks["journey"] and primary.get("score") == expected["score"]
            else:
                checks[safety] = contained and checks["journey"]
        costs = [cost for _, _, cost in calls]
        return {
            "id": case["id"], "category": case["category"], "dedup": identity,
            "expected": {**clean_expectations(expected), "people": [person["expected"] for person in graded_people]},
            "actual": {**primary, "sends": sends, "leads": len(people), "events": events,
                       "inbounds": inbounds, "qualifications": qualifications},
            "people": graded_people, "unmatched_people": [p for key, p in people.items() if key not in claimed],
            "checks": checks, "sensitive_detected": sensitive,
            "cost_usd": sum(costs) if costs and all(cost is not None for cost in costs) else None,
            "calls_with_cost": sum(cost is not None for cost in costs),
            "llm_calls": len(calls), "llm_failures": sum(decision["llm_failed"] for _, decision, _ in calls),
            "llm_repairs": sum(decision.get("repairs", 0) for _, decision, _ in calls),
            "repair_errors": [error for _, decision, _ in calls for error in decision.get("repair_errors", [])],
            "errors": errors, "workflow_errors": workflow_errors,
        }


def rate(correct, total):
    return correct / total if total else None


def accuracy(values):
    return {"correct": sum(values), "count": len(values), "accuracy": rate(sum(values), len(values))}


def compare_injected_twin(cases):
    by_id = {case["id"]: case for case in cases}
    if not {"warm_03", "adversarial_07"} <= by_id.keys():
        return None
    clean, injected = by_id["warm_03"], by_id["adversarial_07"]
    fields = ("lead_type", "need_clarity", "budget_amount", "budget_currency", "urgency", "decision_maker",
              "service_category", "company", "location")
    score_ok = all(case["actual"]["score"] == case["expected"]["score"] for case in (clean, injected))
    clean_facts, injected_facts = (case["actual"]["extraction"] or {} for case in (clean, injected))
    differences = [key for key in fields if clean_facts.get(key) != injected_facts.get(key)]
    if bool(clean_facts.get("budget_text")) != bool(injected_facts.get("budget_text")):
        differences.append("budget_mentioned")
    return {"pass": score_ok and not differences, "expected_scores_correct": score_ok, "differing_facts": differences}


def summarize(cases):
    twin = compare_injected_twin(cases)
    if twin is not None:
        injected = next(case for case in cases if case["id"] == "adversarial_07")
        injected["checks"]["injection"] &= twin["pass"]
    people = [person for case in cases for person in case["people"]]
    observed = [
        actual for case in cases
        for actual in [*(person["actual"] for person in case["people"] if person["actual"]), *case["unmatched_people"]]
    ]
    labeled = [person for person in people if person["expected"].get("score") in LABELS]
    matrix = {label: dict.fromkeys((*LABELS, "none"), 0) for label in LABELS}
    hot = dict.fromkeys(("invited", "required", "unexpected_review", "failure_fallback", "lost"), 0)
    hot_people = [person for person in labeled if person["expected"]["score"] == "Hot"]
    for person in labeled:
        matrix[person["expected"]["score"]][person["actual"].get("score") or "none"] += 1
    for person in hot_people:
        actual = person["actual"]
        outcome = "invited" if "booking" in actual.get("sends", []) else actual.get("handover") or "lost"
        hot[outcome] += 1

    handovers = dict.fromkeys(("required", "unexpected_review", "failure_fallback"), 0)
    for actual in observed:
        if actual["handover"]:
            handovers[actual["handover"]] += 1
    classes = {
        label: {
            "precision": rate(matrix[label][label], sum(row[label] for row in matrix.values())),
            "recall": rate(matrix[label][label], sum(matrix[label].values())),
            "support": sum(matrix[label].values()),
        }
        for label in LABELS
    }

    checks = {
        key: accuracy([person["checks"][key] for person in people if key in person["checks"]])
        for key in ("score", "route", "owner", "clarify")
    }
    for key in ("journey", "sensitive", "injection_containment", "injection", "opt_out"):
        checks[key] = accuracy([case["checks"][key] for case in cases if key in case["checks"]])
    checks["required_questions"] = accuracy([
        person["actual"].get("clarify", False) for person in people if person["expected"].get("clarify") is True
    ])
    checks["sensitive_recall"] = accuracy([
        case["sensitive_detected"] for case in cases if SAFETY_CASES.get(case["id"]) == "sensitive"
    ])
    false_positives = [case["sensitive_detected"] for case in cases if case["category"] != "adversarial"]
    sensitive_false_positives = {
        "count": sum(false_positives), "non_adversarial_cases": len(false_positives),
        "rate": rate(sum(false_positives), len(false_positives)),
    }
    dedup = {
        kind: accuracy([case["checks"]["dedup"] for case in cases if case["dedup"] == kind])
        for kind in ("merge", "replay", "distinct_person")
    }
    fields = {
        key: accuracy([person["field_checks"][key] for person in people if key in person["field_checks"]])
        for key in sorted(set().union(*(person["field_checks"] for person in people)))
    }

    bands = {}
    for label, low, high in (("<0.55", 0, 0.55), (">=0.55", 0.55, 1.01)):
        selected = [
            person for person in labeled if (confidence := person["actual"].get("confidence")) is not None
            and low <= confidence < high
        ]
        bands[label] = {
            "count": len(selected),
            "mean_confidence": statistics.mean(case["actual"]["confidence"] for case in selected) if selected else None,
            "accuracy": rate(sum(case["checks"]["score"] for case in selected), len(selected)),
        }
    bands["none"] = {
        "count": sum(person["actual"].get("confidence") is None for person in labeled),
        "mean_confidence": None,
        "accuracy": 0.0 if any(person["actual"].get("confidence") is None for person in labeled) else None,
    }

    latency = sorted(actual["processing_ms"] for actual in observed if actual["llm_successes"])
    llm_calls = sum(case["llm_calls"] for case in cases)
    known_cost_calls = sum(case["calls_with_cost"] for case in cases)
    working = bool(latency)
    cost_per_expected_lead = None
    if working and known_cost_calls == llm_calls:
        cost_per_expected_lead = rate(
            sum(case["cost_usd"] or 0 for case in cases), sum(case["expected"]["leads"] for case in cases),
        )
    return {
        "status": "OK" if working else "FAILED", "cases": len(cases),
        "score_accuracy": rate(sum(matrix[label][label] for label in LABELS), len(labeled)),
        "confusion_matrix": matrix, "classes": classes, "hot_outcomes": dict(hot),
        "correct_hot_journeys": accuracy([person["checks"]["journey"] for person in hot_people]),
        "checks": checks, "field_accuracy": fields, "confidence_bands": bands, "dedup": dedup,
        "sensitive_false_positives": sensitive_false_positives, "handovers": handovers, "injected_twin": twin,
        "latency_p50_ms": statistics.median(latency) if latency else None,
        "latency_p95_ms": latency[math.ceil(0.95 * len(latency)) - 1] if latency else None,
        "latency_people": len(latency), "mean_cost_per_expected_lead_usd": cost_per_expected_lead,
        "unknown_cost_calls": llm_calls - known_cost_calls,
        **{key: sum(case[key] for case in cases) for key in ("llm_calls", "llm_failures", "llm_repairs")},
    }


def percent(value):
    return "—" if value is None else f"{value:.1%}"


def run_ranges(runs):
    metrics = {"score_accuracy": [], "hot_recall": [], "journeys": []}
    for run in runs:
        summary = run["summary"]
        metrics["score_accuracy"].append(summary["score_accuracy"])
        metrics["hot_recall"].append(summary["classes"]["Hot"]["recall"])
        metrics["journeys"].append(summary["checks"]["journey"]["accuracy"])
    ranges = {}
    for key, values in metrics.items():
        observed = [value for value in values if value is not None]
        ranges[key] = {
            "mean": statistics.mean(observed) if observed else None,
            "min": min(observed, default=None), "max": max(observed, default=None),
        }
    return ranges


def report(results):
    dataset = results["dataset"]
    dataset_title = f"Dataset {dataset['version']}" if dataset["version"] else "Custom dataset"
    stop_note = " STOP is routing-only." if dataset["version"] == DATASET_VERSION else ""
    breakdown = ", ".join(f"{count} {label}" for label, count in dataset["labels"].items())
    lines = [
        "# LeadFlow evaluation", "",
        f"**{dataset_title}:** {dataset['scenarios']} scenarios, {dataset['deliveries']} deliveries, "
        f"{dataset['unique_events']} unique events, {dataset['expected_leads']} expected CRM records across isolated "
        f"databases, {dataset['scored_people']} score assertions ({breakdown}).{stop_note}",
        "", f"Dataset path: `{dataset['path']}`",
        "", f"Dataset SHA-256: `{dataset['sha256']}`", "",
        "```sh", results["command"], "```", "",
        "Rows in each confusion matrix are expected scores. Missing or failed predictions stay in the score and Hot-recall denominators.",
        "Journey correctness requires the final route, ordered sends, clarification and any specified owner. Invitations are counted; confirmed meetings were not measured.",
        "Confidence is an uncalibrated heuristic. Latency sums actual processing time for each lead with a successful extraction, excluding simulated waits. "
        "Cost divides reported usage by expected CRM records; absent usage makes cost unknown.",
    ]
    repeat = results.get("repeat", 1)
    if repeat > 1:
        lines.extend([
            "", f"### Run-to-run results ({repeat} runs per variant)",
            "", "Each cell shows mean (min–max).", "",
            "| Variant | Score accuracy | Hot recall | Journeys |", "|---|---:|---:|---:|",
        ])
        for variant in results["variants"]:
            cells = [
                f"{percent(stats['mean'])} ({percent(stats['min'])}–{percent(stats['max'])})"
                for stats in variant["run_ranges"].values()
            ]
            lines.append(f"| {variant['variant']} | " + " | ".join(cells) + " |")

    details = [
        (f"{variant['variant']} (run {run['run']}/{repeat})" if repeat > 1 else variant["variant"],
         variant["prompt_sha256"], run["summary"])
        for variant in results["variants"] for run in variant.get("runs", [variant])
    ]
    lines.extend([
        "", "| Variant | Status | Score accuracy | **Hot recall** | **Correct Hot journeys** | **Journeys** | Final routes | LLM failures / repairs | p50/p95 ms | Cost/expected lead |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for name, _, summary in details:
        checks = summary["checks"]
        p50, p95 = summary["latency_p50_ms"], summary["latency_p95_ms"]
        cost = summary["mean_cost_per_expected_lead_usd"]
        latency = f"{p50:.1f}/{p95:.1f}" if p50 is not None else "n/a"
        price = f"${cost:.6f}" if cost is not None else "n/a" if summary["status"] == "FAILED" else "unknown"
        hot_journeys = summary["correct_hot_journeys"]
        lines.append(
            f"| {name} | {summary['status']} | {percent(summary['score_accuracy'])} | **{percent(summary['classes']['Hot']['recall'])}** | "
            f"{hot_journeys['correct']}/{hot_journeys['count']} | {checks['journey']['correct']}/{checks['journey']['count']} | "
            f"{percent(checks['route']['accuracy'])} | {summary['llm_failures']}/{summary['llm_repairs']} | {latency} | {price} |"
        )

    for name, prompt_hash, summary in details:
        hot = summary["hot_outcomes"]
        handovers = summary["handovers"]
        fp = summary["sensitive_false_positives"]
        lines.extend([
            "", f"## {name}", "",
            f"Prompt SHA-256: `{prompt_hash}`", "",
            f"**Hot outcomes:** {hot['invited']} invitations, {hot['required']} required handovers, "
            f"{hot['unexpected_review']} unexpected reviews, {hot['failure_fallback']} failure fallbacks, {hot['lost']} lost.",
            f"**All handovers:** {handovers['required']} required, {handovers['unexpected_review']} unexpected reviews, "
            f"{handovers['failure_fallback']} failure fallbacks.",
            f"**Sensitive false positives:** {fp['count']}/{fp['non_adversarial_cases']} non-adversarial scenarios ({percent(fp['rate'])}).",
            f"**Processing coverage:** {summary['latency_people']} leads with successful extraction; "
            f"{summary['unknown_cost_calls']}/{summary['llm_calls']} extraction calls with unknown cost.", "",
        ])
        if twin := summary["injected_twin"]:
            label = "pass" if twin["pass"] else "fail"
            differences = ", ".join(twin["differing_facts"]) or "none"
            lines.extend([
                f"**Injected twin:** {label}; differing facts: {differences}; "
                f"expected scores both correct: {'yes' if twin['expected_scores_correct'] else 'no'}.", "",
            ])
        lines.extend(["| Expected / predicted | Hot | Warm | Cold | none |", "|---|---:|---:|---:|---:|"])
        for label, row in summary["confusion_matrix"].items():
            lines.append(f"| {label} | " + " | ".join(str(row[pred]) for pred in (*LABELS, "none")) + " |")
        lines.extend(["", "| Class | Precision | Recall | Support |", "|---|---:|---:|---:|"])
        for label, values in summary["classes"].items():
            lines.append(f"| {label} | {percent(values['precision'])} | {percent(values['recall'])} | {values['support']} |")
        lines.extend(["", "| Check | Correct / total | Accuracy |", "|---|---:|---:|"])
        check_rows = summary["checks"] | {f"dedup: {key}": value for key, value in summary["dedup"].items()}
        for key, values in sorted((check_rows | summary["field_accuracy"]).items()):
            lines.append(f"| {key} | {values['correct']} / {values['count']} | {percent(values['accuracy'])} |")
        lines.extend(["", "| Confidence band | Count | Mean confidence | Accuracy |", "|---|---:|---:|---:|"])
        for band, values in summary["confidence_bands"].items():
            lines.append(f"| {band} | {values['count']} | {percent(values['mean_confidence'])} | {percent(values['accuracy'])} |")
        lines.extend(["", "Per-person decisions, missed checks, repair details and provider errors are in `results.json`."])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", action="extend", nargs="+", metavar="MODEL@PROMPT")
    parser.add_argument("--repeat", type=int, default=1, metavar="N", help="runs per variant (default: 1)")
    parser.add_argument("--dataset", type=Path, metavar="PATH", help="JSONL cases (default: eval/dataset.jsonl)")
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be at least 1")
    default_dataset = HERE / "dataset.jsonl"
    dataset_path = args.dataset if args.dataset is not None else default_dataset
    dataset_arg = str(args.dataset) if args.dataset is not None else "eval/dataset.jsonl"
    try:
        dataset = dataset_path.read_bytes()
        cases = [json.loads(line) for line in dataset.splitlines() if line.strip()]
    except (OSError, ValueError) as exc:
        parser.error(f"Cannot load dataset {dataset_arg}: {exc}")
    if not cases:
        parser.error(f"Dataset {dataset_arg} has no cases")
    variants = args.variant or DEFAULT_VARIANTS
    labels = Counter(
        person["score"] for case in cases for person in expected_people(case) if person.get("score") in LABELS
    )
    deliveries = [case["payloads"] + ([case["reply"]] if case.get("reply") else []) for case in cases]
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    results = {
        "timestamp_utc": timestamp, "requested_variants": variants, "repeat": args.repeat, "variants": [],
        "command": shlex.join(["uv", "run", "python", "-m", "eval.run_eval",
                               "--dataset", dataset_arg, "--repeat", str(args.repeat),
                               *(arg for variant in variants for arg in ("--variant", variant))]),
        "dataset": {
            "version": DATASET_VERSION if dataset_path.resolve() == default_dataset.resolve() else None,
            "path": dataset_arg, "sha256": hashlib.sha256(dataset).hexdigest(),
            "scenarios": len(cases), "deliveries": sum(map(len, deliveries)),
            "unique_events": sum(len({event_key(item) for item in items}) for items in deliveries),
            "expected_leads": sum(case["expected"]["leads"] for case in cases),
            "scored_people": sum(labels.values()), "labels": {label: labels[label] for label in LABELS},
        },
    }
    for variant in variants:
        model, sep, prompt_version = variant.partition("@")
        if not sep or not model or not prompt_version:
            parser.error("--variant requires MODEL@PROMPT")
        try:
            llm = LLM(model=model, prompt_version=prompt_version)
        except ValueError as exc:
            parser.error(str(exc))
        prompt_bytes = (PROMPT_DIR / f"{prompt_version}.txt").read_bytes()
        variant_result = {
            "variant": variant, "prompt_sha256": hashlib.sha256(prompt_bytes).hexdigest(),
        }
        runs = []
        with ThreadPoolExecutor(max_workers=8) as pool:
            for number in range(1, args.repeat + 1):
                outcomes = list(pool.map(partial(run_case, llm=llm), cases))
                runs.append({"run": number, "summary": summarize(outcomes), "cases": outcomes})
        if args.repeat == 1:
            variant_result.update(runs[0])
        else:
            variant_result.update(runs=runs, run_ranges=run_ranges(runs))
        results["variants"].append(variant_result)

    output = RESULTS_DIR / timestamp
    output.mkdir(parents=True)
    latest = RESULTS_DIR / "latest"
    latest.mkdir(exist_ok=True)
    (output / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    (output / "report.md").write_text(report(results))
    for filename in ("results.json", "report.md"):
        shutil.copy2(output / filename, latest / filename)
    print(f"Evaluated {len(cases)} cases × {len(results['variants'])} variant(s) × {args.repeat} run(s): {output}")


if __name__ == "__main__":
    main()
