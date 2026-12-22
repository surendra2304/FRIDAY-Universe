"""TASK-P22-562: Forge event-loop lag sampler + deep self-check tests.

Hermetic: statistics math and verdict logic only — no server, no network.
The live proof (S1 Forge /status loop-lag fields + selfcheck budgets)
rides the TASK-P22-562 evidence doc.
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.monitoring.loop_lag import LagStats, LoopLagSampler

import forge_selfcheck

pytestmark = [pytest.mark.unit]


# ---------------------------------------------------------------------------
# LagStats
# ---------------------------------------------------------------------------

def test_empty_snapshot_is_honest():
    snap = LagStats().snapshot()
    assert snap["samples"] == 0
    assert snap["p95_ms"] is None
    assert snap["wedge_events"] == 0


def test_stats_math_and_wedge_counting():
    stats = LagStats(window=10, wedge_threshold_ms=250.0)
    for value in [1.0, 2.0, 3.0, 300.0, 4.0]:
        stats.record(value)
    snap = stats.snapshot()
    assert snap["samples"] == 5
    assert snap["total_samples"] == 5
    assert snap["last_ms"] == 4.0
    assert snap["max_ms"] == 300.0
    assert snap["mean_ms"] == pytest.approx(62.0)
    assert snap["wedge_events"] == 1


def test_window_is_bounded():
    stats = LagStats(window=3)
    for value in [10.0, 20.0, 30.0, 40.0]:
        stats.record(value)
    snap = stats.snapshot()
    assert snap["samples"] == 3
    assert snap["total_samples"] == 4
    assert snap["max_ms"] == 40.0
    assert snap["last_ms"] == 40.0


def test_negative_drift_clamps_to_zero():
    stats = LagStats()
    stats.record(-5.0)
    assert stats.snapshot()["last_ms"] == 0.0


def test_sampler_records_drift_with_fake_clock():
    # Stateful fake clock: every wake reads 0.30 s after its start read,
    # so each 0.25 s sleep records exactly 50 ms of drift.
    state = {"now": 0.0, "wake": False}

    def fake_clock() -> float:
        if state["wake"]:
            state["wake"] = False
            state["now"] += 0.30
            return state["now"]
        state["wake"] = True
        return state["now"]

    async def run() -> LagStats:
        sampler = LoopLagSampler(interval_s=0.25, clock=fake_clock)
        task = asyncio.create_task(sampler._run())
        await asyncio.sleep(0.6)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        return sampler.stats

    stats = asyncio.run(run())
    snap = stats.snapshot()
    assert snap["total_samples"] >= 1
    assert snap["max_ms"] == pytest.approx(50.0)


def test_ensure_started_idempotent_and_snapshot_shape():
    async def run() -> dict:
        sampler = LoopLagSampler(interval_s=0.05)
        assert sampler.ensure_started() is True
        assert sampler.ensure_started() is True
        await asyncio.sleep(0.16)
        snap = sampler.snapshot()
        sampler.stop()
        return snap

    snap = asyncio.run(run())
    assert snap["sampler_running"] is True
    assert snap["samples"] >= 1
    assert snap["interval_s"] == 0.05


# ---------------------------------------------------------------------------
# Self-check verdicts
# ---------------------------------------------------------------------------

def _status_with_lag(p95=12.0, wedges=0, running=True):
    return {
        "status": "healthy",
        "event_loop": {
            "sampler_running": running,
            "p95_ms": p95,
            "max_ms": 40.0,
            "wedge_events": wedges,
        },
    }


def test_judge_healthy():
    verdict = forge_selfcheck.judge([10.0, 20.0, 30.0], _status_with_lag())
    assert verdict["healthy"] is True


def test_judge_health_breach():
    verdict = forge_selfcheck.judge([10.0, 6000.0], _status_with_lag())
    assert verdict["healthy"] is False
    assert verdict["checks"]["health_latency"]["pass"] is False


def test_judge_absent_loop_fields_is_honest_failure():
    verdict = forge_selfcheck.judge([10.0, 20.0], {"status": "healthy"})
    assert verdict["healthy"] is False
    assert verdict["checks"]["event_loop"]["present"] is False


def test_judge_wedge_events_fail():
    verdict = forge_selfcheck.judge([10.0, 20.0], _status_with_lag(wedges=2))
    assert verdict["healthy"] is False
    assert verdict["checks"]["event_loop"]["pass"] is False


def test_judge_stopped_sampler_fails():
    verdict = forge_selfcheck.judge([10.0, 20.0], _status_with_lag(running=False))
    assert verdict["healthy"] is False


def test_percentile_edges():
    assert forge_selfcheck.percentile([], 0.95) is None
    assert forge_selfcheck.percentile([5.0], 0.95) == 5.0


def test_invalid_lag_never_becomes_a_zero_or_nonfinite_measurement():
    import json

    stats = LagStats()
    for value in [float("nan"), float("inf"), -float("inf")]:
        stats.record(value)
    snap = stats.snapshot()
    assert snap["measurement_status"] == "unknown"
    assert snap["samples"] == snap["total_samples"] == 0
    assert snap["invalid_samples"] == 3
    assert snap["last_ms"] is snap["p95_ms"] is None
    json.dumps(snap, allow_nan=False)


def test_sampler_preserves_valid_stall_through_clock_faults_and_recovery(monkeypatch):
    import json
    from app.monitoring import loop_lag

    # First wake stalls, then the clock moves backwards and returns NaN,
    # then a fresh relative interval is valid again.
    clock = iter([1.0, 1.75, 5.0, 4.0, float("nan"), 8.0, 9.0, 9.25, 10.0])
    snapshots = []
    sampler = LoopLagSampler(interval_s=0.25, clock=lambda: next(clock))

    async def fake_sleep(_):
        snapshots.append(sampler.snapshot())
        if len(snapshots) == 5:
            raise asyncio.CancelledError

    monkeypatch.setattr(loop_lag.asyncio, "sleep", fake_sleep)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(sampler._run())

    _, stall, after_rollback, after_nan, recovery = snapshots
    assert stall["last_ms"] == after_rollback["last_ms"] == after_nan["last_ms"] == 500.0
    assert after_rollback["invalid_samples"] == 1
    assert after_nan["invalid_samples"] == recovery["invalid_samples"] == 2
    assert recovery["measurement_status"] == "observed"
    assert recovery["samples"] == recovery["total_samples"] == 2
    assert recovery["last_ms"] == 0.0
    assert recovery["max_ms"] == 500.0 and recovery["wedge_events"] == 1
    json.dumps(snapshots, allow_nan=False)
