"""Unhealthy clock data vs idle loop (UTP-201).

Gap this closes: first/invalid clock samples read as zero lag, and
invalid inputs replaced a valid stall reading.

Semantics (fix of PR #4814 review residuals):

- First and invalid-only status are ``unknown`` (never zero lag).
- A valid stall/idle reading stays visible through later invalid
  inputs, but only while it is fresh (see staleness below).
- ``clock_healthy`` is a *current-window* state, not cumulative: it is
  True only when the most recent sample was valid and is still fresh.
  No sample yet is not healthy; an invalid sample makes it False; the
  next valid sample recovers it to True. ``invalid_count`` remains the
  cumulative historical counter and does not pin health down.
- Liveness is recorded, not assumed: ``record(..., process_alive=...)``
  stores the caller's liveness for that sample, and ``status()``
  reports the last recorded value unless explicitly overridden.
  Before any sample, liveness is unproven and reports False.
- Every sample carries a timestamp so a stale reading cannot pass as
  fresh. ``sampled_at_ms`` / ``now_ms`` are monotonic milliseconds in
  the same clock domain; both default to ``time.monotonic()``.
  ``status`` reports ``sample_age_ms`` (None before any sample) and
  ``stale`` (no sample, or the latest sample is older than
  ``max_sample_age_ms``). Once the last *valid* reading is older than
  ``max_sample_age_ms`` the loop state falls back to ``unknown``
  (``last_valid_lag_ms`` is still reported for diagnosis) and
  ``clock_healthy`` is False until a fresh valid sample arrives.
- Bounds: ``stall_threshold_ms`` and ``max_sample_age_ms`` must be
  positive and at most ``MAX_LAG_MS`` (24 h); a lag above
  ``MAX_LAG_MS`` is counted invalid, never accepted unbounded.
- Numeric types: ``int``/``float``/``Decimal``/``Fraction`` are
  accepted (bool is not a number here); anything else, non-finite
  values, and negatives are invalid samples (lag) or ``ValueError``
  (constructor / timestamp / liveness arguments).
- State is private (name-mangled, slotted): threshold, last valid
  lag, and invalid count cannot be forged from outside, and the
  status dict is freshly built on every call.
- Output is strict JSON (``allow_nan=False``).
"""

from __future__ import annotations

import json
import math
import time
from decimal import Decimal
from fractions import Fraction

MAX_LAG_MS = 86_400_000.0  # 24 hours in milliseconds
_MAX_TIMESTAMP_MS = float(2**53)
_DEFAULT_MAX_SAMPLE_AGE_MS = 30_000.0
_NUMERIC_TYPES = (int, float, Decimal, Fraction)
_UNSET = object()


def _coerce_ms(value, *, maximum: float) -> float | None:
    """Return ``value`` as a finite float in [0, maximum], else None."""
    # Exact built-in numeric types only: hostile subclasses are refused
    # without invoking their __float__ (which could raw-crash or echo
    # caller text).
    if type(value) not in _NUMERIC_TYPES:
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError, ArithmeticError):
        return None
    if not math.isfinite(number) or number < 0 or number > maximum:
        return None
    return number


def _positive_bounded(value, name: str) -> float:
    number = _coerce_ms(value, maximum=MAX_LAG_MS)
    if number is None or number == 0:
        raise ValueError(
            f"{name} must be a positive finite number <= {MAX_LAG_MS:g} ms"
        )
    return number


def _timestamp_ms(value, name: str) -> float:
    if value is None:
        return time.monotonic() * 1000.0
    number = _coerce_ms(value, maximum=_MAX_TIMESTAMP_MS)
    if number is None:
        raise ValueError(f"{name} must be finite monotonic milliseconds >= 0")
    return number


