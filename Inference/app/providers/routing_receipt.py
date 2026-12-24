"""UTP-003: report actual model routing and bounded failure.

Offline fixture only; no production providers or credentials. Every
receipt names the provider and model that actually served (or the
typed failure), a delayed primary never overwrites a successful
fallback, total routing stays within the configured deadline, and a
primary error never leaks its raw details to the caller: only a
stable error code crosses the boundary.
"""

from __future__ import annotations

import math
from typing import Any, Optional, Sequence


class ProviderError(Exception):
    """Raw provider failure; its text must never reach the caller."""


class FakeProvider:
    """Deterministic provider double with a simulated latency."""

    def __init__(self, provider: str, model: str,
                 answer: Optional[str] = None, *, latency: float = 0.0,
                 error: Optional[str] = None) -> None:
        self.provider = _clean_id(provider) if isinstance(provider, str) else provider
        self.model = _clean_id(model) if isinstance(model, str) else model
        self.answer = answer
        self.latency = latency
        self.error = error
        self.calls: list[str] = []

    def complete(self, prompt: str) -> str:
        self.calls.append(prompt)
        if self.error is not None:
            raise ProviderError(self.error)
        return self.answer or ""


def _valid_deadline(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value)) and value > 0
    except OverflowError:
        return False


def _clean_id(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def route(prompt: Any, *, providers: Sequence[FakeProvider],
          deadline_seconds: Any, attempt_deadline_seconds: Any = None) -> dict:
    """Route in preference order within one total deadline.

    Simulated elapsed time advances by each attempted provider's
    latency (capped at the deadline for a timed-out attempt). A
    provider whose latency would exceed the remaining budget is a
    typed timeout attempt, never a late success, and routing moves
    to the fallback with whatever budget remains.
    """
    if attempt_deadline_seconds is None:
        attempt_deadline_seconds = deadline_seconds
    if not isinstance(prompt, str) or not prompt.strip() \
            or not _valid_deadline(deadline_seconds) \
            or not _valid_deadline(attempt_deadline_seconds) \
            or attempt_deadline_seconds > deadline_seconds \
            or not isinstance(providers, (list, tuple)) or not providers \
            or not all(isinstance(pr, FakeProvider) for pr in providers):
        return {"status": "invalid_request", "complete": False,
                "provider": None, "model": None, "attempted": [],
                "error_code": "invalid_request", "elapsed": 0.0}
    attempted: list[dict] = []
    elapsed = 0.0
    for provider in providers:
        remaining = float(deadline_seconds) - elapsed
        if remaining <= 0:
            break
        if not _clean_id(provider.provider) or not _clean_id(provider.model):
            attempted.append({"provider": _clean_id(provider.provider) or None,
                              "model": _clean_id(provider.model) or None,
                              "outcome": "provider_error"})
            continue
        latency = provider.latency
        if not _valid_deadline(latency) and latency != 0:
            attempted.append({"provider": provider.provider,
                              "model": provider.model,
                              "outcome": "provider_error"})
            continue
        if latency > min(remaining, float(attempt_deadline_seconds)):
            # Delayed past its attempt budget: typed timeout, result
            # discarded even if it would eventually have succeeded;
            # fallback keeps the remaining total budget.
            attempted.append({"provider": provider.provider,
                              "model": provider.model,
                              "outcome": "timeout"})
            elapsed += min(remaining, float(attempt_deadline_seconds))
            continue
        elapsed += latency
        try:
            answer = provider.complete(prompt)
        except ProviderError:
            attempted.append({"provider": provider.provider,
                              "model": provider.model,
                              "outcome": "provider_error"})
            continue
        attempted.append({"provider": provider.provider,
                          "model": provider.model,
                          "outcome": "served"})
        return {"status": "completed", "complete": True,
                "provider": provider.provider, "model": provider.model,
                "answer": answer, "attempted": attempted,
                "error_code": None, "elapsed": elapsed}
    timed_out = any(a["outcome"] == "timeout" for a in attempted)
    return {"status": "timeout" if timed_out else "provider_unavailable",
            "complete": False, "provider": None, "model": None,
            "attempted": attempted,
            "error_code": "routing_timeout" if timed_out
            else "provider_unavailable",
            "elapsed": elapsed}
