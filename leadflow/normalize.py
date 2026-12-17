import hashlib
import json
import re
from datetime import UTC, datetime

from .guardrails import EMAIL, PHONE, without_instructions
from .models import InboundLead

DATE_TIME = re.compile(
    r"\b(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{4})\b"
    r"(?:[ T]+\d{1,2}:\d{2}(?::\d{2})?)?|\b\d{1,2}:\d{2}(?::\d{2})?\b",
)
LEAD_FORM_CONTACT = {
    "full_name": "name", "email": "email", "phone_number": "phone",
    "company_name": "company",
}


def e164(phone: str) -> str | None:
    digits = re.sub(r"[^0-9]", "", phone)
    if phone.strip().startswith("+"):
        return f"+{digits}" if 8 <= len(digits) <= 15 and not digits.startswith("0") else None
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10:
        return f"+91{digits}"
    if len(digits) == 12 and digits.startswith("91"):
        return f"+{digits}"
    return None


def normalize(payload: dict) -> InboundLead:
    ig_id = None
    answers = {}
    if payload.get("object") == "instagram":
        source = "instagram"
        events = [
            (event, entry.get("time"), "dm")
            for entry in payload.get("entry", [])
            for event in entry.get("messaging", [])
            if "message" in event
        ] + [
            (change["value"], entry.get("time"), change["field"])
            for entry in payload.get("entry", [])
            for change in entry.get("changes", [])
            if change.get("field") in {"comments", "leadgen"}
        ]
        if len(events) != 1:
            raise ValueError("Expected one Instagram message, comment or lead form")
        event, received, kind = events[0]
        if kind == "dm":
            channel = "dm"
            event_id = event["message"].get("mid")
            sender = event.get("sender") or {}
            ig_id = sender.get("id")
            fields = {
                "instagram_handle": sender.get("username"),
                "message": event["message"].get("text", ""),
            }
        elif kind == "comments":
            channel = "comment"
            event_id = event.get("id")
            sender = event.get("from") or {}
            ig_id = sender.get("id")
            fields = {
                "instagram_handle": sender.get("username"),
                "message": event.get("text", ""),
            }
        else:
            channel = "lead_form"
            event_id = event.get("leadgen_id")
            answers = {
                item["name"]: ", ".join(item["values"])
                for item in event.get("field_data", [])
            }
            fields = {target: answers.get(key) for key, target in LEAD_FORM_CONTACT.items()}
            fields["message"] = "\n".join(
                f"{key}: {value}" for key, value in answers.items()
                if key not in LEAD_FORM_CONTACT and value
            )
    else:
        source, channel = "website", "contact_form"
        fields = payload["fields"]
        event_id, received = payload.get("submission_id"), payload.get("submitted_at")

    if not event_id:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        event_id = hashlib.sha256(canonical.encode()).hexdigest()
    if isinstance(received, (int, float)):
        seconds = received / 1000 if received > 100_000_000_000 else received
        received = datetime.fromtimestamp(seconds, UTC)
    elif isinstance(received, str):
        received = datetime.fromisoformat(received)
        if received.tzinfo is None:
            received = received.replace(tzinfo=UTC)

    contact_fields = ("name", "email", "phone", "instagram_handle", "company")
    lead = InboundLead(
        source=source, channel=channel, event_id=str(event_id),
        received_at=(received or datetime.now(UTC)).astimezone(UTC),
        ig_id=str(ig_id) if ig_id else None,
        **{key: fields.get(key) for key in contact_fields},
        message=fields.get("message", ""),
        raw_fields=tuple(
            value for key in (*contact_fields, "message")
            if isinstance(value := fields.get(key), str)
        ) + tuple(answers.values()),
    )
    clean_message = without_instructions(lead.message)
    email = EMAIL.search(without_instructions(lead.email or "")) or EMAIL.search(clean_message)
    lead.email = email.group().lower() if email else None
    phone_text = DATE_TIME.sub(" ", clean_message)
    form_phone = DATE_TIME.sub(" ", without_instructions(lead.phone or "")).strip()
    phone_candidates = [form_phone] if PHONE.fullmatch(form_phone) else []
    phone_candidates.extend(PHONE.findall(phone_text))
    lead.phone = next((number for phone in phone_candidates if (number := e164(phone))), None)
    lead.instagram_handle = without_instructions(lead.instagram_handle or "").lower().lstrip("@") or None
    lead.name = without_instructions(lead.name or "") or None
    lead.company = without_instructions(lead.company or "") or None
    return lead
