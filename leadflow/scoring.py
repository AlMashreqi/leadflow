import unicodedata
from dataclasses import dataclass

from .models import Extraction

FX = {"USD": 1, "INR": 0.0115, "EUR": 1.08, "GBP": 1.27, "AED": 0.27}
HARD_COLD = {"spam", "job_or_internship", "student_project", "vendor_pitch", "out_of_scope"}


@dataclass
class ScoreResult:
    score: str
    points: int
    reason: str
    confidence: float
    signals: list[str]
    missing: list[str]


def ground(extraction: Extraction, inbound_text: str) -> tuple[Extraction, list[str]]:
    text = " ".join(unicodedata.normalize("NFKC", inbound_text).casefold().split())
    updates, signals = {}, []
    for span_field, fact_field, unknown in (
        ("budget_text", "budget_amount", None),
        ("timeline_text", "urgency", "unknown"),
        ("decision_maker_text", "decision_maker", "unknown"),
    ):
        span = getattr(extraction, span_field)
        if not span and getattr(extraction, fact_field) == unknown:
            continue
        normalized = " ".join(unicodedata.normalize("NFKC", span or "").casefold().split())
        if normalized and normalized in text:
            continue
        updates.update({span_field: None, fact_field: unknown})
        if fact_field == "budget_amount":
            updates["budget_currency"] = None
        signals.append(f"ungrounded_{fact_field}")
    return extraction.model_copy(update=updates), signals


def score(
    extraction: Extraction, reachable: bool, *, company_known=False, repaired=False,
    no_reply=False, injection=False, grounding_signals=(),
) -> ScoreResult:
    signals, explanations = list(grounding_signals), []
    missing = []
    if extraction.need_clarity != "clear":
        missing.append("need")
    if extraction.budget_amount is None:
        missing.append("budget")
    if extraction.urgency == "unknown":
        missing.append("timeline")
    if extraction.lead_type in HARD_COLD:
        return ScoreResult(
            "Cold", 0, f"Cold: {extraction.lead_type.replace('_', ' ')}.", 0.9,
            [*signals, extraction.lead_type], missing,
        )

    points = {"clear": 25, "vague": 10, "none": 0}[extraction.need_clarity]
    if points:
        signals.append(f"need_{extraction.need_clarity}")
        explanations.append(f"{extraction.need_clarity} need")

    rate = FX.get((extraction.budget_currency or "").upper())
    usd = extraction.budget_amount * rate if rate and extraction.budget_amount is not None else None
    viable = usd is not None and usd >= 1_000
    below_minimum = usd is not None and not viable
    if viable:
        points += 25 if usd >= 5_000 else 20
        signals.append("viable_budget")
        explanations.append(f"budget ≈${usd:,.0f}")
    elif below_minimum:
        signals.append("budget_below_minimum")
        explanations.append("budget below minimum")
    elif extraction.budget_text and not no_reply:
        points += 8
        signals.append("budget_mentioned")
        explanations.append("budget mentioned")

    urgency = extraction.urgency
    points += {"urgent": 20, "soon": 14, "later": 4, "unknown": 0}[urgency]
    if urgency != "unknown":
        signals.append(f"timeline_{urgency}")
        explanations.append(f"{urgency} timeline")

    authority = extraction.decision_maker
    points += {"yes": 15, "no": 5, "unknown": 0}[authority]
    if authority != "unknown":
        signals.append(f"decision_maker_{authority}")
        explanations.append("decision-maker" if authority == "yes" else "approval needed")
    if company_known or extraction.company or extraction.location:
        points += 5
        signals.append("company_or_location")
        explanations.append("company or location supplied")
    if reachable:
        points += 10
        signals.append("reachable")
        explanations.append("reachable")

    distance = min(abs(points - 30), abs(points - 65))
    confidence = 0.9 - (0.25 if distance <= 5 else 0.1 if distance <= 10 else 0)
    confidence -= 0.1 * sum((extraction.need_clarity == "vague", repaired, no_reply))
    if injection:
        confidence -= 0.3

    label = "Cold" if points < 30 else "Warm"
    if points >= 65:
        if extraction.need_clarity == "clear" and sum((viable, urgency in {"urgent", "soon"}, authority == "yes")) >= 2:
            label = "Warm" if below_minimum else "Hot"
        else:
            signals.append("hot_gate_failed")
            confidence -= 0.15
    if no_reply and extraction.need_clarity != "clear":
        label = "Cold"
        explanations = ["no reply; need still unclear"]
    reason = f"{label}: {', '.join(explanations[:4]) or 'no qualifying signals'}."
    return ScoreResult(label, points, reason, round(max(0.05, min(0.95, confidence)), 2), signals, missing)
