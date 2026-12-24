"""UTP-215: responding endpoint is not proof of intended worker.

Reachability is reported separate from explicit worker ID, revision
and observed-at time. Only a fresh matching worker earns intended
readiness; substitute, wrong-revision and stale responders do not.
Unknown resource state stays unknown. Failures carry a typed reason
only, never raw internal exception text. Local fixture only.
"""

from __future__ import annotations

import math
from typing import Any


def assess(*, intended_worker: str, intended_revision: str,
           response: dict[str, Any] | None, now: float,
           max_age_seconds: float = 60.0) -> dict[str, Any]:
    if response is None:
        return {"reachable": False, "intended_ready": False,
                "worker_id": None, "revision": None, "observed_at": None,
                "resource_state": "unknown", "reason": "unreachable"}
    reachable = bool(response.get("http_ok"))
    worker = response.get("worker_id")
    revision = response.get("revision")
    observed_at = response.get("observed_at")
    numeric = (isinstance(observed_at, (int, float))
               and not isinstance(observed_at, bool)
               and math.isfinite(float(observed_at))
               and isinstance(now, (int, float))
               and not isinstance(now, bool) and math.isfinite(float(now)))
    fresh = numeric and 0 <= now - observed_at <= max_age_seconds
    if not reachable:
        reason = "unreachable"
    elif worker != intended_worker:
        reason = "substitute_worker"
    elif revision != intended_revision:
        reason = "wrong_revision"
    elif not numeric:
        reason = "invalid_observation"
    elif observed_at > now:
        reason = "future_observation"
    elif not fresh:
        reason = "stale_observation"
    else:
        reason = "fresh_matching_worker"
    return {"reachable": reachable,
            "intended_ready": reason == "fresh_matching_worker",
            "worker_id": worker, "revision": revision,
            "observed_at": observed_at,
            "resource_state": response.get("resource_state", "unknown"),
            "reason": reason}
