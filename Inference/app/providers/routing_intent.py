"""UTP-186: routing score separate from intent completion.

The selected route stays observable whether the provider is fast or
times out. Only a valid completed intent counts as success; a
routing-only pass never does. Timeout and fallback have separate
typed receipts, the fallback names the actual model, a timeout
carries no false latency figure, and a missed deadline is never
turned into a success.
"""

from __future__ import annotations

from typing import Any


def run_request(*, request_class: str, selected_route: str,
                selected_model: str, outcome: str,
                fallback_model: str | None = None,
                latency_ms: float | None = None,
                intent_valid: bool = False) -> dict[str, Any]:
    route_receipt = {"type": "route_selection",
                     "request_class": request_class,
                     "selected_route": selected_route,
                     "selected_model": selected_model}
    if outcome == "completed":
        success = bool(intent_valid)
        completion = {"type": "intent_completion", "success": success,
                      "actual_model": selected_model,
                      "latency_ms": latency_ms if success else None}
    elif outcome == "timeout_fallback":
        if not fallback_model:
            raise ValueError("fallback_model required")
        success = bool(intent_valid)
        completion = {"type": "timeout_then_fallback", "success": success,
                      "actual_model": fallback_model,
                      "timeout_latency_ms": None,
                      "latency_ms": latency_ms if success else None}
    elif outcome == "timeout":
        success = False
        completion = {"type": "timeout", "success": False,
                      "actual_model": None, "latency_ms": None}
    else:
        raise ValueError(outcome)
    return {"route_receipt": route_receipt,
            "completion_receipt": completion,
            "intent_success": success}
