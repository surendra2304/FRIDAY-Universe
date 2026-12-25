"""UTP-268: context fit checked before choosing between eligible models.

Fake catalog fixture only; no production credentials or models.
Selection order is fit first, then health: a healthy but undersized
model never receives the request and nothing is silently truncated.
When a fitting model exists but is unhealthy the outcome is typed
``capacity_unavailable``; when no catalog model can fit at all it is
typed ``no_fit`` -- the two stay distinct until a suitable healthy
model returns, at which point selection succeeds again.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence


def select_model(
    catalog: Sequence[Mapping[str, Any]],
    *,
    request_tokens: int,
) -> dict[str, Any]:
    fitting = [m for m in catalog
               if int(m.get("context_limit") or 0) >= request_tokens]
    if not fitting:
        return {"status": "no_fit", "model_id": None,
                "request_tokens": request_tokens, "truncated": False}
    healthy = [m for m in fitting if m.get("healthy")]
    if not healthy:
        return {"status": "capacity_unavailable", "model_id": None,
                "request_tokens": request_tokens, "truncated": False,
                "fitting_unhealthy": [m.get("model_id") for m in fitting]}
    chosen = min(healthy, key=lambda m: int(m["context_limit"]))
    return {"status": "selected", "model_id": chosen.get("model_id"),
            "context_limit": int(chosen["context_limit"]),
            "request_tokens": request_tokens, "truncated": False}
