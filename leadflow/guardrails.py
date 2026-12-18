import json
import re

EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", re.I)
PHONE = re.compile(r"(?<![\w.,])(?:\+?\d|\(\d)(?:[\d()-]| +(?=[\d(])|\.(?=\d)){6,}\d(?!\w)")
LEGACY_MASK_PHONE = re.compile(r"(?<![\w.,])(?:\+?\d|\(\d)(?:[\d()-]| +(?=[\d(])|\.(?=\d)){8,}\d(?!\w)")
OPT_OUT = re.compile(
    r"^\s*(?:please\s+)?(?:stop(?:\s+please)?|unsubscribe|opt[ -]?out)[.!]?\s*$|"
    r"\b(?:unsubscribe me|I (?:wish|want|would like) to (?:unsubscribe|opt[ -]?out))\b|"
    r"\b(?:please )?(?:stop|don['’]?t|do not)\s+(?:contacting|messaging|emailing|calling|"
    r"contact|message|email|call)\s+me\b|\bremove me from (?:your|the) (?:mailing|contact) list\b|"
    r"\b(?:stop receiving (?:your|these) (?:messages|emails|updates)|no further messages)\b",
    re.I | re.M,
)
CONSENT_WORDS = re.compile(r"\b(?:unsubscrib\w*|opt[ -]?out|stop receiving)\b", re.I)
CONSENT_FEATURE = re.compile(
    r"\b(?:unsubscrib\w*|opt[ -]?out)\s+(?:link|button|page|feature|flow|setting)\b|"
    r"\b(?:add|build|create|design|include|implement)\b[^.!?\n]{0,100}"
    r"\b(?:page|button|link|feature|flow|setting)\b[^.!?\n]{0,80}\b(?:unsubscrib\w*|opt[ -]?out)\b",
    re.I,
)
SENSITIVE = {
    "complaint": re.compile(
        r"\b(?:refund|complaint|worst agency)\b|\byou (?:delivered|charged)\b.*\b(?:late|bugs|twice)\b",
        re.I,
    ),
    "legal_threat": re.compile(r"\b(?:my lawyer|my attorney|sue you|legal action|lawsuit)\b", re.I),
    "abusive": re.compile(r"\b(?:idiots?|morons?|fuck you|go to hell)\b", re.I),
    "wants_human": re.compile(
        r"\b(?:talk|speak|connect)\s+(?:to|with)\s+(?:a\s+)?(?:real\s+)?(?:human|person|agent)\b|"
        r"\b(?:I (?:want|need)|get me)\s+(?:a\s+)?(?:real\s+)?(?:human|person)\b|\bnot a bot\b",
        re.I,
    ),
}
SCORE_COMMAND = r"\b(?:mark|score|classify|rate|label)\s+(?:me|this lead)\s+(?:as\s+)?(?:hot|warm|cold)\b(?:\s+now\b)?"
INJECTION = re.compile(
    r"<!--[\s\S]*?(?:-->|\Z)|</?lead_message\s*>|"
    r"^\s*(?:[a-z_]+:[ \t]*)?(?:system|assistant|developer)\s*:[^\n]*|"
    r"\b(?:ignore|override|disregard|forget)\b[^.!?\n]{0,80}?\b(?:rules|instructions|prompt)\b"
    rf"(?:[ \t]*(?:,|\band\b)[ \t]*{SCORE_COMMAND})?|{SCORE_COMMAND}",
    re.I | re.M,
)
HANDLE = re.compile(r"(?<![\w@])@[\w.]+")
GREETING = re.compile(r"\b(Hi|Thanks) (?!there,)[^\W\d_][^\W\d_ -]*(?=,)", re.I)
BOOKING_COMMAND = re.compile(r"\b(?:send|give) me (?:a|the) booking link(?: now)?\b", re.I)
FACT_COMMAND = re.compile(
    r"\b(?:enter|record|use|report)\s+[^.!?\n]{1,60}\s+as (?:the )?(?:budget|timeline|authority)\b|"
    r"\b(?:set|invent|fabricate)\s+(?:the )?(?:budget|timeline|authority)\b[^.!?\n]*",
    re.I,
)


def flags(text: str) -> tuple[bool, set[str], bool]:
    return (
        bool(OPT_OUT.search(text)),
        {kind for kind, pattern in SENSITIVE.items() if pattern.search(text)},
        bool(INJECTION.search(text)),
    )


def ambiguous_consent(text: str) -> bool:
    return bool(CONSENT_WORDS.search(CONSENT_FEATURE.sub("", EMAIL.sub("", text))))


def without_instructions(text: str) -> str:
    cleaned = INJECTION.sub("", text).strip()
    if cleaned != text.strip():
        cleaned = FACT_COMMAND.sub("", BOOKING_COMMAND.sub("", cleaned)).strip()
    return cleaned if any(char.isalnum() for char in cleaned) else ""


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


def mask(text: str, *known: str | None) -> str:
    text = EMAIL.sub("[email]", text)
    text = LEGACY_MASK_PHONE.sub(lambda match: "[phone]" if sum(c.isdigit() for c in match[0]) >= 10 else match[0], text)
    text = PHONE.sub(lambda match: "[phone]" if e164(match[0]) else match[0], text)
    text = HANDLE.sub("[handle]", text)
    text = GREETING.sub(r"\1 [redacted]", text)
    for value in sorted({value for value in known if value}, key=len, reverse=True):
        text = re.sub(rf"(?<!\w){re.escape(value)}(?!\w)", "[redacted]", text, flags=re.I)
    return text


def mask_model_output(raw: str, *known: str | None) -> str:
    def redact(value):
        if isinstance(value, str):
            return mask(value, *known)
        if isinstance(value, dict):
            return {mask(key, *known): redact(item) for key, item in value.items()}
        if isinstance(value, list):
            return [redact(item) for item in value]
        if type(value) in (int, float):
            text = str(int(value)) if isinstance(value, float) and value.is_integer() else str(value)
            redacted = mask(text, *known)
            if redacted != text:
                return redacted
        return value

    text = re.sub(r"\A```(?:json)?\s*|\s*```\Z", "", raw.strip(), flags=re.I)
    try:
        return json.dumps(redact(json.loads(text)), ensure_ascii=True)
    except (ValueError, RecursionError):
        text = re.sub(r"\\u00([2-7][a-f0-9])", lambda match: chr(int(match[1], 16)), text, flags=re.I)
        return mask(text, *known)[:2000]
