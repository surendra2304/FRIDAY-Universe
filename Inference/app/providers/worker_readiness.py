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
    if not isinstance(response, dict):
        return {"reachable": False, "intended_ready": False,
                "worker_id": None, "revision": None, "observed_at": None,
                "resource_state": "unknown", "reason": "unreachable"}
    reachable = response.get("http_ok") is True
    worker = response.get("worker_id")
    revision = response.get("revision")
    observed_at = response.get("observed_at")
    def _finite(v):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return False
        try:
            return math.isfinite(float(v))
        except OverflowError:
            return False
    numeric = _finite(observed_at) and _finite(now) and _finite(max_age_seconds) and max_age_seconds >= 0
    fresh = numeric and 0 <= now - observed_at <= max_age_seconds
    if not reachable:
        reason = "unreachable"
    elif not (isinstance(intended_worker, str) and intended_worker.strip() and isinstance(worker, str) and worker.strip() and worker == intended_worker):
        reason = "substitute_worker"
    elif not (isinstance(intended_revision, str) and intended_revision.strip() and isinstance(revision, str) and revision.strip() and revision == intended_revision):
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
