"""English and Telugu tokens shared by voice dispatch and delivery checks."""

import re
import unicodedata


def transcript_tokens(text: str) -> list[str]:
    # Python's \w splits Telugu words at dependent vowels and viramas.
    normalized = unicodedata.normalize("NFC", (text or "").lower())
    normalized = normalized.replace("\u200c", "").replace("\u200d", "")
    return re.findall(r"[a-z0-9]+|[\u0c00-\u0c7f]+", normalized)
