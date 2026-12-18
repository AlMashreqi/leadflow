import math
import re
import unicodedata
from dataclasses import dataclass

from .models import Extraction

FX = {"USD": 1, "INR": 0.0115, "EUR": 1.08, "GBP": 1.27, "AED": 0.27}
HARD_COLD = {"spam", "job_or_internship", "student_project", "vendor_pitch", "out_of_scope"}
BUDGET_DISPUTES = {"budget_disputed", "budget_unconvertible"}
CURRENCIES = {"$": "USD", "₹": "INR", "€": "EUR", "£": "GBP", "rs": "INR", "rupees": "INR"}
CURRENCY = r"(?:USD|INR|EUR|GBP|AED|CAD|AUD|JPY|CHF|SGD|[$₹€£]|rs\.?|rupees)"
CURRENCY_TOKEN = re.compile(rf"(?<![a-z]){CURRENCY}(?![a-z])", re.I)
LAKH_UNITS = {"l", "lac", "lacs", "lakh", "lakhs"}
NUMBER = r"(?:\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3}|\d+)(?:\.\d+)?"
AMOUNT = re.compile(
    rf"(?<!\w)(?P<before>{CURRENCY})?\s*(?P<amount>{NUMBER})"
    rf"(?:\s*[-–]\s*(?P<range_currency>{CURRENCY})?\s*(?P<upper>{NUMBER}))?"
    rf"\s*(?P<unit>lakhs?|lacs?|l|k|thousand|m|million)?\b\s*(?P<after>{CURRENCY})?(?!\w)",
    re.I,
)
EXPLICIT_BUDGET = re.compile(r"\b(?:budget|maximum|max|spend|approved)\b[^.!?;\n]{0,70}", re.I)
UNDECIDED_BUDGET = re.compile(
    r"\bno (?:fixed |set |approved )?budget\b|\bhaven['’]t set (?:a |the )?budget\b|"
    r"\bbudget\s+(?:(?:is\s+)?not|isn['’]t)\s+(?:yet\s+)?(?:set|fixed|approved|finali[sz]ed|decided)\b|"
    r"\bbudget\b[^.!?;\n]{0,30}\b(?:undecided|tbd|nahi hua|pending approval|yet to be (?:set|approved))\b|"
    r"\bstill deciding\b[^.!?;\n]{0,40}\bbudget\b|"
    r"\b(?:rejected|out of reach|not|hasn['’]t been decided)\b",
    re.I,
)


@dataclass
class ScoreResult:
    score: str
    points: int
    reason: str
    confidence: float
    signals: list[str]
    missing: list[str]


def ground(extraction: Extraction, inbound_text: str, *, raw_text="", previous=None) -> tuple[Extraction, list[str]]:
    text = " ".join(unicodedata.normalize("NFKC", inbound_text).casefold().split())
    raw = " ".join(unicodedata.normalize("NFKC", raw_text).casefold().split())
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
        if normalized and normalized in raw:
            if previous is not None:
                updates[span_field] = getattr(previous, span_field)
                updates[fact_field] = getattr(previous, fact_field)
                if fact_field == "budget_amount":
                    updates["budget_currency"] = previous.budget_currency
            continue
        signals.append(f"ungrounded_{fact_field}")
    budget_text = updates.get("budget_text", extraction.budget_text) or ""
    if UNDECIDED_BUDGET.search(budget_text):
        updates.update(budget_amount=None, budget_currency=None)
        return extraction.model_copy(update=updates), signals
    amount = updates.get("budget_amount", extraction.budget_amount)
    currency = (updates.get("budget_currency", extraction.budget_currency) or "").upper()
    quoted = money(budget_text)
    if quoted is not None and amount is not None:
        if not math.isclose(amount, quoted[0]) or currency != quoted[1]:
            signals.append("budget_corrected_from_quote")
        amount, currency = quoted
        updates.update(budget_amount=amount, budget_currency=currency)
    elif (
        extraction.budget_amount is not None and "ungrounded_budget_amount" in signals
        or amount is not None and not matches_budget_range(budget_text, amount, currency)
        or amount is None and any(has_money_evidence(fragment[0]) for fragment in EXPLICIT_BUDGET.finditer(inbound_text))
    ):
        updates.update(budget_text=None, budget_amount=None, budget_currency=None)
        signals.append("budget_disputed")
    if amount is not None and currency not in FX and "budget_disputed" not in signals:
        signals.append("budget_unconvertible")
    return extraction.model_copy(update=updates), signals


