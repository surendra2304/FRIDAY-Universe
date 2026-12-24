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
"""

from __future__ import annotations

import time
from typing import Any, Callable, Mapping, Optional, Sequence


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


def _valid_tokens(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) \
        and value > 0


def route_long_request(
    text: Any,
    *,
    input_tokens: Any,
    providers: Sequence[FakeProvider],
) -> dict[str, Any]:
    """Route one measured request to the first eligible provider."""
    started = time.perf_counter()
    if not isinstance(text, str) or not text.strip() \
            or not _valid_tokens(input_tokens):
        return {"status": "invalid_request", "model_id": None,
                "input_count": input_tokens if _valid_tokens(input_tokens)
                else None,
                "finish_status": None, "truncated": False,
                "provider_calls": {}}
    eligible = [p for p in providers
                if isinstance(p.context_limit, int)
                and not isinstance(p.context_limit, bool)
                and p.context_limit >= input_tokens]
    if not eligible:
        return {"status": "missing_fallback", "model_id": None,
                "input_count": input_tokens, "finish_status": None,
                "truncated": False,
                "provider_calls": {p.model_id: len(p.calls)
                                   for p in providers}}
    attempted: list[str] = []
    for provider in eligible:
        attempted.append(provider.model_id)
        try:
            result = provider.complete(text, input_tokens)
        except RateLimited:
            continue
        return {"status": "completed",
                "model_id": result["model_id"],
                "input_count": input_tokens,
                "finish_status": result["finish_status"],
                "output": result["output"],
                "truncated": False,
                "attempted": attempted,
                "provider_calls": {p.model_id: len(p.calls)
                                   for p in providers},
                "duration_ms": round(
                    (time.perf_counter() - started) * 1000, 3)}
    return {"status": "missing_fallback", "model_id": None,
            "input_count": input_tokens, "finish_status": None,
            "truncated": False, "attempted": attempted,
            "reason": "all_eligible_rate_limited",
            "provider_calls": {p.model_id: len(p.calls)
                               for p in providers}}
