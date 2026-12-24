"""Event-loop responsiveness independent of process health (UTP-182).

Gap this closes: process-alive was read as loop-healthy, with no
observed responsiveness samples.

Here status separates process_alive, loop responsiveness (sample
count, last/max/p95 vs threshold, staleness) and dependency state.
Stale or no samples never read as healthy responsiveness.
"""

from __future__ import annotations

import math


def _p95(values):
    ordered = sorted(values)
    index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return ordered[index]


class LoopResponsiveness:
    def __init__(self, *, threshold_ms: float, stale_after_s: float):
        self.threshold_ms = threshold_ms
        self.stale_after_s = stale_after_s
        self._samples = []  # (at_s, lag_ms)

    def record(self, *, at_s: float, lag_ms: float):
        self._samples.append((at_s, lag_ms))

    def status(self, *, now_s: float, process_alive: bool,
               dependency_state: str) -> dict:
        lags = [lag for _, lag in self._samples]
        last_at = self._samples[-1][0] if self._samples else None
        stale = last_at is None or (now_s - last_at) > self.stale_after_s
        if not lags:
            responsiveness = "unknown_no_samples"
        elif stale:
            responsiveness = "unknown_stale"
        elif _p95(lags) > self.threshold_ms:
            responsiveness = "degraded"
        else:
            responsiveness = "healthy"
        return {
            "process_alive": process_alive,
            "responsiveness": responsiveness,
            "sample_count": len(lags),
            "last_ms": lags[-1] if lags else None,
            "max_ms": max(lags) if lags else None,
            "p95_ms": _p95(lags) if lags else None,
            "threshold_ms": self.threshold_ms,
            "stale": stale,
            "dependency_state": dependency_state,
        }
