"""UTP-018: route a long request above the small-context limit.

Offline fixture only; no production providers or credentials. Providers
carry a configured context limit and a fake handler that records every
call. Routing considers only providers whose limit fits the measured
input count, in preference order, so a small-context provider is never
called for an oversized request and nothing is truncated to fit. The
chosen provider sees the full fixture exactly once; the receipt
identifies the actual model, measured input count and finish status.
A rate limit on the preferred eligible route falls through to the next
eligible provider; when no eligible provider can serve, the outcome is
a typed failure, never a truncated success.

Hardening (fix for PR #4865, verdict 8075793842): provider identity is
snapshotted and validated before any call, so surrogate, padded,
oversized or credential-shaped model identities never complete and are
never echoed, and identity mutation during ``complete()`` cannot
rewrite the receipt. Provider receipts are bound to the snapshot: a
rogue receipt with a mismatched model, finish status or output type is
rejected. Provider errors are typed and never leak raw exception text.
The provider iterable is materialised exactly once (generators count
correctly), duplicate model identities aggregate their call counts,
and malformed provider collections return a typed failure with zero
calls instead of raising.
"""

from __future__ import annotations

import re
import time
import unicodedata
from typing import Any

_MAX_MODEL_ID = 256
_MAX_TEXT = 10_000_000
_MAX_OUTPUT = 1_000_000
_MAX_TOKENS = 100_000_000
_MAX_PROVIDERS = 1_000

_MODEL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]*$")
_SECRET_RE = re.compile(
    r"(?i)(?:(?:sk|ghp|github[\s_./:+%-]*pat|akia|xox[baprs])"
    r"[\s_./:+%-]*[A-Za-z0-9]{4,}|-----BEGIN"
    r"|bearer[\s_./:+%-]+\S"
    r"|(?:api[\s_./:+%-]*key|pass[\s_./:+%-]*word|passwd|secret|token|credential)"
    r"[\s_./:+%-]*[:=]|eyJ[A-Za-z0-9_-]{8,})")


class RateLimited(Exception):
    """Fake provider rate-limit signal for the offline fixture."""


class FakeProvider:
    """Deterministic provider double recording every call it receives."""

    def __init__(self, model_id: str, context_limit: int,
                 *, rate_limited: bool = False) -> None:
        self.model_id = model_id
        self.context_limit = context_limit
        self.rate_limited = rate_limited
        self.calls: list[dict[str, Any]] = []

    def complete(self, text: str, input_tokens: int) -> dict[str, Any]:
        self.calls.append({"text": text, "input_tokens": input_tokens})
        if self.rate_limited:
            raise RateLimited(self.model_id)
        return {"model_id": self.model_id, "finish_status": "completed",
                "output": f"fixture-answer:{self.model_id}"}


def _encodable(value: str) -> bool:
    try:
        value.encode("utf-8")
    except (UnicodeEncodeError, ValueError):
        return False
    return True


def _valid_model_id(value: Any) -> bool:
    return (
        type(value) is str
        and 0 < len(value) <= _MAX_MODEL_ID
        and value == value.strip()
        and _encodable(value)
        and _MODEL_ID_RE.match(value) is not None
        and _SECRET_RE.search(value) is None
    )


def _valid_text(value: Any, limit: int) -> bool:
    if type(value) is not str or not value or len(value) > limit:
        return False
    if not value.strip() or not _encodable(value):
        return False
    if not any(c.isalnum() for c in value):
        return False
    for char in value:
        if char in "\n\r\t":
            continue
        if unicodedata.category(char) in ("Cc", "Cf", "Cs"):
            return False
    return True


def _valid_tokens(value: Any) -> bool:
    return type(value) is int and 0 < value <= _MAX_TOKENS


def _failure(status: str, input_tokens: Any, provider_calls: dict,
             attempted: list, reason: str) -> dict[str, Any]:
    return {"status": status, "model_id": None,
            "input_count": input_tokens if _valid_tokens(input_tokens)
            else None,
            "finish_status": None, "truncated": False,
            "attempted": attempted, "reason": reason,
            "provider_calls": provider_calls}


