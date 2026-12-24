"""UTP-228: typed intent outcome when the classifier passes its deadline.

Local fixture only, synthetic provider models, fixed deadlines. Each
request receives exactly one typed outcome -- completion, clarification
or timeout -- carrying the exact provider/model evidence that produced
it. A result that arrives after the deadline, or during a provider
outage, is a typed timeout: speculative intent is never promoted to a
real action and an incomplete case never dispatches. Selecting a model
is not itself a successful classification.
"""

from __future__ import annotations

import math
from typing import Any, Mapping, Optional


def classify_intent(
    *,
    request_id: str,
    provider_id: str,
    model_id: str,
    result: Optional[Mapping[str, Any]],
    elapsed_ms: float,
    deadline_ms: float,
    provider_available: bool = True,
) -> dict[str, Any]:
    """Return one typed intent outcome for a fixture request.

    ``result`` is the classifier's would-be output with ``intent`` and
    ``confidence`` and an optional ``ambiguous`` flag; it is only
    honoured when it arrives within the deadline from an available
    provider.
    """
    evidence = {
        "request_id": request_id,
        "provider_id": provider_id,
        "model_id": model_id,
        "elapsed_ms": elapsed_ms,
        "deadline_ms": deadline_ms,
    }
    if isinstance(elapsed_ms, bool) \
            or not isinstance(elapsed_ms, (int, float)) \
            or not math.isfinite(elapsed_ms) or elapsed_ms < 0 \
            or isinstance(deadline_ms, bool) \
            or not isinstance(deadline_ms, (int, float)) \
            or not math.isfinite(deadline_ms) or deadline_ms < 0:
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "invalid_timing"}
    if not provider_available:
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "provider_unavailable"}
    if elapsed_ms > deadline_ms:
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "deadline_exceeded"}
    if not result or not result.get("intent"):
        return {**evidence, "outcome": "clarification", "intent": None,
                "dispatch": False, "reason": "no_intent_classified"}
    if result.get("ambiguous"):
        return {**evidence, "outcome": "clarification",
                "intent": result["intent"], "dispatch": False,
                "reason": "ambiguous_intent"}
    return {**evidence, "outcome": "completion",
            "intent": result["intent"],
            "confidence": result.get("confidence"),
            "dispatch": True, "reason": "classified_within_deadline"}