class ClockHealth:
    __slots__ = (
        "_ClockHealth__stall_threshold_ms",
        "_ClockHealth__max_sample_age_ms",
        "_ClockHealth__last_valid_ms",
        "_ClockHealth__last_valid_at_ms",
        "_ClockHealth__last_sample_at_ms",
        "_ClockHealth__last_sample_valid",
        "_ClockHealth__last_process_alive",
        "_ClockHealth__invalid_count",
    )

    def __init__(
        self,
        *,
        stall_threshold_ms: float,
        max_sample_age_ms: float = _DEFAULT_MAX_SAMPLE_AGE_MS,
    ):
        self.__stall_threshold_ms = _positive_bounded(
            stall_threshold_ms, "stall_threshold_ms"
        )
        self.__max_sample_age_ms = _positive_bounded(
            max_sample_age_ms, "max_sample_age_ms"
        )
        self.__last_valid_ms: float | None = None
        self.__last_valid_at_ms: float | None = None
        self.__last_sample_at_ms: float | None = None
        self.__last_sample_valid = False
        self.__last_process_alive = False
        self.__invalid_count = 0

    @property
    def stall_threshold_ms(self) -> float:
        return self.__stall_threshold_ms

    @property
    def max_sample_age_ms(self) -> float:
        return self.__max_sample_age_ms

    def record(
        self,
        lag_ms,
        *,
        process_alive: bool = True,
        sampled_at_ms=None,
    ) -> dict:
        """Record one lag sample and return the resulting status.

        ``process_alive`` is the caller's liveness observation for
        this sample (bool only); it is stored, never assumed True by
        ``status``. ``sampled_at_ms`` is monotonic milliseconds and
        defaults to now. Invalid lag values are counted, not raised;
        invalid ``process_alive``/``sampled_at_ms`` raise ``ValueError``
        before any state changes.
        """
        if type(process_alive) is not bool:
            raise ValueError("process_alive must be bool")
        sampled_at = _timestamp_ms(sampled_at_ms, "sampled_at_ms")
        lag = _coerce_ms(lag_ms, maximum=MAX_LAG_MS)
        if self.__last_sample_at_ms is not None \
                and sampled_at < self.__last_sample_at_ms:
            # Out-of-order older sample: counted invalid, never
            # overwrites the newer sample, its liveness, or its
            # valid reading.
            self.__invalid_count += 1
            return self.status(now_ms=self.__last_sample_at_ms)
        self.__last_sample_at_ms = sampled_at
        self.__last_process_alive = process_alive
        if lag is None:
            self.__last_sample_valid = False
            self.__invalid_count += 1
        else:
            self.__last_sample_valid = True
            self.__last_valid_ms = lag
            self.__last_valid_at_ms = sampled_at
        return self.status(now_ms=sampled_at)

    def status(self, *, process_alive=_UNSET, now_ms=None) -> dict:
        """Current status; ``now_ms`` is monotonic milliseconds.

        Omitting ``process_alive`` reports the liveness recorded with
        the latest sample (False before any sample); an explicit bool
        overrides it for this call only. Any non-bool (including
        ``None``) raises ``ValueError``.
        """
        if process_alive is _UNSET:
            alive = self.__last_process_alive
        elif type(process_alive) is bool:
            alive = process_alive
        else:
            raise ValueError("process_alive must be bool")
        now = _timestamp_ms(now_ms, "now_ms")

        if self.__last_sample_at_ms is None:
            sample_age_ms = None
            stale = True
        elif now < self.__last_sample_at_ms:
            # Future-dated sample: not fresh, not healthy.  Negative
            # age is reported as-is so the skew is visible.
            sample_age_ms = now - self.__last_sample_at_ms
            stale = True
        else:
            sample_age_ms = now - self.__last_sample_at_ms
            stale = sample_age_ms > self.__max_sample_age_ms

        if self.__last_valid_ms is None or self.__last_valid_at_ms is None:
            state = "unknown"
        elif now < self.__last_valid_at_ms \
                or now - self.__last_valid_at_ms > self.__max_sample_age_ms:
            # A stale valid reading must not pass as current idle/stall.
            state = "unknown"
        elif self.__last_valid_ms > self.__stall_threshold_ms:
            state = "stalled"
        else:
            state = "idle"

        return {
            "process_alive": alive,
            "loop_state": state,
            "last_valid_lag_ms": self.__last_valid_ms,
            "invalid_count": self.__invalid_count,
            "clock_healthy": self.__last_sample_valid and not stale,
            "sample_age_ms": sample_age_ms,
            "stale": stale,
        }

    def status_json(self, *, process_alive=_UNSET, now_ms=None) -> str:
        return json.dumps(
            self.status(process_alive=process_alive, now_ms=now_ms),
            allow_nan=False,
        )
