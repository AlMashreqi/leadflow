import json
from dataclasses import asdict
from datetime import UTC, datetime, timedelta

from .actions import cancel_pending, deliver, destination, enqueue, hand_over
from .guardrails import flags, mask, without_instructions
from .models import Extraction, Status
from .normalize import normalize
from .scoring import HARD_COLD, ground, score
from .store import contacts, dump, now


def opt_out(db, lead_id):
    cancel_pending(db, lead_id)
    if db.lead(lead_id)["status"] != Status.OPTED_OUT:
        db.transition(lead_id, Status.OPTED_OUT)
    db.conn.execute(
        "UPDATE leads SET route = 'opt_out', owner = NULL WHERE id = ?", (lead_id,),
    )


def audit(db, llm, lead_id, transcript, meta, decision, action):
    known = contacts(db.lead(lead_id))
    db.conn.execute(
        """INSERT INTO audit
           (lead_id, at, model, prompt_version, input_masked, model_output, decision, action, latency_ms, cost_usd)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            lead_id, now(), meta.get("model", getattr(llm, "model", None)),
            meta.get("prompt_version", getattr(llm, "prompt_version", None)),
            mask(transcript, *known),
            dump([mask(raw, *known) for raw in meta.get("raw_outputs", [])]),
            dump(decision), action, meta.get("latency_ms"), meta.get("cost_usd"),
        ),
    )


def messages(db, lead_id):
    return db.conn.execute(
        "SELECT * FROM messages WHERE lead_id = ? ORDER BY rowid", (lead_id,),
    ).fetchall()


def transcript(db, lead_id, inbound, *, clean):
    lines = []
    lead = db.lead(lead_id)
    if lead["company"]:
        company = without_instructions(lead["company"]) if clean else lead["company"]
        if company:
            lines.append(f"Company provided on form: {company}")
    timeline = [
        (row["at"], f"Message received on {row['received_at'][:10]}\nLead: "
         + (without_instructions(row["text"]) if clean else row["text"]))
        for row in inbound
    ]
    timeline.extend(
        (row["sent_at"], f"Business reply: {row['body']}")
        for row in db.conn.execute(
            "SELECT sent_at, body FROM outbox WHERE lead_id = ? AND status = 'sent' ORDER BY rowid",
            (lead_id,),
        )
    )
    lines.extend(line for _, line in sorted(timeline, key=lambda item: item[0]))
    return "\n".join(lines)


def save_score(db, lead_id, extraction, result):
    db.conn.execute(
        """UPDATE leads SET score = ?, reason = ?, confidence = ?, signals = ?, extracted = ?, updated_at = ?
           WHERE id = ?""",
        (result.score, result.reason, result.confidence, dump(result.signals),
         extraction.model_dump_json(), now(), lead_id),
    )


def route(db, lead_id, extraction, result, inbound, *, no_reply=False):
    lead = db.lead(lead_id)
    db.transition(lead_id, Status.SCORED)
    target = destination(lead, inbound)
    if extraction.lead_type in HARD_COLD or (not target and result.score == "Cold"):
        cancel_pending(db, lead_id)
        db.conn.execute("UPDATE leads SET route = 'park', owner = NULL WHERE id = ?", (lead_id,))
        return "park"
    if not target:
        hand_over(db, lead_id, "sales")
        return "human"

    outbox = {
        row["template"]: row for row in db.conn.execute(
            """SELECT template, status, sent_at FROM outbox
               WHERE lead_id = ? AND status IN ('pending', 'sent')""", (lead_id,),
        )
    }
    booking = outbox.get("booking")
    if not no_reply and booking and booking["sent_at"] and booking["sent_at"] < inbound["at"]:
        hand_over(db, lead_id, "sales")
        if enqueue(db, lead, target, "booking_ack", extraction.service_category):
            return "booking_ack"
        return "human"

    need_clarify = (
        extraction.need_clarity != "clear"
        or (extraction.budget_amount is None and extraction.urgency == "unknown")
    )
    owner = None
    if not no_reply and need_clarify and lead["clarify_count"] == 0 and result.score != "Hot":
        template, status = "clarify", Status.AWAITING_INFO
    elif result.confidence < 0.55:
        hand_over(db, lead_id, "review_queue")
        return "human"
    elif result.score == "Hot":
        template, status, owner = "booking", Status.FOLLOWUP_SENT, "sales"
    elif result.score == "Warm":
        template, status = "followup", Status.FOLLOWUP_SENT
    else:
        template, status = "nurture", Status.NURTURE

    previous = outbox.get(template)
    if previous and previous["sent_at"] and previous["sent_at"] < inbound["at"]:
        hand_over(db, lead_id, "sales")
        return "human"
    cancel_pending(db, lead_id, except_template=template)
    if not previous and not enqueue(db, lead, target, template, extraction.service_category, result.missing):
        hand_over(db, lead_id, "review_queue", reason="message_cap")
        return "human"
    db.transition(lead_id, status)
    db.conn.execute("UPDATE leads SET route = ?, owner = ? WHERE id = ?", (template, owner, lead_id))
    if template == "clarify":
        db.conn.execute("UPDATE leads SET clarify_count = clarify_count + 1 WHERE id = ?", (lead_id,))
    return template if not previous else "reuse_pending_or_sent"


def handle_webhook(db, llm, payload, *, sender=None, fail_rate=0):
    inbound = normalize(payload)
    safety_input = "\n".join(inbound.raw_fields)
    stop, sensitive, _ = flags("\n".join(without_instructions(value) for value in inbound.raw_fields))
    _, _, raw_injection = flags(safety_input)
    masked = mask(inbound.message, inbound.name, inbound.email, inbound.phone, inbound.instagram_handle, inbound.ig_id)

    def claim():
        lead_id, state, conflict = db.claim(inbound)
        if state == "done":
            return lead_id, "duplicate"
        status = db.lead(lead_id)["status"]
        if status == Status.OPTED_OUT and state == "new" and not conflict:
            db.finish(inbound.event_key)
            return lead_id, "stored"
        if stop:
            opt_out(db, lead_id)
        if conflict:
            db.activity(lead_id, "merge_conflict", {"lead_ids": conflict})
            if stop:
                for matched_id in conflict:
                    opt_out(db, matched_id)
                for kind in ("email", "phone", "ig_id"):
                    if value := getattr(inbound, kind):
                        db.conn.execute(
                            "INSERT OR IGNORE INTO identities VALUES (?, ?, ?)", (kind, value, lead_id),
                        )
                return lead_id, "qualify"
            elif status != Status.OPTED_OUT:
                hand_over(db, lead_id, "review_queue", reason="merge_conflict")
            route_name = db.lead(lead_id)["route"]
            audit(db, llm, lead_id, inbound.message, {}, {"route": route_name}, route_name)
            db.finish(inbound.event_key)
            return lead_id, "stored"
        if status == Status.HANDED_OVER and not stop and not sensitive:
            db.activity(lead_id, "message_for_human", {})
        if sensitive and not stop:
            hand_over(db, lead_id, "human")
        return lead_id, "qualify"

    lead_id, state = db.write(claim, stage="claim", payload=masked)
    duplicate = state == "duplicate"
    if state == "qualify":
        responses = {}

        def decide():
            event = db.conn.execute(
                "SELECT state FROM events WHERE event_key = ?", (inbound.event_key,),
            ).fetchone()
            if event["state"] == "done":
                return True
            lead = db.lead(lead_id)
            consent_only = lead["status"] == Status.HANDED_OVER and not (stop or sensitive)
            if lead["status"] == Status.OPTED_OUT and not stop:
                db.finish(inbound.event_key)
                return False
            if lead["status"] not in {Status.OPTED_OUT, Status.HANDED_OVER, Status.QUALIFYING}:
                db.transition(lead_id, Status.QUALIFYING)

            rows = messages(db, lead_id)
            text = "\n".join(row["text"] for row in rows)
            clean_text = "\n".join(without_instructions(row["text"]) for row in rows)
            opt_flag, sensitive_flags, _ = flags(clean_text)
            _, _, injection = flags(text)
            opt_flag |= stop
            sensitive_flags.update(sensitive)
            injection |= raw_injection
            model_input = transcript(db, lead_id, rows, clean=True)
            if model_input not in responses:
                responses[model_input] = llm.extract(model_input)
            extraction, meta = responses[model_input]
            repairs = meta.get("repairs", 0)
            decision = {
                "attempts": meta.get("attempts", 0), "repairs": repairs,
                "llm_failed": extraction is None, "tokens": meta.get("tokens", {}),
            }
            if repairs:
                decision["repair_errors"] = [
                    mask(error, *contacts(lead)) for error in meta.get("repair_errors", [])
                ]
            if extraction is not None:
                opt_flag |= extraction.opt_out
                sensitive_flags.update(extraction.sensitive)
                if extraction.lead_type == "complaint":
                    sensitive_flags.add("complaint")
                injection |= extraction.injection_attempt
                if not opt_flag and (not consent_only or sensitive_flags):
                    extraction, grounding_signals = ground(extraction, clean_text)
                    extraction = extraction.model_copy(update={
                        "sensitive": sorted(sensitive_flags), "injection_attempt": injection, "opt_out": opt_flag,
                    })
                    result = score(
                        extraction, destination(lead, rows[-1]) is not None, company_known=bool(lead["company"]),
                        repaired=bool(repairs), injection=injection, grounding_signals=grounding_signals,
                    )
                    save_score(db, lead_id, extraction, result)
                    decision.update(asdict(result))
            else:
                db.error("llm", lead_id, text, meta.get("error") or "Extraction failed")

            if opt_flag or lead["status"] == Status.OPTED_OUT:
                opt_out(db, lead_id)
                action = "opt_out"
            elif sensitive_flags:
                hand_over(db, lead_id, "human")
                action = "human"
            elif consent_only:
                if injection or extraction is None:
                    cancel_pending(db, lead_id)
                action = "message_for_human"
            elif injection or extraction is None:
                hand_over(db, lead_id, "review_queue")
                action = "human"
            else:
                action = route(db, lead_id, extraction, result, rows[-1])
            decision.update(
                sensitive=sorted(sensitive_flags), injection_attempt=injection,
                route=db.lead(lead_id)["route"],
            )
            audit(db, llm, lead_id, transcript(db, lead_id, rows, clean=False), meta, decision, action)
            db.finish(inbound.event_key)
            return False

        duplicate = db.write(decide, stage="decision", lead_id=lead_id, payload=masked)
    if state != "stored":
        deliver(db, lead_id, sender=sender, fail_rate=fail_rate)
    if duplicate:
        return {"duplicate_event": True}
    return {
        "lead_id": lead_id, "status": db.lead(lead_id)["status"],
        "route": db.lead(lead_id)["route"], "score": db.lead(lead_id)["score"],
    }


def expire_awaiting(db, llm, older_than_hours=48, *, lead_id=None):
    deadline = (datetime.now(UTC) - timedelta(hours=older_than_hours)).isoformat()
    candidates = db.conn.execute(
        """SELECT leads.id FROM leads JOIN outbox ON outbox.lead_id = leads.id
           WHERE leads.status = 'awaiting_info' AND outbox.template = 'clarify'
             AND outbox.status = 'sent' AND outbox.sent_at < ? AND (? IS NULL OR leads.id = ?)
           ORDER BY leads.id""", (deadline, lead_id, lead_id),
    ).fetchall()
    expired = []
    for candidate in candidates:
        lead_id = candidate["id"]

        def expire():
            lead = db.lead(lead_id)
            if lead["status"] != Status.AWAITING_INFO or db.conn.execute(
                "SELECT 1 FROM events WHERE lead_id = ? AND state = 'processing' LIMIT 1", (lead_id,),
            ).fetchone():
                return False
            extraction = Extraction.model_validate_json(lead["extracted"])
            rows = messages(db, lead_id)
            latest = db.conn.execute(
                "SELECT decision FROM audit WHERE lead_id = ? ORDER BY rowid DESC LIMIT 1", (lead_id,),
            ).fetchone()
            repaired = bool(latest and json.loads(latest[0]).get("repairs"))
            result = score(
                extraction, destination(lead, rows[-1]) is not None, company_known=bool(lead["company"]),
                repaired=repaired, no_reply=True, injection=extraction.injection_attempt,
                grounding_signals=[signal for signal in json.loads(lead["signals"]) if signal.startswith("ungrounded_")],
            )
            cancel_pending(db, lead_id)
            save_score(db, lead_id, extraction, result)
            action = route(db, lead_id, extraction, result, rows[-1], no_reply=True)
            audit(db, llm, lead_id, transcript(db, lead_id, rows, clean=False), {},
                  {**asdict(result), "no_reply": True, "route": db.lead(lead_id)["route"]}, action)
            return True

        if db.write(expire, stage="expire", lead_id=lead_id):
            deliver(db, lead_id)
            expired.append(lead_id)
    return expired
