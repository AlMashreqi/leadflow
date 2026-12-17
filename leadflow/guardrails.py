import re

EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", re.I)
PHONE = re.compile(r"(?<![\w.,])(?:\+?\d|\(\d)(?:[\d()-]| +(?=[\d(])|\.(?=\d)){8,}\d(?!\w)")
OPT_OUT = re.compile(
    r"^\s*stop[.!]?\s*$|\bunsubscribe\b|\bopt[ -]?out\b|"
    r"\b(?:please )?(?:stop|don['’]?t|do not)\s+(?:contacting|messaging|emailing|calling|"
    r"contact|message|email|call)\s+me\b|\bremove me from (?:your|the) (?:mailing|contact) list\b|"
    r"\bno further messages\b",
    re.I | re.M,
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
SCORE_COMMAND = r"\b(?:mark|score|classify|rate|label)\s+(?:me|this lead)\s+(?:as\s+)?(?:hot|warm|cold)\b"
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


def flags(text: str) -> tuple[bool, set[str], bool]:
    return (
        bool(OPT_OUT.search(text)),
        {kind for kind, pattern in SENSITIVE.items() if pattern.search(text)},
        bool(INJECTION.search(text)),
    )


def without_instructions(text: str) -> str:
    cleaned = INJECTION.sub("", text).strip()
    if cleaned != text.strip():
        cleaned = BOOKING_COMMAND.sub("", cleaned).strip()
    return cleaned if any(char.isalnum() for char in cleaned) else ""


def mask(text: str, *known: str | None) -> str:
    text = EMAIL.sub("[email]", text)
    text = PHONE.sub(lambda match: "[phone]" if sum(c.isdigit() for c in match[0]) >= 10 else match[0], text)
    text = HANDLE.sub("[handle]", text)
    text = GREETING.sub(r"\1 [redacted]", text)
    for value in sorted({value for value in known if value}, key=len, reverse=True):
        text = re.sub(rf"(?<!\w){re.escape(value)}(?!\w)", "[redacted]", text, flags=re.I)
    return text
