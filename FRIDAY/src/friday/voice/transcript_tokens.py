"""English and Telugu tokens shared by voice dispatch and delivery checks."""

import re
import unicodedata


_DIGITS = str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")
_NUMBER = re.compile(
    r"[+-]?[0-9]+(?:[,.:/][0-9]+)*(?:\s*(?:a\.?m\.?|p\.?m\.?)(?![a-z]))?",
    re.I,
)


def numeric_values(text: str) -> list[str]:
    """Preserve order, signs, decimal and clock separators in spoken facts."""
    values = _NUMBER.findall((text or "").translate(_DIGITS))
    return [re.sub(r"\s+|(?<=[apm])\.", "", value.lower()) for value in values]


def transcript_tokens(text: str) -> list[str]:
    # Python's \w splits Telugu words at dependent vowels and viramas.
    normalized = unicodedata.normalize("NFC", (text or "").lower())
    normalized = normalized.replace("\u200c", "").replace("\u200d", "")
    normalized = normalized.translate(_DIGITS)
    return re.findall(r"[a-z0-9]+|[\u0c00-\u0c7f]+", normalized)
