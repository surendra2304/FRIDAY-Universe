"""Event-loop responsiveness independent of process health (UTP-182).

Gap this closes: process-alive was read as loop-healthy, with no
observed responsiveness samples.

Here status separates process_alive, loop responsiveness (windowed
sample count, last/max/p95 vs threshold, staleness) and dependency
state. Stale or no samples never read as healthy responsiveness.

Fixes for PR #4809 verdict 6507087178 (Muse 002 replacement):
- Statistics cover only the recent window (age <= stale_after_s);
  retention is capped, so old bad samples cannot degrade status
  forever and memory cannot grow without bound.
- Future samples are ignored in status; they cannot poison a fresh
  valid sample.
- dependency_state is validated against an allowed set; anything
  else (non-text, blank, padded, surrogate, hostile subclass) reads
  as "unknown" and is never echoed.
- Duplicate timestamps: last_ms is the latest recorded sample at
  the newest timestamp.
- Threshold/lag/staleness/timestamps are bounded exact numbers
  (int/float/Decimal/Fraction); hostile subclasses are refused
  without invoking caller code.
"""

from __future__ import annotations

import math
from collections import deque
from decimal import Decimal
from fractions import Fraction

MAX_SAMPLES = 1000
MAX_THRESHOLD_MS = 3_600_000  # one hour
MAX_LAG_MS = 3_600_000
MAX_STALE_AFTER_S = 86_400  # one day
MAX_TIMESTAMP_S = 10**12
ALLOWED_DEPENDENCY_STATES = frozenset({"ok", "down", "degraded", "unknown"})


def _number(value):
    """Return value as int/float if it is a bounded exact number.

    Exact-type check only: bool and hostile int/float/str subclasses
    are refused without invoking any caller code. Decimal/Fraction
    are accepted when finite and convertible without overflow.
    Returns None for anything invalid.
    """
    kind = type(value)
    if kind is int:
        return value if abs(value) <= MAX_TIMESTAMP_S else None
    if kind is float:
        return value if math.isfinite(value) else None
    if kind is Decimal:
        if not value.is_finite():
            return None
        try:
            converted = float(value)
        except (OverflowError, ValueError):
            return None
        return converted if math.isfinite(converted) else None
    if kind is Fraction:
        try:
            converted = float(value)
        except (OverflowError, ValueError):
            return None
        return converted if math.isfinite(converted) else None
    return None


def _bounded(value, *, minimum, maximum, exclusive_minimum=False):
    number = _number(value)
    if number is None:
        return None
    if exclusive_minimum:
        if not minimum < number <= maximum:
            return None
    elif not minimum <= number <= maximum:
        return None
    return number


def _p95(values):
    ordered = sorted(values)
    index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return ordered[index]


def _dependency_state(value) -> str:
    if type(value) is str and value in ALLOWED_DEPENDENCY_STATES:
        return value
    return "unknown"


class LoopResponsiveness:
    def __init__(self, *, threshold_ms: float, stale_after_s: float):
        self.threshold_ms = _bounded(
            threshold_ms, minimum=0, maximum=MAX_THRESHOLD_MS,
            exclusive_minimum=True)
        self.stale_after_s = _bounded(
            stale_after_s, minimum=0, maximum=MAX_STALE_AFTER_S,
            exclusive_minimum=True)
        # (sequence, at_s, lag_ms); deque cap bounds retention.
        self._samples = deque(maxlen=MAX_SAMPLES)
        self._sequence = 0

    def record(self, *, at_s: float, lag_ms: float):
        at = _bounded(at_s, minimum=-MAX_TIMESTAMP_S,
                      maximum=MAX_TIMESTAMP_S)
        lag = _bounded(lag_ms, minimum=0, maximum=MAX_LAG_MS)
        if at is None or lag is None:
            return False
        self._sequence += 1
        self._samples.append((self._sequence, at, lag))
        return True

    def status(self, *, now_s: float, process_alive: bool,
               dependency_state: str) -> dict:
        now = _bounded(now_s, minimum=-MAX_TIMESTAMP_S,
                       maximum=MAX_TIMESTAMP_S)
        dependency = _dependency_state(dependency_state)
        config_valid = (self.threshold_ms is not None
                        and self.stale_after_s is not None)
        if now is None or not config_valid:
            # No trustworthy window; report no statistics rather
            # than all-history numbers.
            return {
                "process_alive": process_alive is True,
                "responsiveness": "unknown_invalid",
                "sample_count": 0,
                "last_ms": None,
                "max_ms": None,
                "p95_ms": None,
                "threshold_ms": self.threshold_ms,
                "stale": True,
                "dependency_state": dependency,
            }
        # Past samples only: future samples never poison status.
        past = [sample for sample in self._samples if sample[1] <= now]
        window = [sample for sample in past
                  if now - sample[1] <= self.stale_after_s]
        lags = [sample[2] for sample in window]
        if window:
            # Newest timestamp; latest recorded wins ties.
            last = max(window, key=lambda sample: (sample[1], sample[0]))
            last_ms = last[2]
            stale = False
        else:
            last_ms = None
            stale = True
        if not past:
            responsiveness = "unknown_no_samples"
        elif not window:
            responsiveness = "unknown_stale"
        elif _p95(lags) > self.threshold_ms:
            responsiveness = "degraded"
        else:
            responsiveness = "healthy"
        return {
            "process_alive": process_alive is True,
            "responsiveness": responsiveness,
            "sample_count": len(window),
            "last_ms": last_ms,
            "max_ms": max(lags) if lags else None,
            "p95_ms": _p95(lags) if lags else None,
            "threshold_ms": self.threshold_ms,
            "stale": stale,
            "dependency_state": dependency,
        }
