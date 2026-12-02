"""Tests for the TASK-P22-159 cp2 memory-spike recorder.

cp1 proved the FRIDAY.service kills are ~170 MB anon bursts that last well
under 60 s, so the 30 s guard poll and the 60 s trim both miss them (trim
samples 05:21:50 / 05:22:51 IST read 26–33 MB around a 05:22:20 critical
at 199.8 MB). The recorder samples cgroup memory.current + VmRSS every
5 s and logs the burst shape with a smaps_rollup snapshot at the 75%
crossing, so the next kill's cause can be read from the journal.
"""

from __future__ import annotations

import logging
import time

import friday.observability.proactive_engine as engine_module
from friday.observability.notifications import NotificationManager
from friday.observability.proactive_engine import (
    MEMORY_SPIKE_DEFAULT_KEEP_S,
    MEMORY_SPIKE_DEFAULT_SAMPLE_S,
    MEMORY_SPIKE_DEFAULT_THRESHOLD_PCT,
    CgroupMemory,
    MemorySpikeRecorder,
    ProactiveEngine,
    _read_smaps_rollup,
    _spike_keep_s,
    _spike_recorder_enabled,
    _spike_sample_interval_s,
    _spike_threshold_pct,
)


def _cg(used_mb, limit_mb=200.0):
    return CgroupMemory(
        limit_bytes=int(limit_mb * 1024 * 1024),
        used_bytes=int(used_mb * 1024 * 1024),
        swap_limit_bytes=None,
        swap_used_bytes=None,
    )


class _ScriptedCgroup:
    """read_cgroup_memory() replacement returning a scripted pct series."""

    def __init__(self, pcts):
        self._pcts = list(pcts)
        self._i = 0

    def __call__(self):
        pct = self._pcts[min(self._i, len(self._pcts) - 1)]
        self._i += 1
        return _cg(pct * 2.0)  # 200 MB cap: pct% of cap == used MB / 2


def _recorder(**kwargs):
    kwargs.setdefault("sample_interval_s", 60.0)
    kwargs.setdefault("threshold_pct", 75.0)
    kwargs.setdefault("keep_s", 600.0)
    return MemorySpikeRecorder(**kwargs)


# -- env gates --------------------------------------------------------------


def test_recorder_env_gates(monkeypatch):
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_RECORDER_ENABLED", "0")
    assert _spike_recorder_enabled() is False
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_RECORDER_ENABLED", "false")
    assert _spike_recorder_enabled() is False
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_RECORDER_ENABLED", "1")
    assert _spike_recorder_enabled() is True


def test_recorder_interval_default_and_bad_value(monkeypatch):
    monkeypatch.delenv("FRIDAY_MEMORY_SPIKE_SAMPLE_S", raising=False)
    assert _spike_sample_interval_s() == MEMORY_SPIKE_DEFAULT_SAMPLE_S == 5.0
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_SAMPLE_S", "not-a-number")
    assert _spike_sample_interval_s() == 5.0
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_SAMPLE_S", "0.1")
    assert _spike_sample_interval_s() == 0.5  # floored
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_SAMPLE_S", "2")
    assert _spike_sample_interval_s() == 2.0


def test_recorder_threshold_default_and_clamp(monkeypatch):
    monkeypatch.delenv("FRIDAY_MEMORY_SPIKE_THRESHOLD_PCT", raising=False)
    assert _spike_threshold_pct() == MEMORY_SPIKE_DEFAULT_THRESHOLD_PCT == 75.0
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_THRESHOLD_PCT", "not-a-number")
    assert _spike_threshold_pct() == 75.0
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_THRESHOLD_PCT", "150")
    assert _spike_threshold_pct() == 99.0
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_THRESHOLD_PCT", "0")
    assert _spike_threshold_pct() == 1.0


def test_recorder_keep_default_and_floor(monkeypatch):
    monkeypatch.delenv("FRIDAY_MEMORY_SPIKE_KEEP_S", raising=False)
    assert _spike_keep_s() == MEMORY_SPIKE_DEFAULT_KEEP_S == 600.0
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_KEEP_S", "not-a-number")
    assert _spike_keep_s() == 600.0
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_KEEP_S", "5")
    assert _spike_keep_s() == 60.0  # floored


# -- smaps_rollup -----------------------------------------------------------


def test_read_smaps_rollup_shape():
    rollup = _read_smaps_rollup()
    # On Linux the file exists and parses; elsewhere it is simply absent.
    assert rollup is None or (
        rollup["Rss"] > 0
        and rollup["Anonymous"] >= 0
        and 0 <= rollup["File"] <= rollup["Rss"]
    )


