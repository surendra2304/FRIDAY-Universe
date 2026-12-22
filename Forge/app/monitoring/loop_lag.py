"""TASK-P22-562: Forge event-loop lag sampler (self-upgrade slice 1).

Forge's known failure mode is event-loop wedging: FRG-039 Leg B recorded
the HTTP layer wedged (/health 000, stop-timeout SIGKILL) while a test
battery blocked the loop, and live /health latency spikes (8 s timeout
followed by a healthy reply, 2026-12-04 S1 recon) show the same class.
Until now Forge could report process liveness but not loop health: a
wedged loop and a healthy loop look identical from /health until the
wedge wins.

This sampler measures loop lag directly: a background task sleeps for a
fixed interval and records the drift between the scheduled wake time and
the actual wake time. Drift is time the loop spent unable to run ready
callbacks — the wedge signal. Rolling statistics (last/mean/p95/max and
wedge-event counts over a threshold) ride out on /status so operators
and the forge_selfcheck CLI can budget loop health instead of guessing.

Stdlib only. The statistics core is clock-injectable for hermetic tests;
the asyncio driver is a thin loop around it.
"""
from __future__ import annotations

import asyncio
import math
import time
from collections import deque
from typing import Callable

DEFAULT_INTERVAL_S = 0.25
DEFAULT_WINDOW = 240  # 60 s of samples at the default interval
WEDGE_THRESHOLD_MS = 250.0


class LagStats:
    """Rolling loop-lag statistics over a bounded sample window."""

    def __init__(self, window: int = DEFAULT_WINDOW,
                 wedge_threshold_ms: float = WEDGE_THRESHOLD_MS):
        self._samples: deque[float] = deque(maxlen=window)
        self.wedge_threshold_ms = wedge_threshold_ms
        self.wedge_events = 0
        self.total_samples = 0
        self.invalid_samples = 0

    def record(self, lag_ms: float) -> None:
        lag = float(lag_ms)
        if not math.isfinite(lag):
            self.invalid_samples += 1
            return
        lag = max(0.0, lag)
        self._samples.append(lag)
        self.total_samples += 1
        if lag > self.wedge_threshold_ms:
            self.wedge_events += 1

    def snapshot(self) -> dict:
        samples = sorted(self._samples)
        if not samples:
            return {
                "samples": 0,
                "total_samples": self.total_samples,
                "invalid_samples": self.invalid_samples,
                "measurement_status": "unknown",
                "last_ms": None,
                "mean_ms": None,
                "p95_ms": None,
                "max_ms": None,
                "wedge_events": self.wedge_events,
                "wedge_threshold_ms": self.wedge_threshold_ms,
            }
        p95_index = min(len(samples) - 1, int(0.95 * len(samples)))
        return {
            "samples": len(samples),
            "total_samples": self.total_samples,
            "invalid_samples": self.invalid_samples,
            "measurement_status": "observed",
            "last_ms": round(self._samples[-1], 3),
            "mean_ms": round(math.fsum(sample / len(samples) for sample in samples), 3),
            "p95_ms": round(samples[p95_index], 3),
            "max_ms": round(samples[-1], 3),
            "wedge_events": self.wedge_events,
            "wedge_threshold_ms": self.wedge_threshold_ms,
        }


class LoopLagSampler:
    """Asyncio driver: measures sleep drift as loop lag."""

    def __init__(self, interval_s: float = DEFAULT_INTERVAL_S,
                 stats: LagStats | None = None,
                 clock: Callable[[], float] = time.monotonic):
        self.interval_s = interval_s
        self.stats = stats or LagStats()
        self._clock = clock
        self._task: asyncio.Task | None = None

    async def _run(self) -> None:
        while True:
            start = self._clock()
            await asyncio.sleep(self.interval_s)
            elapsed = self._clock() - start
            if not math.isfinite(elapsed) or elapsed < 0.0:
                self.stats.invalid_samples += 1
                continue
            self.stats.record((elapsed - self.interval_s) * 1000.0)

    def ensure_started(self) -> bool:
        """Start the sampler on the running loop (idempotent).

        Returns True when a sampler task is running after the call.
        Safe to call from request handlers: the first /status read
        starts sampling; later reads reuse the task.
        """
        if self._task is not None and not self._task.done():
            return True
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            return False
        self._task = loop.create_task(self._run())
        return True

    def stop(self) -> None:
        if self._task is not None and not self._task.done():
            self._task.cancel()
        self._task = None

    def snapshot(self) -> dict:
        snap = self.stats.snapshot()
        snap["sampler_running"] = self._task is not None and not self._task.done()
        snap["interval_s"] = self.interval_s
        return snap


loop_lag_sampler = LoopLagSampler()
