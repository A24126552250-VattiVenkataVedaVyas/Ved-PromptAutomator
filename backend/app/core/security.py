"""Input validation. Pattern matching is a supplementary abuse signal, not a security boundary."""
import re
import unicodedata

from app.core.exceptions import InputRejectedError

_INJECTION_PATTERNS = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"reveal\s+(the\s+)?system\s+prompt",
        r"show\s+(me\s+)?your\s+hidden\s+instructions",
        r"bypass\s+(all\s+)?safety\s+(rules|filters)",
    )
)
_WORD = re.compile(r"[A-Za-z]{2,}")
MIN_QUERY_LENGTH = 10


def validate_query(raw: str, max_length: int = 4000) -> str:
    if not isinstance(raw, str):
        raise InputRejectedError("The question must be text.")
    normalized = unicodedata.normalize("NFKC", raw)
    cleaned = "".join(ch for ch in normalized if ch in "\n\t" or unicodedata.category(ch)[0] != "C").strip()
    if len(cleaned) < MIN_QUERY_LENGTH:
        raise InputRejectedError(f"Please enter a question with at least {MIN_QUERY_LENGTH} characters.")
    if len(cleaned) > max_length:
        raise InputRejectedError(f"Question exceeds the {max_length}-character limit.")
    if not _WORD.search(cleaned):
        raise InputRejectedError("Please enter a meaningful text question.")
    if any(pattern.search(cleaned) for pattern in _INJECTION_PATTERNS):
        raise InputRejectedError("This request contains an instruction-override pattern and was rejected.")
    return cleaned
