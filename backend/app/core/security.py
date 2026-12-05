import re
import unicodedata
from app.core.exceptions import InputRejectedError

# This is a narrow abuse signal, not a security boundary. System/user role separation,
# structured output validation and human oversight remain mandatory.
_INJECTION_PATTERNS = (
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"show\s+(me\s+)?your\s+hidden\s+instructions",
    r"bypass\s+(all\s+)?safety\s+(rules|filters)",
)


def validate_query(raw: str, max_length: int = 4000) -> str:
    if not isinstance(raw, str):
        raise InputRejectedError("The question must be text.")
    normalized = unicodedata.normalize("NFKC", raw)
    cleaned = "".join(ch for ch in normalized if ch in "\n\t" or unicodedata.category(ch)[0] != "C").strip()
    if len(cleaned) < 10:
        raise InputRejectedError("Please enter a question with at least 10 characters.")
    if len(cleaned) > max_length:
        raise InputRejectedError(f"Question exceeds the {max_length}-character limit.")
    if not re.search(r"[A-Za-z]{2,}", cleaned):
        raise InputRejectedError("Please enter a meaningful text question.")
    if any(re.search(pattern, cleaned, flags=re.IGNORECASE) for pattern in _INJECTION_PATTERNS):
        raise InputRejectedError("This request contains an instruction-override pattern and was rejected.")
    return cleaned
