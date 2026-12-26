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