def _snapshot_provider(provider: Any) -> dict[str, Any] | None:
    """Validate and snapshot one provider without invoking its code."""
    if not isinstance(provider, FakeProvider):
        return None
    try:
        state = object.__getattribute__(provider, "__dict__")
    except Exception:
        return None
    if type(state) is not dict:
        return None
    model_id = state.get("model_id")
    context_limit = state.get("context_limit")
    rate_limited = state.get("rate_limited")
    calls = state.get("calls")
    if not _valid_model_id(model_id):
        return None
    if type(context_limit) is not int \
            or not 0 < context_limit <= _MAX_TOKENS:
        return None
    if type(rate_limited) is not bool:
        return None
    if type(calls) is not list:
        return None
    try:
        initial_calls = len(calls)
    except Exception:
        return None
    return {"provider": provider, "model_id": model_id,
            "context_limit": context_limit,
            "initial_calls": initial_calls, "attempts": 0}


def _materialise(providers: Any) -> list[dict[str, Any]] | None:
    if providers is None or isinstance(
            providers, (str, bytes, bytearray, dict, set, frozenset)):
        return None
    try:
        iterator = iter(providers)
    except Exception:
        return None
    snapshots: list[dict[str, Any]] = []
    try:
        for provider in iterator:
            if len(snapshots) >= _MAX_PROVIDERS:
                return None
            snapshot = _snapshot_provider(provider)
            if snapshot is None:
                return None
            snapshots.append(snapshot)
    except Exception:
        return None
    return snapshots


def _provider_calls(snapshots: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for snapshot in snapshots:
        model_id = snapshot["model_id"]
        counts[model_id] = counts.get(model_id, 0) \
            + snapshot["initial_calls"] + snapshot["attempts"]
    return counts


def _valid_receipt(result: Any, model_id: str) -> bool:
    if type(result) is not dict:
        return False
    if set(result.keys()) != {"model_id", "finish_status", "output"}:
        return False
    if type(result["model_id"]) is not str \
            or result["model_id"] != model_id:
        return False
    if result["finish_status"] != "completed":
        return False
    output = result["output"]
    return _valid_text(output, _MAX_OUTPUT) \
        and _SECRET_RE.search(output) is None


def route_long_request(
    text: Any,
    *,
    input_tokens: Any,
    providers: Any,
) -> dict[str, Any]:
    """Route one measured request to the first eligible provider."""
    started = time.perf_counter()
    if not _valid_text(text, _MAX_TEXT) or not _valid_tokens(input_tokens):
        return _failure("invalid_request", input_tokens, {}, [],
                        "invalid_request")
    snapshots = _materialise(providers)
    if snapshots is None:
        return _failure("invalid_request", input_tokens, {}, [],
                        "invalid_providers")
    eligible = [s for s in snapshots
                if s["context_limit"] >= input_tokens]
    if not eligible:
        return _failure("missing_fallback", input_tokens,
                        _provider_calls(snapshots), [],
                        "no_eligible_provider")
    attempted: list[str] = []
    saw_provider_error = False
    for snapshot in eligible:
        model_id = snapshot["model_id"]
        attempted.append(model_id)
        snapshot["attempts"] += 1
        try:
            complete = object.__getattribute__(
                snapshot["provider"], "complete")
            if not callable(complete):
                raise TypeError("provider complete is not callable")
            result = complete(text, input_tokens)
        except RateLimited:
            continue
        except Exception:
            saw_provider_error = True
            continue
        if not _valid_receipt(result, model_id):
            saw_provider_error = True
            continue
        return {"status": "completed",
                "model_id": model_id,
                "input_count": input_tokens,
                "finish_status": "completed",
                "output": result["output"],
                "truncated": False,
                "attempted": attempted,
                "provider_calls": _provider_calls(snapshots),
                "duration_ms": round(
                    (time.perf_counter() - started) * 1000, 3)}
    if saw_provider_error:
        return _failure("provider_error", input_tokens,
                        _provider_calls(snapshots), attempted,
                        "all_eligible_providers_failed")
    return _failure("missing_fallback", input_tokens,
                    _provider_calls(snapshots), attempted,
                    "all_eligible_rate_limited")
