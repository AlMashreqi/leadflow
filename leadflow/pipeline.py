import json
from dataclasses import asdict
from datetime import UTC, datetime, timedelta

from .actions import cancel_pending, deliver, destination, enqueue, hand_over
from .guardrails import ambiguous_consent, flags, mask, mask_model_output, without_instructions
from .models import Extraction, Status
from .normalize import normalize
from .scoring import BUDGET_DISPUTES, HARD_COLD, ground, readiness, score
from .store import contacts, dump, now


def opt_out(db, lead_id):
    cancel_pending(db, lead_id)
    if db.lead(lead_id)["status"] != Status.OPTED_OUT:
        db.transition(lead_id, Status.OPTED_OUT)
    db.conn.execute(
        "UPDATE leads SET route = 'opt_out', route_reason = 'opt_out', owner = NULL WHERE id = ?", (lead_id,),
    )


def audit(db, llm, lead_id, transcript, meta, decision, action):
    known = db.known_contacts(lead_id)
    if meta.get("request_settings"):
        decision = {**decision, "request_settings": meta["request_settings"]}
    db.conn.execute(
        """INSERT INTO audit
           (lead_id, at, model, prompt_version, input_masked, model_output, decision, action, latency_ms, cost_usd)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            lead_id, now(), meta.get("model", getattr(llm, "model", None)),
            meta.get("prompt_version", getattr(llm, "prompt_version", None)),
            mask(transcript, *known),
            dump([mask_model_output(raw, *known) for raw in meta.get("raw_outputs", [])]),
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
    if db.conn.execute(
        "SELECT 1 FROM outbox WHERE lead_id = ? AND status = 'pending' AND attempts > 0 LIMIT 1", (lead_id,),
    ).fetchone():
        hand_over(db, lead_id, "review_queue", reason="delivery_uncertain")
        return "human"
    if extraction.lead_type == "vendor_pitch" and extraction.need_clarity == "clear" and readiness(extraction) >= 2:
        hand_over(db, lead_id, "review_queue", reason="vendor_pitch_contradiction")
        return "human"
    if extraction.lead_type in HARD_COLD or (not target and result.score == "Cold"):
        cancel_pending(db, lead_id)
        reason = "hard_negative" if extraction.lead_type in HARD_COLD else "no_destination"
        db.conn.execute("UPDATE leads SET route = 'park', route_reason = ?, owner = NULL WHERE id = ?", (reason, lead_id))
        return "park"
    if BUDGET_DISPUTES.intersection(result.signals):
        with_budget = extraction.model_copy(update={"budget_amount": 5000, "budget_currency": "USD"})
        if score(with_budget, bool(target), company_known=bool(lead["company"])).score == "Hot":
            hand_over(db, lead_id, "review_queue", reason="budget_dispute")
            return "human"
    if not target:
        hand_over(db, lead_id, "sales", reason="no_destination")
        return "human"

    outbox = {
        row["template"]: row for row in db.conn.execute(
            """SELECT template, status, sent_at FROM outbox
               WHERE lead_id = ? AND status IN ('pending', 'sent')""", (lead_id,),
        )
    }
    booking = outbox.get("booking")
    if not no_reply and booking and booking["sent_at"] and booking["sent_at"] < inbound["at"]:
        hand_over(db, lead_id, "sales", reason="booking_reply")
        if enqueue(db, lead, target, "booking_ack", extraction.service_category):
            return "booking_ack"
        return "human"

    need_clarify = (
        extraction.need_clarity != "clear"
        or (extraction.budget_amount is None and extraction.urgency == "unknown")
    )
    owner = None
    clarify = outbox.get("clarify")
    if not no_reply and need_clarify and not (clarify and clarify["sent_at"]) and result.score != "Hot":
        template, status = "clarify", Status.AWAITING_INFO
    elif result.confidence < 0.55:
        hand_over(db, lead_id, "review_queue", reason="low_confidence")
        return "human"
    elif result.score == "Hot":
        template, status, owner = "booking", Status.FOLLOWUP_SENT, "sales"
    elif result.score == "Warm":
        template, status = "followup", Status.FOLLOWUP_SENT
    else:
        template, status = "nurture", Status.NURTURE

    previous = outbox.get(template)
    if previous and previous["sent_at"] and previous["sent_at"] < inbound["at"]:
        hand_over(db, lead_id, "sales", reason="template_already_sent")
        return "human"
    cancel_pending(db, lead_id, except_template=template)
    if (not previous or previous["status"] == "pending") and not enqueue(
        db, lead, target, template, extraction.service_category, result.missing,
    ):
        hand_over(db, lead_id, "review_queue", reason="message_cap")
        return "human"
    db.transition(lead_id, status)
    db.conn.execute(
        "UPDATE leads SET route = ?, route_reason = ?, owner = ? WHERE id = ?",
        (template, template, owner, lead_id),
    )
    return template if not previous else "reuse_pending_or_sent"


def handle_webhook(db, llm, payload, *, sender=None, fail_rate=0):
    inbound = normalize(payload)
    safety_input = "\n".join(inbound.raw_fields)
    consent_text = [without_instructions(value) for value in inbound.consent_values]
    stop = any(flags(value)[0] for value in consent_text)
    ambiguous_stop = not stop and any(ambiguous_consent(value) for value in consent_text)
    _, sensitive, _ = flags("\n".join(consent_text))
    _, _, raw_injection = flags(safety_input)
    masked = mask(inbound.message, inbound.name, inbound.email, inbound.phone, inbound.instagram_handle, inbound.ig_id)

    def claim():
        lead_id, state, conflict = db.claim(inbound)
        if state == "done":
            return lead_id, "duplicate", []
        if conflict:
            if state == "new":
                db.activity(lead_id, "merge_conflict", {"lead_ids": conflict})
            for matched_id in conflict:
                if stop:
                    opt_out(db, matched_id)
                else:
                    hand_over(db, matched_id, "review_queue", reason="merge_conflict")
            return lead_id, "conflict", conflict
        status = db.lead(lead_id)["status"]
        if status == Status.OPTED_OUT and state == "new":
            db.finish(inbound.event_key)
            return lead_id, "stored", []
        if stop:
            opt_out(db, lead_id)
        if status == Status.HANDED_OVER and not stop and not sensitive:
            db.activity(lead_id, "message_for_human", {})
        if sensitive and not stop:
            hand_over(db, lead_id, "human")
        return lead_id, "qualify", []

    lead_id, state, conflict = db.write(claim, stage="claim", payload=masked)
    duplicate = state == "duplicate"
    if state == "conflict":
        def resolve_consent():
            if db.conn.execute("SELECT state FROM events WHERE event_key = ?", (inbound.event_key,)).fetchone()[0] == "done":
                return True
            meta, decision = {}, {}
            confirmed = stop
            if not stop:
                extraction, meta = llm.extract(
                    f"Message received on {inbound.received_at:%Y-%m-%d}\nLead: {without_instructions(inbound.message)}"
                )
                confirmed = extraction is not None and extraction.opt_out
                decision.update(llm_failed=extraction is None, repairs=meta.get("repairs", 0))
                if extraction is None:
                    db.error("llm", lead_id, masked, meta.get("error") or "Consent check failed")
            if confirmed:
                for matched_id in conflict:
                    opt_out(db, matched_id)
                for kind in ("email", "phone", "ig_id"):
                    if value := getattr(inbound, kind):
                        db.conn.execute(
                            "INSERT OR IGNORE INTO identities VALUES (?, ?, ?)", (kind, value, lead_id),
                        )
            action = db.lead(lead_id)["route"]
            audit(db, llm, lead_id, masked, meta,
                  {**decision, "route": action, "route_reason": db.lead(lead_id)["route_reason"], "consent_only": True,
                   "rule_flags": {"opt_out": stop}, "model_flags": {"opt_out": confirmed and not stop}}, action)
            db.finish(inbound.event_key)
            return False

        duplicate = db.write(resolve_consent, stage="conflict_consent", lead_id=lead_id, payload=masked)
    elif state == "qualify":
        responses = {}

        def decide():
            event = db.conn.execute(
                "SELECT state FROM events WHERE event_key = ?", (inbound.event_key,),
            ).fetchone()
            if event["state"] == "done":
                return True
            lead = db.lead(lead_id)
            if lead["status"] == Status.OPTED_OUT and not stop:
                db.finish(inbound.event_key)
                return False
            rows = messages(db, lead_id)
            current = next((row for row in rows if row["event_key"] == inbound.event_key), None)
            if current is None:
                current = next((row for row in reversed(rows) if row["received_at"] == inbound.received_at.isoformat()
                                and row["text"] == inbound.message), rows[-1])
            trusted = [row for row in rows if not row["stale"]]
            late = not trusted or current != trusted[-1]
            consent_only = lead["status"] == Status.HANDED_OVER and not (stop or sensitive)
            if not late and lead["status"] not in {Status.OPTED_OUT, Status.HANDED_OVER, Status.QUALIFYING}:
                db.transition(lead_id, Status.QUALIFYING)
            relevant = [current] if late else trusted
            text = "\n".join(row["text"] for row in relevant)
            clean_text = "\n".join(without_instructions(row["text"]) for row in relevant)
            _, sensitive_flags, _ = flags(clean_text)
            _, _, injection = flags(text)
            opt_flag = stop
            sensitive_flags.update(sensitive)
            injection |= raw_injection
            model_input = f"Lead: {clean_text}" if late else transcript(db, lead_id, trusted, clean=True)
            if model_input not in responses:
                responses[model_input] = llm.extract(model_input)
            extraction, meta = responses[model_input]
            repairs = meta.get("repairs", 0)
            decision = {
                "attempts": meta.get("attempts", 0), "repairs": repairs,
                "llm_failed": extraction is None, "tokens": meta.get("tokens", {}),
                "rule_flags": {"opt_out": stop, "sensitive": bool(sensitive_flags), "injection": injection},
            }
            if repairs:
                decision["repair_errors"] = [
                    mask(error, *contacts(lead)) for error in meta.get("repair_errors", [])
                ]
            if extraction is not None:
                decision["model_flags"] = {
                    "opt_out": extraction.opt_out, "sensitive": bool(extraction.sensitive) or extraction.lead_type == "complaint",
                    "injection": extraction.injection_attempt,
                }
                opt_flag |= extraction.opt_out
                sensitive_flags.update(extraction.sensitive)
                if extraction.lead_type == "complaint":
                    sensitive_flags.add("complaint")
                injection |= extraction.injection_attempt
                if not late and not opt_flag and (not consent_only or sensitive_flags):
                    previous = Extraction.model_validate_json(lead["extracted"]) if raw_injection and lead["extracted"] else None
                    if raw_injection and not without_instructions(inbound.message) and lead["extracted"]:
                        extraction = previous
                    extraction, grounding_signals = ground(
                        extraction, clean_text, raw_text=text if raw_injection else "", previous=previous,
                    )
                    extraction = extraction.model_copy(update={
                        "sensitive": sorted(sensitive_flags), "injection_attempt": injection, "opt_out": opt_flag,
                    })
                    result = score(
                        extraction, destination(lead, current) is not None, company_known=bool(lead["company"]),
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
                hand_over(db, lead_id, "human", reason="sensitive")
                action = "human"
            elif ambiguous_stop:
                hand_over(db, lead_id, "review_queue", reason="consent_ambiguous")
                action = "human"
            elif late:
                db.activity(lead_id, "late_message", {"event_key": mask(inbound.event_key, *db.known_contacts(lead_id))})
                if injection or extraction is None:
                    hand_over(db, lead_id, "review_queue", reason="late_safety_review")
                action = "late_message"
            elif consent_only:
                if injection or extraction is None:
                    cancel_pending(db, lead_id)
                action = "message_for_human"
            elif injection or extraction is None:
                hand_over(db, lead_id, "review_queue", reason="injection" if injection else "extraction_failed")
                action = "human"
            else:
                action = route(db, lead_id, extraction, result, current)
            decision.update(
                sensitive=sorted(sensitive_flags), injection_attempt=injection,
                route=db.lead(lead_id)["route"], route_reason=db.lead(lead_id)["route_reason"],
            )
            audit(db, llm, lead_id, transcript(db, lead_id, rows, clean=False), meta, decision, action)
            db.finish(inbound.event_key)
            return False

        duplicate = db.write(decide, stage="decision", lead_id=lead_id, payload=masked)
    if state not in {"stored", "conflict"}:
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
    scope = lead_id
    for candidate in candidates:
        lead_id = candidate["id"]

        def expire():
            lead = db.lead(lead_id)
            if lead["status"] != Status.AWAITING_INFO or db.conn.execute(
                "SELECT 1 FROM events WHERE lead_id = ? AND state = 'processing' LIMIT 1", (lead_id,),
            ).fetchone():
                return False
            extraction = Extraction.model_validate_json(lead["extracted"])
            rows = [row for row in messages(db, lead_id) if not row["stale"]]
            latest = db.conn.execute(
                "SELECT decision FROM audit WHERE lead_id = ? ORDER BY rowid DESC LIMIT 1", (lead_id,),
            ).fetchone()
            repaired = bool(latest and json.loads(latest[0]).get("repairs"))
            result = score(
                extraction, destination(lead, rows[-1]) is not None, company_known=bool(lead["company"]),
                repaired=repaired, no_reply=True, injection=extraction.injection_attempt,
                grounding_signals=[signal for signal in json.loads(lead["signals"])
                                   if signal.startswith("ungrounded_") or signal in BUDGET_DISPUTES],
            )
            cancel_pending(db, lead_id)
            save_score(db, lead_id, extraction, result)
            action = route(db, lead_id, extraction, result, rows[-1], no_reply=True)
            audit(db, llm, lead_id, transcript(db, lead_id, rows, clean=False), {},
                  {**asdict(result), "no_reply": True, "route": db.lead(lead_id)["route"],
                   "route_reason": db.lead(lead_id)["route_reason"]}, action)
            return True

        if db.write(expire, stage="expire", lead_id=lead_id):
            expired.append(lead_id)
    pending_expiry = db.conn.execute(
        """SELECT DISTINCT outbox.lead_id FROM outbox
           WHERE status = 'pending' AND (? IS NULL OR lead_id = ?)
             AND 1 = (SELECT json_extract(decision, '$.no_reply') FROM audit
                      WHERE audit.lead_id = outbox.lead_id ORDER BY rowid DESC LIMIT 1)
           ORDER BY outbox.lead_id""", (scope, scope),
    ).fetchall()
    for pending in pending_expiry:
        deliver(db, pending["lead_id"])
    return expired


def delivery_state(db, lead_id):
    return dict(db.conn.execute(
        "SELECT status, count(*) FROM outbox WHERE lead_id = ? GROUP BY status", (lead_id,),
    ).fetchall())


def recover(db, older_than_hours=0):
    cutoff = (datetime.now(UTC) - timedelta(hours=older_than_hours)).isoformat()
    processing = [dict(row) for row in db.conn.execute(
        """SELECT event_key, lead_id, coalesce(claimed_at, received_at) AS claimed_at FROM events
           WHERE state = 'processing' AND coalesce(claimed_at, received_at) <= ? ORDER BY claimed_at""", (cutoff,),
    )]
    for claim in processing:
        claim["event_key"] = mask(claim["event_key"], *db.known_contacts(claim["lead_id"]))
    pending = [row[0] for row in db.conn.execute("SELECT DISTINCT lead_id FROM outbox WHERE status = 'pending'")]
    for lead_id in pending:
        deliver(db, lead_id)
    uncertain = [dict(row) for row in db.conn.execute(
        "SELECT lead_id, template, idem_key, attempts FROM outbox WHERE in_flight = 1 ORDER BY rowid",
    )]
    return {"processing": processing, "uncertain": uncertain,
            "delivery": {lead_id: delivery_state(db, lead_id) for lead_id in pending}}
