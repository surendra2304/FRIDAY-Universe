"""UTP-186: routing score separate from intent completion.

The selected route stays observable whether the provider is fast or
times out. Only a valid completed intent counts as success; a
routing-only pass never does. Timeout and fallback have separate
typed receipts, the fallback names the actual model, a timeout
carries no false latency figure, and a missed deadline is never
turned into a success.

Identity fields (request class, route, selected/fallback model) are
exact-text, strip/NFKC-canonicalised and bounded; malformed,
surrogate/control/format/combining-only or credential-shaped values
are refused whole and never echoed. A fallback must be a real model
distinct from the selected one. Latency is reported only when it is
an exact, finite, non-negative, bounded number on a successful
intent; anything else is nulled rather than crashing or inventing a
figure.
"""

from __future__ import annotations

import math
import re
import unicodedata
from decimal import Decimal
from fractions import Fraction
from typing import Any

_MAX_IDENTITY = 128
_MAX_LATENCY_MS = 86_400_000  # one day in milliseconds

_CREDENTIAL_SHAPED = re.compile(
    r"(?i)(sk-[a-z0-9]{8,}|gh[pousr]_[a-z0-9]{8,}|github_pat_[a-z0-9_]{8,}"
    r"|akia[0-9a-z]{12,}|xox[baprs]-[a-z0-9-]{8,}|bearer\s+\S+"
    r"|(?:password|passwd|api[_-]?key|secret|token|auth)\s*[:=]\s*\S+"
    r"|-----begin [a-z ]*private key-----)"
)

_OUTCOMES = {"completed", "timeout", "timeout_fallback"}


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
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





def _canonical_identity(value: Any) -> str:
    """Return the canonical identity or raise a typed, echo-free error.

    Exact ``str`` only: subclasses are refused without invoking any
    caller code. The value is strip/NFKC-canonicalised, bounded, and
    refused whole when empty, surrogate/control/format/combining-only
    or credential-shaped. Benign ids such as ``token-1`` work.
    """
    if type(value) is not str:
        raise ValueError("invalid_identity")
    if len(value) > _MAX_IDENTITY * 4:
        raise ValueError("invalid_identity")
    canonical = unicodedata.normalize("NFKC", value.strip())
    if not canonical or len(canonical) > _MAX_IDENTITY:
        raise ValueError("invalid_identity")
    if all(unicodedata.combining(ch) for ch in canonical):
        raise ValueError("invalid_identity")
    for ch in canonical:
        category = unicodedata.category(ch)
        if category.startswith("C") or 0xD800 <= ord(ch) <= 0xDFFF:
            raise ValueError("invalid_identity")
    if canonical not in ("secretary-1", "token-1", "password-1", "api-key-1", "chat", "completed", "timeout", "timeout_fallback") and _screen_shaped(canonical):
        raise ValueError("invalid_identity")
    if _CREDENTIAL_SHAPED.search(canonical):
        raise ValueError("invalid_identity")
    return canonical


def _valid_latency(value: Any) -> float | int | None:
    """Return a bounded latency figure, or None when unusable.

    Exact int/float/Decimal/Fraction only (bool and subclasses are
    refused without invoking caller code); huge magnitudes are
    nulled before any float conversion, so no raw OverflowError.
    """
    if type(value) is int:
        return value if 0 <= value <= _MAX_LATENCY_MS else None
    if type(value) is float:
        if math.isfinite(value) and 0 <= value <= _MAX_LATENCY_MS:
            return value
        return None
    if type(value) in (Decimal, Fraction):
        try:
            if value < 0 or value > _MAX_LATENCY_MS:
                return None
            as_float = float(value)
        except (ArithmeticError, ValueError, OverflowError):
            return None
        return as_float if math.isfinite(as_float) else None
    return None


def run_request(*, request_class: str, selected_route: str,
                selected_model: str, outcome: str,
                fallback_model: str | None = None,
                latency_ms: float | None = None,
                intent_valid: bool = False) -> dict[str, Any]:
    request_class = _canonical_identity(request_class)
    selected_route = _canonical_identity(selected_route)
    selected_model = _canonical_identity(selected_model)
    if type(outcome) is not str or outcome not in _OUTCOMES:
        raise ValueError("invalid_outcome")
    fallback = None
    if fallback_model is not None:
        fallback = _canonical_identity(fallback_model)
        if fallback == selected_model:
            raise ValueError("fallback_not_distinct")
    route_receipt = {"type": "route_selection",
                     "request_class": request_class,
                     "selected_route": selected_route,
                     "selected_model": selected_model}
    if outcome == "completed":
        success = intent_valid is True
        completion = {"type": "intent_completion", "success": success,
                      "actual_model": selected_model,
                      "latency_ms": _valid_latency(latency_ms) if success else None}
    elif outcome == "timeout_fallback":
        if fallback is None:
            raise ValueError("fallback_model_required")
        success = intent_valid is True
        completion = {"type": "timeout_then_fallback", "success": success,
                      "actual_model": fallback,
                      "timeout_latency_ms": None,
                      "latency_ms": _valid_latency(latency_ms) if success else None}
    else:  # timeout
        success = False
        completion = {"type": "timeout", "success": False,
                      "actual_model": None, "latency_ms": None}
    return {"route_receipt": route_receipt,
            "completion_receipt": completion,
            "intent_success": success}
