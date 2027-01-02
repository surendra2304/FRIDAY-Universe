"""Unhealthy clock data vs idle loop (UTP-201).

Gap this closes: first/invalid clock samples read as zero lag, and
invalid inputs replaced a valid stall reading.

Here first and invalid-only status are unknown (never zero), valid
stall stays visible through invalid inputs, output is strict JSON,
recovered timestamps are accepted, liveness stays independent.
"""

from __future__ import annotations

import json
import math


def _valid(value) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value)) and value >= 0
    except OverflowError:
        return False


class ClockHealth:
    def __init__(self, *, stall_threshold_ms: float):
        if not _valid(stall_threshold_ms):
            raise ValueError("stall_threshold_ms must be finite")
        self.stall_threshold_ms = float(stall_threshold_ms)
        self._last_valid_ms = None
        self._invalid_count = 0

    def record(self, lag_ms) -> dict:
        if _valid(lag_ms):
            self._last_valid_ms = float(lag_ms)
        else:
            self._invalid_count += 1
        return self.status(process_alive=True)

    def status(self, *, process_alive: bool) -> dict:
        if type(process_alive) is not bool:
            raise ValueError("process_alive must be bool")
        if self._last_valid_ms is None:
            state = "unknown"
        elif self._last_valid_ms > self.stall_threshold_ms:
            state = "stalled"
        else:
            state = "idle"
        return {
            "process_alive": process_alive,
            "loop_state": state,
            "last_valid_lag_ms": self._last_valid_ms,
            "invalid_count": self._invalid_count,
            "clock_healthy": self._invalid_count == 0,
        }

    def status_json(self, *, process_alive: bool) -> str:
        return json.dumps(self.status(process_alive=process_alive),
                          allow_nan=False)
