"""Hermetic regressions for trustworthy Forge loop-lag snapshots."""
from __future__ import annotations
import asyncio
import json
import unittest

from app.monitoring.loop_lag import LagStats, LoopLagSampler


class LagStatsFinite(unittest.TestCase):
    def test_unobserved_invalid_samples_do_not_report_healthy_zero(self):
        stats = LagStats(window=3)
        for value in (float("nan"), float("inf"), float("-inf")):
            stats.record(value)
        snapshot = stats.snapshot()
        self.assertEqual(snapshot["samples"], 0)
        self.assertIsNone(snapshot["p95_ms"])
        self.assertIsNone(snapshot["mean_ms"])
        self.assertEqual(snapshot["wedge_events"], 0)
        json.dumps(snapshot, allow_nan=False)

    def test_invalid_samples_do_not_evict_measured_latency(self):
        stats = LagStats(window=2, wedge_threshold_ms=250)
        stats.record(10)
        stats.record(400)
        stats.record(float("inf"))
        stats.record(float("nan"))
        snapshot = stats.snapshot()
        self.assertEqual(snapshot["total_samples"], 2)
        self.assertEqual(snapshot["last_ms"], 400)
        self.assertEqual(snapshot["p95_ms"], 400)
        self.assertEqual(snapshot["wedge_events"], 1)
        json.dumps(snapshot, allow_nan=False)
        stats.record(2)
        stats.record(5)
        self.assertEqual(stats.snapshot()["max_ms"], 5)


class LagSamplerLifecycle(unittest.IsolatedAsyncioTestCase):
    async def test_running_sampler_can_report_a_deterministic_stall_and_stop(self):
        gate = asyncio.Event()
        calls = 0
        class ObservedStats(LagStats):
            def record(self, lag_ms):
                super().record(lag_ms)
                gate.set()

        def clock():
            nonlocal calls
            calls += 1
            return 1.0 if calls == 1 else 1.4

        sampler = LoopLagSampler(interval_s=0, stats=ObservedStats(), clock=clock)
        self.assertIsNone(sampler.snapshot()["max_ms"])
        self.assertTrue(sampler.ensure_started())
        task = sampler._task
        self.assertTrue(sampler.ensure_started())
        self.assertIs(task, sampler._task)
        try:
            await asyncio.wait_for(gate.wait(), timeout=0.5)
            result = sampler.snapshot()
            self.assertTrue(result["sampler_running"])
            self.assertEqual(result["max_ms"], 400)
            self.assertEqual(result["wedge_events"], 1)
        finally:
            sampler.stop()
            await asyncio.gather(task, return_exceptions=True)
        self.assertFalse(sampler.snapshot()["sampler_running"])


if __name__ == "__main__":
    unittest.main()