def has_money_evidence(text: str) -> bool:
    return any(
        match["before"] or match["after"] or match["range_currency"] or (match["unit"] or "").lower() in LAKH_UNITS
        for match in AMOUNT.finditer(text)
    )


def currency_code(token: str) -> str:
    token = token.rstrip(".")
    return CURRENCIES.get(token.lower(), token.upper())


def money(text: str, *, allow_range=False) -> tuple[float, str] | None:
    matches = list(AMOUNT.finditer(text))
    if len(matches) != 1:
        return None
    match = matches[0]
    if match["upper"] and not allow_range:
        return None
    if len({currency_code(token) for token in CURRENCY_TOKEN.findall(text)}) > 1:
        return None
    unit = (match["unit"] or "").lower()
    if not unit and re.match(r"\s*(?:grand|hundred|crores?|cr|billions?|bn|trillions?|tn)\b", text[match.end():], re.I):
        return None
    token = match["before"] or match["after"] or match["range_currency"]
    currency = currency_code(token) if token else "INR" if unit in LAKH_UNITS else None
    if currency is None:
        return None
    value = float(match["amount"].replace(",", ""))
    if unit in LAKH_UNITS:
        value *= 100_000
    elif unit in {"k", "thousand"}:
        value *= 1_000
    elif unit in {"m", "million"}:
        value *= 1_000_000
    return (value, currency) if math.isfinite(value) else None


def matches_budget_range(text: str, amount: float, currency: str) -> bool:
    quoted = money(text, allow_range=True)
    return quoted is not None and math.isclose(amount, quoted[0]) and currency == quoted[1]


def budget_usd(extraction: Extraction) -> float | None:
    if UNDECIDED_BUDGET.search(extraction.budget_text or ""):
        return None
    rate = FX.get((extraction.budget_currency or "").upper())
    return extraction.budget_amount * rate if rate and extraction.budget_amount is not None else None


def readiness(extraction: Extraction) -> int:
    usd = budget_usd(extraction)
    return sum((usd is not None and usd >= 1_000, extraction.urgency in {"urgent", "soon"},
                extraction.decision_maker == "yes"))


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

    usd = budget_usd(extraction)
    viable = usd is not None and usd >= 1_000
    below_minimum = usd is not None and not viable
    if viable:
        points += 25 if usd >= 5_000 else 20
        signals.append("viable_budget")
        explanations.append(f"budget ≈${usd:,.0f}")
    elif below_minimum:
        signals.append("budget_below_minimum")
        explanations.append("budget below minimum")
    elif (
        extraction.budget_amount is not None and extraction.budget_text and not no_reply
        and not UNDECIDED_BUDGET.search(extraction.budget_text)
    ):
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
        if extraction.need_clarity == "clear" and readiness(extraction) >= 2:
            label = "Warm" if below_minimum or BUDGET_DISPUTES.intersection(signals) else "Hot"
        else:
            signals.append("hot_gate_failed")
            confidence -= 0.15
    if no_reply and extraction.need_clarity != "clear":
        label = "Cold"
        explanations = ["no reply; need still unclear"]
    reason = f"{label}: {', '.join(explanations[:4]) or 'no qualifying signals'}."
    return ScoreResult(label, points, reason, round(max(0.05, min(0.95, confidence)), 2), signals, missing)
