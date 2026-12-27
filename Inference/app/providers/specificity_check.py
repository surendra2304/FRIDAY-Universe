"""UTP-272: deterministic specificity check for overlapping categories.

Local benign fixture phrases only; tool invocation disabled, nothing
is dispatched. Each category scores by its specific multi-word
signals, which outweigh incidental shared single words, so the
specific category wins overlaps. When the top two specific scores
tie, the typed outcome is a clarification request rather than a
misroute. Outputs are repeatable: same input, same category and
reason metadata, every run.

Identity disposition: the input text is never echoed in the output.
Credential-shaped input (marker words, split or fullwidth/homoglyph
marker shadows, and shaped key prefixes) is refused whole as a
typed clarification with zeroed scores, never classified. Only an
exact ``str`` is read; subclasses are never invoked. Control and
zero-width characters are refused; fullwidth benign text is
NFKC-normalised before token matching. A signal preceded by a
negation does not score for its category.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

# Specific phrases weigh 3; incidental shared words weigh 1.
_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





_SIGNALS: dict[str, dict[tuple[str, ...], int]] = {
    "fleet_status": {("fleet", "status"): 3, ("agent", "health"): 3,
                     ("status",): 1, ("fleet",): 1},
    "memory": {("remember", "this"): 3, ("recall", "memory"): 3,
               ("memory",): 1, ("remember",): 1},
    "build": {("build", "the"): 3, ("write", "code"): 3,
              ("build",): 1, ("code",): 1},
    "content": {("write", "a", "poem"): 3, ("draft", "content"): 3,
                ("write",): 1, ("content",): 1},
}

_MAX_LEN = 10000
_MAX_TOKENS = 512

# Cyrillic/Greek lookalikes folded to Latin for the credential screen
# only, so a homoglyph marker shadow cannot evade it. Benign
# classification uses NFKC + casefold tokens, so homoglyph words
# simply match no signal and clarify.
_CONFUSABLES = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
    "х": "x", "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d",
    "ο": "o", "α": "a", "е": "e", "ρ": "p", "τ": "t", "κ": "k",
    "ν": "v", "χ": "x", "ω": "w", "ß": "ss",
}

_MARKER_WORDS = (
    "token", "secret", "password", "passwd", "apikey", "credential",
    "credentials", "privatekey", "bearer", "authorization",
    "githubpat", "accesskey", "secretkey", "clientsecret",
)

# Shaped key prefixes, matched against folded tokens. A bare prefix
# token (``ghp`` from ``ghp_...``, ``sk`` from ``sk-...``) also
# refuses when a following token carries the key body.
_SHAPED_TOKEN = re.compile(
    r"^(?:"
    r"(?:sk|ghp|gho|ghu|ghs|ghr|githubpat|xox[bpars]|aiza)[a-z0-9]{4,}"
    r"|(?:akia|asia)[a-z0-9]{12,}"
    r"|eyj[a-z0-9]{10,}"
    r"|[a-f0-9]{8}[a-f0-9]{4}[a-f0-9]{4}[a-f0-9]{4}[a-f0-9]{12}"
    r")$"
)
_PREFIX_TOKENS = {"sk", "ghp", "gho", "ghu", "ghs", "ghr", "xoxb",
                  "xoxp", "xoxa", "xoxr", "xoxs"}

_NEGATIONS = {"not", "no", "never", "dont", "doesnt", "didnt",
              "cant", "cannot", "wont", "isnt", "arent", "without"}


def _clarification(scores: dict[str, int] | None = None) -> dict[str, Any]:
    return {"status": "clarification_needed", "category": None,
            "scores": scores if scores is not None
            else {category: 0 for category in _SIGNALS},
            "dispatched": False,
            "reason": "ambiguous_or_no_specific_signal"}


def _fold(text: str) -> str:
    folded = unicodedata.normalize("NFKC", text).casefold()
    return "".join(_CONFUSABLES.get(ch, ch) for ch in folded)


def _credential_shaped(tokens: list[str]) -> bool:
    for index, token in enumerate(tokens):
        if _SHAPED_TOKEN.match(token):
            return True
        if token in _PREFIX_TOKENS and index + 1 < len(tokens) \
                and len(tokens[index + 1]) >= 3:
            return True
        # Long mixed alphanumeric blob: shaped like a key body.
        if len(token) >= 32 and any(ch.isdigit() for ch in token) \
                and any(ch.isalpha() for ch in token):
            return True
    # Marker words, including split shadows ("sec ret", "s e c r e t",
    # "api key", "private key"): a marker formed by joining
    # consecutive tokens refuses. A single longer benign word that
    # merely contains a marker ("secretary") does not.
    for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "xoxb", "eyj"):
        for start in range(len(tokens)):
            joined = ""
            for token in tokens[start:]:
                joined += token
                if joined.startswith(marker) and len(joined) > len(marker):
                    return True
                if len(joined) >= len(marker) + 4 or not (marker.startswith(joined) or joined.startswith(marker)):
                    break
    for marker in _MARKER_WORDS:
        for start in range(len(tokens)):
            joined = ""
            for token in tokens[start:]:
                joined += token
                if joined == marker:
                    return True
                if len(joined) >= len(marker) \
                        or not marker.startswith(joined):
                    break
        for token in tokens:
            if re.fullmatch(marker + r"[0-9]+", token):
                return True
    return False


def _negated(tokens: list[str], start: int) -> bool:
    window = tokens[max(0, start - 6):start]
    if any(token in _NEGATIONS for token in window):
        return True
    # "don t" / "do not" as separate tokens.
    return any(window[i:i + 2] in (["don", "t"], ["do", "not"])
               for i in range(len(window) - 1))


def classify(text: str) -> dict[str, Any]:
    if type(text) is not str or not text or len(text) > _MAX_LEN \
            or text != text.strip():
        return _clarification()
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return _clarification()
    # Control / format characters (zero-width, BOM, NUL, ...) refuse;
    # tab and newline remain ordinary whitespace separators.
    if any(unicodedata.category(ch) in ("Cc", "Cf")
           and ch not in "\t\n\r" for ch in text):
        return _clarification()
    tokens = re.findall(r"[a-z0-9]+", _fold(text))
    if not tokens or len(tokens) > _MAX_TOKENS:
        return _clarification()
    if _credential_shaped(tokens) or _screen_shaped(text):
        return _clarification()
    scores: dict[str, int] = {}
    for category, signals in _SIGNALS.items():
        total = 0
        for phrase, weight in signals.items():
            width = len(phrase)
            for start in range(len(tokens) - width + 1):
                if tuple(tokens[start:start + width]) == phrase \
                        and not _negated(tokens, start):
                    total += weight
                    break
        scores[category] = total
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    top_category, top_score = ranked[0]
    second_score = ranked[1][1]
    if top_score == 0 or top_score == second_score:
        return _clarification(scores)
    return {"status": "classified", "category": top_category,
            "scores": scores, "dispatched": False,
            "reason": "specific_signal_wins"}
