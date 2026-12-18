import hashlib
import json
import re
from datetime import UTC, datetime

from .guardrails import EMAIL, INJECTION, PHONE, e164, without_instructions
from .models import InboundLead

DATE_TIME = re.compile(
    r"\b(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{4})\b"
    r"(?:[ T]+\d{1,2}:\d{2}(?::\d{2})?)?|\b\d{1,2}:\d{2}(?::\d{2})?\b",
)
LEAD_FORM_CONTACT = {
    "full_name": "name", "email": "email", "phone_number": "phone",
    "company_name": "company",
}
EMAIL_INTRO = re.compile(r"\b(?:(?:e-?mail|write to) (?:me|us)(?: at)?|my e-?mail(?: is)?|reach (?:me|us) at|contact)\s*:?\s*$", re.I)
PHONE_INTRO = re.compile(r"\b(?:(?:call|text|phone)(?: (?:me|us))?(?: (?:on|at))?|reach (?:me|us) (?:at|on)|my (?:phone|number)(?: is)?|contact)\s*:?\s*$", re.I)


def offered_contacts(text, pattern, intro):
    standalone = pattern.fullmatch(text.strip(" .!,;\n\t"))
    if standalone:
        yield standalone[0]
        return
    for line in text.splitlines():
        for match in pattern.finditer(line):
            if intro.search(line[:match.start()]):
                yield match[0]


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
        **{
            key: None if isinstance(value := fields.get(key), str) and INJECTION.search(value) else value
            for key in contact_fields
        },
        message=fields.get("message", ""),
        raw_fields=tuple(
            value for key in (*contact_fields, "message")
            if isinstance(value := fields.get(key), str)
        ) + tuple(answers.values()),
        consent_values=tuple(
            value for key, value in answers.items() if key not in LEAD_FORM_CONTACT
        ) if answers else (fields.get("message", ""),),
    )
    clean_message = without_instructions(lead.message)
    email = without_instructions(lead.email or "")
    if EMAIL.fullmatch(email):
        lead.email, lead.email_source = email.lower(), "form"
    else:
        email = next(offered_contacts(clean_message, EMAIL, EMAIL_INTRO), None)
        lead.email, lead.email_source = (email.lower(), "text") if email else (None, None)
    phone_text = DATE_TIME.sub(" ", clean_message)
    form_phone = DATE_TIME.sub(" ", without_instructions(lead.phone or "")).strip()
    phone = e164(form_phone) if PHONE.fullmatch(form_phone) else None
    if phone:
        lead.phone, lead.phone_source = phone, "form"
    else:
        lead.phone = next(
            (number for candidate in offered_contacts(phone_text, PHONE, PHONE_INTRO) if (number := e164(candidate))), None,
        )
        lead.phone_source = "text" if lead.phone else None
    lead.instagram_handle = without_instructions(lead.instagram_handle or "").lower().lstrip("@") or None
    lead.name = without_instructions(lead.name or "") or None
    lead.company = without_instructions(lead.company or "") or None
    return lead
