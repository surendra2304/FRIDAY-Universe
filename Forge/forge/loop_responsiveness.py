"""Event-loop responsiveness independent of process health (UTP-182).

Gap this closes: process-alive was read as loop-healthy, with no
observed responsiveness samples.

Here status separates process_alive, loop responsiveness (sample
count, last/max/p95 vs threshold, staleness) and dependency state.
Stale or no samples never read as healthy responsiveness.
"""

from __future__ import annotations

import math


def _finite(value) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:
        return False


def _p95(values):
    ordered = sorted(values)
    index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return ordered[index]


class LoopResponsiveness:
    def __init__(self, *, threshold_ms: float, stale_after_s: float):
        self.threshold_ms = threshold_ms if _finite(threshold_ms) \
            and threshold_ms > 0 else None
        self.stale_after_s = stale_after_s if _finite(stale_after_s) \
            and stale_after_s > 0 else None
        self._samples = []  # (at_s, lag_ms)

    def record(self, *, at_s: float, lag_ms: float):
        if not _finite(at_s) or not _finite(lag_ms) or lag_ms < 0:
            return False
        self._samples.append((at_s, lag_ms))
        return True

    def status(self, *, now_s: float, process_alive: bool,
               dependency_state: str) -> dict:
        lags = [lag for _, lag in self._samples]
        last_sample = max(self._samples, key=lambda sample: sample[0]) if self._samples else None
        last_at = last_sample[0] if last_sample else None
        last_ms = last_sample[1] if last_sample else None
        if not _finite(now_s) or self.threshold_ms is None \
                or self.stale_after_s is None \
                or (last_at is not None and last_at > now_s):
            stale = True
            return {
                "process_alive": process_alive is True,
                "responsiveness": "unknown_invalid",
                "sample_count": len(lags),
                "last_ms": last_ms,
                "max_ms": max(lags) if lags else None,
                "p95_ms": _p95(lags) if lags else None,
                "threshold_ms": self.threshold_ms,
                "stale": stale,
                "dependency_state": dependency_state,
            }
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
            "process_alive": process_alive is True,
            "responsiveness": responsiveness,
            "sample_count": len(lags),
            "last_ms": last_ms,
            "max_ms": max(lags) if lags else None,
            "p95_ms": _p95(lags) if lags else None,
            "threshold_ms": self.threshold_ms,
            "stale": stale,
            "dependency_state": dependency_state,
        }
