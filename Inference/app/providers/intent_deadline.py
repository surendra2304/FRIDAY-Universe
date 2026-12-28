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
    def _clean(v):
        if not isinstance(v, str) or not v.strip():
            return None
        try:
            v.encode("utf-8")
        except UnicodeEncodeError:
            return None
        return v.strip()
    evidence = {
        "request_id": _clean(request_id),
        "provider_id": _clean(provider_id),
        "model_id": _clean(model_id),
        "elapsed_ms": elapsed_ms,
        "deadline_ms": deadline_ms,
    }
    def _valid(v):
        if isinstance(v,bool) or not isinstance(v,(int,float)): return False
        try: return math.isfinite(float(v)) and v>=0
        except OverflowError: return False
    if not _valid(elapsed_ms) or not _valid(deadline_ms):
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "invalid_timing"}
    if type(provider_available) is not bool:
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "invalid_provider_available"}
    if not all(_clean(v) for v in (request_id, provider_id, model_id)):
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "invalid_identity"}
    if not provider_available:
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "provider_unavailable"}
    if elapsed_ms > deadline_ms:
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "deadline_exceeded"}
    try:
        intent = result.get("intent") if isinstance(result, Mapping) else None
        confidence = result.get("confidence") if isinstance(result, Mapping) else None
        ambiguous = result.get("ambiguous", False) if isinstance(result, Mapping) else False
        out_of_scope = result.get("out_of_scope", False) if isinstance(result, Mapping) else False
    except Exception:
        return {**evidence, "outcome": "clarification", "intent": None,
                "dispatch": False, "reason": "invalid_result"}
    intent = _clean(intent)
    if intent is None:
        return {**evidence, "outcome": "clarification", "intent": None,
                "dispatch": False, "reason": "no_intent_classified"}
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        return {**evidence, "outcome": "clarification", "intent": None,
                "dispatch": False, "reason": "invalid_confidence"}
    try:
        if not math.isfinite(float(confidence)) or not 0 <= confidence <= 1:
            return {**evidence, "outcome": "clarification", "intent": None,
                    "dispatch": False, "reason": "invalid_confidence"}
    except OverflowError:
        return {**evidence, "outcome": "clarification", "intent": None,
                "dispatch": False, "reason": "invalid_confidence"}
    if type(ambiguous) is not bool or type(out_of_scope) is not bool:
        return {**evidence, "outcome": "clarification", "intent": intent,
                "dispatch": False, "reason": "invalid_flags"}
    if out_of_scope:
        return {**evidence, "outcome": "clarification", "intent": intent,
                "dispatch": False, "reason": "out_of_scope"}
    if ambiguous:
        return {**evidence, "outcome": "clarification",
                "intent": intent, "dispatch": False,
                "reason": "ambiguous_intent"}
    if confidence < 0.5:
        return {**evidence, "outcome": "clarification", "intent": intent,
                "dispatch": False, "reason": "low_confidence"}
    if intent not in {"check_status"}:
        return {**evidence, "outcome": "clarification", "intent": intent,
                "dispatch": False, "reason": "unknown_intent"}
    if deadline_ms == 0:
        return {**evidence, "outcome": "timeout", "intent": None,
                "dispatch": False, "reason": "deadline_exceeded"}
    return {**evidence, "outcome": "completion",
            "intent": intent,
            "confidence": confidence,
            "dispatch": True, "reason": "classified_within_deadline"}
