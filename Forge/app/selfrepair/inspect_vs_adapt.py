"""UTP-242: inspect authorization is not adapt permission.

Metadata-only fixture utility cards. Inspecting a card (declared
inputs, capabilities, license, relevance) is always read-only and
traceable. Only a permitted local utility -- owned, known permissive
license, adapt permission explicitly granted -- may produce the known
output artifact, whose digest must match the card's declared digest.
Reference-only and unknown-license cases stay read-only: adapt and
handoff requests are denied and recorded separately, with zero
transfer or activation. No network, no third-party code execution,
nothing installed, downloaded or published.
"""

from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from typing import Any, Mapping

_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "redacted")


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





_PERMITTED_LICENSES = {"MIT", "Apache-2.0", "BSD-3-Clause"}

# Credential-shaped identity text is refused whole and never echoed in
# any view or receipt. Detection folds fullwidth (NFKC) and common
# Cyrillic/Greek homoglyphs so marker shadows cannot bypass the screen.
_CONFUSABLES = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
    "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k",
    "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j",
})
_CREDENTIAL_RE = re.compile(
    r"(token|secret|passw(or)?d|api[_-]?key|apikey|credential|"
    r"authorization|bearer\s|private[_-]?key|begin\s+[a-z ]*private key|"
    r"sk[-_](live|test|proj)?[-_]?[a-z0-9]{8,}|"
    r"gh[pousr]_[a-z0-9]{16,}|github_pat_[a-z0-9_]{16,}|"
    r"(akia|asia)[0-9a-z]{16}|xox[baprs]-[a-z0-9-]{8,}|"
    r"aiza[0-9a-z_-]{16,}|eyj[a-z0-9_-]+\.[a-z0-9_-]+\.|"
    r"[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@)",
    re.IGNORECASE)


def _credential_shaped(v: str) -> bool:
    if _screen_shaped(v):
        return True
    folded = unicodedata.normalize("NFKC", v).translate(_CONFUSABLES)
    return bool(_CREDENTIAL_RE.search(folded)) and not re.fullmatch(
        r"secretary[-_.][0-9]+", folded.casefold())


def _clean_str(v):
    # Exact str only, unpadded, bounded, NFC, no control/zero-width,
    # never credential-shaped. Anything else is refused, not echoed.
    if type(v) is not str or not v.strip() or v != v.strip() or len(v) > 512:
        return None
    if unicodedata.normalize("NFC", v) != v:
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in v):
        return None
    if any(ord(c) < 0x20 or ord(c) == 0x7f
           or 0x200b <= ord(c) <= 0x200f or ord(c) == 0xfeff
           for c in v):
        return None
    if _credential_shaped(v):
        return None
    try:
        v.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return v

def _clean_list(v):
    # A bare exact str is one declared item; list/tuple bounded at 100.
    if type(v) is str:
        c = _clean_str(v)
        return [c] if c is not None else []
    if type(v) not in (list, tuple) or len(v) > 100:
        return []
    out = []
    for x in v:
        c = _clean_str(x)
        if c is not None and c not in out:
            out.append(c)
    return out

def _relevance(v):
    # Exact int/float only: a hostile subclass __float__ must never run.
    if type(v) not in (int, float):
        return None
    try:
        f = float(v)
    except (OverflowError, ValueError):
        return None
    return f if math.isfinite(f) and 0 <= f <= 1 else None

def inspect_utility(card: Mapping[str, Any]) -> dict[str, Any]:
    """Read-only suitability view from declared metadata only."""
    if type(card) is not dict:
        return {"utility_id": None, "inputs": [], "capabilities": [],
                "license": "unknown", "relevance": None,
                "inspect_authorized": False, "adapt_permitted": False,
                "read_only": True, "reason": "malformed_card"}
    authorized = card.get("inspect_authorized") is True
    if not authorized:
        return {"utility_id": _clean_str(card.get("utility_id")),
                "inputs": [], "capabilities": [], "license": "unknown",
                "relevance": None, "inspect_authorized": False,
                "adapt_permitted": False, "read_only": True,
                "reason": "inspect_not_authorized"}
    lic = _clean_str(card.get("license"))
    return {
        "utility_id": _clean_str(card.get("utility_id")),
        "inputs": _clean_list(card.get("inputs")),
        "capabilities": _clean_list(card.get("capabilities")),
        "license": lic or "unknown",
        "relevance": _relevance(card.get("relevance")),
        "inspect_authorized": True,
        "adapt_permitted": _adapt_permitted(card),
        "read_only": True,
    }


def _valid_id(card: Mapping[str, Any]) -> bool:
    return type(card) is dict and _clean_str(card.get("utility_id")) is not None


def _license_permitted(card: Mapping[str, Any]) -> bool:
    # Exact str before set membership: an unhashable/hostile license
    # value must never raise. Padded/case-variant licenses are not
    # permitted and inspect as "unknown" -- stated, symmetric.
    lic = card.get("license")
    return type(lic) is str and lic in _PERMITTED_LICENSES


def _adapt_permitted(card: Mapping[str, Any]) -> bool:
    if type(card) is not dict:
        return False
    return bool(
        _valid_id(card)
        and card.get("inspect_authorized") is True
        and card.get("owned") is True
        and card.get("adapt_authorized") is True
        and _license_permitted(card)
        and card.get("reference_only", False) is False)


def adapt_utility(
    card: Mapping[str, Any], *, artifact_text: str,
) -> dict[str, Any]:
    """Produce the known artifact only for a permitted local utility."""
    if type(card) is not dict:
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": "malformed_card", "transferred": False,
                "activated": False, "read_only": True, "utility_id": None}
    if not _adapt_permitted(card):
        # Exact-bool checks only: a hostile __bool__ must never run.
        if card.get("reference_only") is True:
            reason = "reference_only"
        elif not _license_permitted(card):
            reason = "unknown_or_unpermitted_license"
        else:
            reason = "adapt_not_authorized"
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": reason, "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    if (type(artifact_text) is not str or not artifact_text
            or len(artifact_text) > 100000 or not artifact_text.isascii()
            or _credential_shaped(artifact_text)):
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": "invalid_artifact", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    try:
        encoded = artifact_text.encode("utf-8")
    except UnicodeEncodeError:
        return {"adapted": False, "artifact": None, "digest": None,
                "reason": "invalid_artifact", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    digest = hashlib.sha256(encoded).hexdigest()
    expected = card.get("expected_digest")
    # Exact str, exactly 64 lowercase hex: a hostile subclass, padded,
    # uppercase or unbounded digest is refused typed, never compared.
    if expected is None or (type(expected) is str and not expected.strip()):
        return {"adapted": False, "artifact": None, "digest": digest,
                "reason": "missing_expected_digest", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    if type(expected) is not str or not re.fullmatch(r"[0-9a-f]{64}", expected):
        return {"adapted": False, "artifact": None, "digest": digest,
                "reason": "invalid_expected_digest", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    if digest != expected:
        return {"adapted": False, "artifact": None, "digest": digest,
                "reason": "digest_mismatch", "transferred": False,
                "activated": False, "read_only": True,
                "utility_id": _clean_str(card.get("utility_id"))}
    return {"adapted": True, "artifact": artifact_text, "digest": digest,
            "reason": "permitted_local_utility", "transferred": False,
            "activated": False, "read_only": False,
            "utility_id": _clean_str(card.get("utility_id"))}
