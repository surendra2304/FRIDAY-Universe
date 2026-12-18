"""English and Telugu tokens shared by voice dispatch and delivery checks."""

import re
import unicodedata


_DIGITS = str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")
_NUMBER_WORDS = {
    word: str(value)
    for words in (
        "zero one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen",
        "సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది పది "
        "పదకొండు పన్నెండు పదమూడు పద్నాలుగు పదిహేను పదహారు పదిహేడు పద్దెనిమిది పంతొమ్మిది",
    )
    for value, word in enumerate(words.split())
}
_NUMBER_WORDS.update(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(),
                         map(str, range(20, 100, 10))))
_NUMBER_WORDS.update(zip(
    "ఇరవై ముప్పై నలభై యాభై అరవై డెబ్బై ఎనభై తొంభై".split(),
    map(str, range(20, 100, 10)),
))
# Preserve scale markers separately. Never mistake five hundred for five.
_NUMBER_WORDS.update({
    "వంద": "hundred", "వందలు": "hundred", "వెయ్యి": "thousand", "వేలు": "thousand",
    "లక్ష": "lakh", "లక్షలు": "lakh", "కోటి": "crore", "కోట్లు": "crore",
    "పాయింట్": "point",
})
_NUMBER = re.compile(
    r"(?:(?P<sign>[+-]|\bminus\b|\bnegative\b|\bplus\b|(?<![a-z\u0c00-\u0c7f])(?:మైనస్|ప్లస్)(?=\s|[0-9]))\s*)?"
    r"(?P<value>[0-9]+(?:[,.:/][0-9]+)*|(?<![a-z\u0c00-\u0c7f])(?:"
    + "|".join(_NUMBER_WORDS)
    + r"|hundred|thousand|million|billion|lakh|crore|point)(?![a-z\u0c00-\u0c7f]))"
    r"(?:\s*(?P<clock>[ap]\.?m\.?)(?![a-z]))?",
    re.I,
)


def strip_fact_prefix(payload: str) -> str:
    """Remove command punctuation and vocatives without consuming a minus sign."""
    payload = payload.strip().lstrip(":, –").strip()
    payload = re.sub(r"^(?:boss|for me)(?:[\s,:]+|\.\s*|(?=-))", "", payload, flags=re.I)
    if payload.startswith("-") and not _NUMBER.match(payload.translate(_DIGITS)):
        payload = payload[1:].lstrip()
    return payload


def numeric_values(text: str) -> list[str]:
    """Compare ordered numeric components without guessing compound quantities."""
    normalized = (text or "").translate(_DIGITS).lower().replace("−", "-")
    # A hyphen joining words in twenty-five is not a negative sign.
    normalized = re.sub(r"(?<=[a-z])-(?=[a-z])", " ", normalized)
    values = []
    for match in _NUMBER.finditer(normalized):
        sign, value, clock = match.groups()
        if sign in ("negative", "minus", "మైనస్"):
            sign = "-"
        elif sign in ("plus", "ప్లస్"):
            sign = "+"
        values.append((sign or "") + _NUMBER_WORDS.get(value, value) + (clock or "").replace(".", ""))
    return values


def transcript_tokens(text: str) -> list[str]:
    # Python's \w splits Telugu words at dependent vowels and viramas.
    normalized = unicodedata.normalize("NFC", (text or "").lower())
    normalized = normalized.replace("\u200c", "").replace("\u200d", "")
    normalized = normalized.translate(_DIGITS)
    return re.findall(r"[a-z0-9]+|[\u0c00-\u0c7f]+", normalized)
