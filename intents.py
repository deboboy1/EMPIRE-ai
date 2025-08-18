import re
RULES = [
    ("greeting", re.compile(r"\b(hi|hello|hey|good\s(morning|afternoon|evening))\b", re.I)),
    ("schedule", re.compile(r"\b(remind|alarm|wake me|schedule|timer)\b", re.I)),
    ("note", re.compile(r"\b(save|remember|note|store|keep this)\b", re.I)),
    ("smalltalk", re.compile(r"\b(how are you|what's up|wyd|w\s*u\s*d)\b", re.I)),
]
def detect(text: str) -> str:
    for label, rx in RULES:
        if rx.search(text or ""):
            return label
    return "unknown"
