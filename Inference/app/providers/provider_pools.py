"""UTP-171: separate available/exhausted/unhealthy simulated pools.

Local simulated outcomes only, fixture IDs/labels only — no live
provider, credential, socket or token. Healthy, exhausted and
temporarily unavailable are separate states; one pool recovering or
being reset never changes another; routing sends zero calls to an
unavailable pool. Failure is never counted healthy.
"""

from __future__ import annotations

from typing import Any, Iterable
import math


class SimulatedProviderPools:
    def __init__(self, pool_ids: Iterable[str], *,
                 recovery_seconds: float = 60.0) -> None:
        self._states = {pool_id.strip(): "healthy" for pool_id in pool_ids if isinstance(pool_id,str) and pool_id.strip()} if not isinstance(pool_ids,(str,bytes)) else {}
        self._recover_at: dict[str, float] = {}
        if isinstance(recovery_seconds, bool) or not isinstance(recovery_seconds, (int, float)):
            raise ValueError("recovery_seconds must be finite and non-negative")
        try:
            valid_recovery = math.isfinite(float(recovery_seconds)) and recovery_seconds >= 0
        except OverflowError:
            valid_recovery = False
        if not valid_recovery:
            raise ValueError("recovery_seconds must be finite and non-negative")
        self._recovery_seconds = float(recovery_seconds)
        self.calls: dict[str, int] = {pool_id: 0 for pool_id in self._states}

    def _pool(self, pool_id) -> str:
        if not isinstance(pool_id, str) or not pool_id.strip():
            raise KeyError(pool_id)
        cleaned = pool_id.strip()
        if cleaned not in self._states:
            raise KeyError(pool_id)
        return cleaned

    @staticmethod
    def _now(now) -> float:
        if isinstance(now, bool) or not isinstance(now, (int, float)):
            raise ValueError("now must be finite")
        try:
            if not math.isfinite(float(now)):
                raise ValueError("now must be finite")
        except OverflowError:
            raise ValueError("now must be finite")
        return float(now)

    def signal(self, pool_id: str, outcome: str, *, now: float) -> None:
        pool_id = self._pool(pool_id)
        now = self._now(now)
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
        pool_id = self._pool(pool_id)
        self._states[pool_id] = "healthy"
        self._recover_at.pop(pool_id, None)

    def route(self, *, now: float) -> str | None:
        self._refresh(self._now(now))
        for pool_id in sorted(self._states):
            if self._states[pool_id] == "healthy":
                self.calls[pool_id] += 1
                return pool_id
        return None

    def summary(self, *, now: float) -> dict[str, Any]:
        self._refresh(self._now(now))
        grouped: dict[str, list[str]] = {
            "healthy": [], "exhausted": [], "temporarily_unavailable": []}
        for pool_id in sorted(self._states):
            grouped[self._states[pool_id]].append(pool_id)
        return {"pools": grouped, "calls": dict(self.calls)}
