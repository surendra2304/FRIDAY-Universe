"""UTP-171: separate available/exhausted/unhealthy simulated pools.

Local simulated outcomes only, fixture IDs/labels only — no live
provider, credential, socket or token. Healthy, exhausted and
temporarily unavailable are separate states; one pool recovering or
being reset never changes another; routing sends zero calls to an
unavailable pool. Failure is never counted healthy.
"""

from __future__ import annotations

from typing import Any, Iterable


class SimulatedProviderPools:
    def __init__(self, pool_ids: Iterable[str], *,
                 recovery_seconds: float = 60.0) -> None:
        self._states = {pool_id.strip(): "healthy" for pool_id in pool_ids if isinstance(pool_id,str) and pool_id.strip()} if not isinstance(pool_ids,(str,bytes)) else {}
        self._recover_at: dict[str, float] = {}
        self._recovery_seconds = recovery_seconds
        self.calls: dict[str, int] = {pool_id: 0 for pool_id in self._states}

    def signal(self, pool_id: str, outcome: str, *, now: float) -> None:
        if pool_id not in self._states:
            raise KeyError(pool_id)
        if outcome == "success":
            self._states[pool_id] = "healthy"
            self._recover_at.pop(pool_id, None)
        elif outcome == "hard_exhaustion":
            self._states[pool_id] = "exhausted"
            self._recover_at.pop(pool_id, None)
        elif outcome == "transient_failure":
            self._states[pool_id] = "temporarily_unavailable"
            self._recover_at[pool_id] = now + self._recovery_seconds
        else:
            raise ValueError(outcome)

    def _refresh(self, now: float) -> None:
        for pool_id, recover_at in list(self._recover_at.items()):
            if now >= recover_at and self._states[pool_id] == "temporarily_unavailable":
                self._states[pool_id] = "healthy"
                del self._recover_at[pool_id]

    def reset(self, pool_id: str) -> None:
        if pool_id not in self._states:
            raise KeyError(pool_id)
        self._states[pool_id] = "healthy"
        self._recover_at.pop(pool_id, None)

    def route(self, *, now: float) -> str | None:
        self._refresh(now)
        for pool_id in sorted(self._states):
            if self._states[pool_id] == "healthy":
                self.calls[pool_id] += 1
                return pool_id
        return None

    def summary(self, *, now: float) -> dict[str, Any]:
        self._refresh(now)
        grouped: dict[str, list[str]] = {
            "healthy": [], "exhausted": [], "temporarily_unavailable": []}
        for pool_id in sorted(self._states):
            grouped[self._states[pool_id]].append(pool_id)
        return {"pools": grouped, "calls": dict(self.calls)}