def test_read_smaps_rollup_missing_file():
    assert _read_smaps_rollup("/nonexistent/smaps_rollup") is None


# -- crossing logic (deterministic, no thread) ------------------------------


def test_spike_recorded_across_threshold(monkeypatch):
    monkeypatch.setattr(
        engine_module, "read_cgroup_memory", _ScriptedCgroup([50.0, 80.0, 95.0, 60.0])
    )
    recorder = _recorder()
    for _ in range(4):
        recorder._sample_once()
    assert len(recorder.spikes) == 1
    spike = recorder.spikes[0]
    assert spike.peak_pct == 95.0
    assert spike.peak_used_mb == 190.0
    assert spike.threshold_pct == 75.0
    # Only the samples from the 80% crossing onward belong to the spike;
    # the 50% sample below threshold is not part of it.
    assert len(spike.samples) == 3
    assert spike.duration_s >= 0
    assert spike.smaps_rollup is None or "Rss" in spike.smaps_rollup


def test_no_spike_below_threshold(monkeypatch):
    monkeypatch.setattr(
        engine_module, "read_cgroup_memory", _ScriptedCgroup([50.0, 70.0, 74.9])
    )
    recorder = _recorder()
    for _ in range(3):
        recorder._sample_once()
    assert recorder.spikes == []
    assert len(recorder.recent_samples()) == 3


def test_spike_stays_open_until_below_threshold(monkeypatch):
    monkeypatch.setattr(
        engine_module, "read_cgroup_memory", _ScriptedCgroup([80.0, 90.0, 85.0, 40.0])
    )
    recorder = _recorder()
    for _ in range(3):
        recorder._sample_once()
    assert recorder.spikes == []
    assert recorder._in_spike is True
    recorder._sample_once()
    assert len(recorder.spikes) == 1
    assert recorder.spikes[0].peak_pct == 90.0
    assert recorder._in_spike is False


def test_sample_none_without_cgroup(monkeypatch):
    monkeypatch.setattr(engine_module, "read_cgroup_memory", lambda: None)
    recorder = _recorder()
    assert recorder._sample_once() is None
    assert recorder.recent_samples() == []
    assert recorder.spikes == []


# -- background thread ------------------------------------------------------


def test_recorder_thread_records_spike(monkeypatch):
    monkeypatch.setattr(
        engine_module,
        "read_cgroup_memory",
        _ScriptedCgroup([10.0] * 4 + [90.0] * 4 + [10.0] * 40),
    )
    recorder = MemorySpikeRecorder(
        sample_interval_s=0.05, threshold_pct=75.0, keep_s=600.0
    )
    recorder.start()
    try:
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and len(recorder.spikes) < 1:
            time.sleep(0.05)
    finally:
        recorder.stop()
    assert len(recorder.spikes) >= 1
    assert recorder.spikes[0].peak_pct == 90.0
    assert recorder.spikes[0].peak_used_mb == 180.0


# -- P3: trim log quotes the cgroup next to VmRSS ---------------------------


def test_trim_log_quotes_cgroup_next_to_rss(monkeypatch, caplog):
    monkeypatch.setattr(
        engine_module,
        "trim_allocator",
        lambda: {
            "supported": True,
            "trimmed": True,
            "rss_before_mb": 30.5,
            "rss_after_mb": 30.4,
            "reclaimed_mb": 0.1,
        },
    )
    monkeypatch.setattr(engine_module, "read_cgroup_memory", lambda: _cg(190.0))
    engine = ProactiveEngine(NotificationManager())
    with caplog.at_level(logging.INFO):
        engine._maybe_trim_allocator()
    assert "rss_before=30.5MB" in caplog.text
    assert "rss_after=30.4MB" in caplog.text
    assert "cgroup=190.0MB" in caplog.text


# -- ProactiveEngine wiring -------------------------------------------------


def test_engine_starts_and_stops_spike_recorder(monkeypatch):
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_RECORDER_ENABLED", "1")
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_SAMPLE_S", "60")
    engine = ProactiveEngine(NotificationManager(), poll_interval_seconds=3600.0)
    engine.start()
    try:
        assert engine.spike_recorder is not None
        assert engine.spike_recorder.threshold_pct == 75.0
    finally:
        engine.stop()
    assert engine.spike_recorder is None


def test_engine_skips_recorder_when_disabled(monkeypatch):
    monkeypatch.setenv("FRIDAY_MEMORY_SPIKE_RECORDER_ENABLED", "0")
    engine = ProactiveEngine(NotificationManager(), poll_interval_seconds=3600.0)
    engine.start()
    try:
        assert engine.spike_recorder is None
    finally:
        engine.stop()
