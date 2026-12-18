from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict


class Status(StrEnum):
    NEW = "new"
    QUALIFYING = "qualifying"
    AWAITING_INFO = "awaiting_info"
    SCORED = "scored"
    FOLLOWUP_SENT = "followup_sent"
    NURTURE = "nurture"
    HANDED_OVER = "handed_over"
    CLOSED = "closed"
    OPTED_OUT = "opted_out"


class InboundLead(BaseModel):
    source: Literal["instagram", "website"]
    channel: Literal["dm", "comment", "lead_form", "contact_form"]
    event_id: str
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    email_source: Literal["form", "text"] | None = None
    phone_source: Literal["form", "text"] | None = None
    instagram_handle: str | None = None
    ig_id: str | None = None
    company: str | None = None
    message: str
    received_at: datetime
    raw_fields: tuple[str, ...] = ()
    consent_values: tuple[str, ...] = ()

    @property
    def event_key(self) -> str:
        return f"{self.source}:{self.event_id}"


class _ExtractionFacts(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    lead_type: Literal[
        "service_enquiry", "job_or_internship", "student_project", "spam",
        "vendor_pitch", "out_of_scope", "just_browsing", "complaint", "other",
    ]
    need: str | None
    need_clarity: Literal["clear", "vague", "none"]
    budget_text: str | None
    budget_amount: float | None
    budget_currency: str | None
    timeline_text: str | None
    urgency: Literal["urgent", "soon", "later", "unknown"]
    decision_maker: Literal["yes", "no", "unknown"]
    decision_maker_text: str | None
    service_category: Literal[
        "website", "mobile_app", "ecommerce", "automation_ai",
        "custom_software", "marketing_seo", "other",
    ]
    company: str | None
    location: str | None
    language: str


class Extraction(_ExtractionFacts):
    sensitive: list[Literal["complaint", "legal_threat", "abusive", "wants_human"]]
    opt_out: bool
    injection_attempt: bool


class ExtractionV4(_ExtractionFacts):
    is_complaint: bool
    is_legal_threat: bool
    is_abusive: bool
    wants_human: bool
    opt_out: bool
    injection_attempt: bool

    def to_extraction(self) -> Extraction:
        flags = {
            "is_complaint": "complaint",
            "is_legal_threat": "legal_threat",
            "is_abusive": "abusive",
            "wants_human": "wants_human",
        }
        data = self.model_dump(exclude=set(flags))
        data["sensitive"] = [kind for field, kind in flags.items() if getattr(self, field)]
        return Extraction.model_validate(data)
