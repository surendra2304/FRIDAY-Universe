"""Regression tests for the bounded import-scan child (TASK-P22-277).

The reflex brain's `scan_imports` walk imports every friday + friday_deep
module in one child process. On 2026-12-02 that child was the allocator
WATCH498 section 2 named: the full walk peaks at 233 MB RSS on live Server 1
and the four OOM-killed sweep victims that day carried 217-240 MB anon-rss,
inside a FRIDAY.service cgroup capped at 512M. The sweep therefore runs
bounded two ways: it is *skipped* when the cgroup has less than the bound in
headroom, and the child is *killed* if its RSS passes the bound mid-walk.
A skip logs and returns no incidents (the repair loop retries next pass); an
aborted walk reports one MEDIUM incident so the abort is visible, never
silent.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time

import pytest

from friday.cognition.reflex import (
    _IMPORT_SCAN_RSS_DEFAULT_MB,
    _IMPORT_SCAN_RSS_MIN_MB,
    _live_cgroup_memory,
    IncidentDetector,
    IncidentSeverity,
)

MB = 1024 * 1024


def _detector(tmp_path, **kwargs):
    return IncidentDetector(tmp_path, **kwargs)


def _never_called(*args, **kwargs):  # pragma: no cover - tripwire
    raise AssertionError("child runner must not be called on this path")


# -- env defaults -------------------------------------------------------


def test_default_bound_is_288_mb(tmp_path, monkeypatch):
    monkeypatch.delenv("FRIDAY_REFLEX_SCAN_IMPORTS_RSS_MB", raising=False)
    assert _detector(tmp_path).import_scan_rss_mb == _IMPORT_SCAN_RSS_DEFAULT_MB == 288


def test_env_bound_overrides_default(tmp_path, monkeypatch):
    monkeypatch.setenv("FRIDAY_REFLEX_SCAN_IMPORTS_RSS_MB", "128")
    assert _detector(tmp_path).import_scan_rss_mb == 128


def test_env_bound_clamps_to_minimum(tmp_path, monkeypatch):
    monkeypatch.setenv("FRIDAY_REFLEX_SCAN_IMPORTS_RSS_MB", "1")
    assert _detector(tmp_path).import_scan_rss_mb == _IMPORT_SCAN_RSS_MIN_MB == 64


def test_env_bound_invalid_falls_back_to_default(tmp_path, monkeypatch):
    monkeypatch.setenv("FRIDAY_REFLEX_SCAN_IMPORTS_RSS_MB", "not-a-number")
    assert _detector(tmp_path).import_scan_rss_mb == _IMPORT_SCAN_RSS_DEFAULT_MB


def test_env_disable_flag(tmp_path, monkeypatch):
    monkeypatch.setenv("FRIDAY_REFLEX_SCAN_IMPORTS_ENABLED", "0")
    assert _detector(tmp_path).import_scan_enabled is False


def test_constructor_arg_beats_env(tmp_path, monkeypatch):
    monkeypatch.setenv("FRIDAY_REFLEX_SCAN_IMPORTS_RSS_MB", "128")
    assert _detector(tmp_path, import_scan_rss_mb=200).import_scan_rss_mb == 200


# -- pre-flight headroom guard ------------------------------------------


def test_disabled_scan_spawns_nothing(tmp_path, monkeypatch):
    detector = _detector(tmp_path, import_scan_enabled=False)
    monkeypatch.setattr(detector, "_run_bounded_child", _never_called)
    assert detector.scan_imports() == []


def test_skip_when_headroom_below_bound(tmp_path, monkeypatch):
    # 400 MB used of 512 MB leaves 112 MB headroom < 288 MB bound.
    detector = _detector(
        tmp_path, cgroup_reader=lambda: (400 * MB, 512 * MB)
    )
    monkeypatch.setattr(detector, "_run_bounded_child", _never_called)
    assert detector.scan_imports() == []


def test_skip_exactly_at_the_boundary(tmp_path, monkeypatch):
    # used + bound == limit leaves zero headroom: the sweep must not run.
    detector = _detector(
        tmp_path, cgroup_reader=lambda: (224 * MB, 512 * MB)
    )
    monkeypatch.setattr(detector, "_run_bounded_child", _never_called)
    assert detector.scan_imports() == []


def test_run_when_headroom_suffices(tmp_path, monkeypatch):
    detector = _detector(
        tmp_path, cgroup_reader=lambda: (100 * MB, 512 * MB)
    )

    def _fake(argv, *, timeout_s):
        return 0, json.dumps([]) + "\n", "", False

    monkeypatch.setattr(detector, "_run_bounded_child", _fake)
    assert detector.scan_imports() == []


def test_unlimited_cgroup_runs(tmp_path, monkeypatch):
    detector = _detector(tmp_path, cgroup_reader=lambda: (100 * MB, None))

    def _fake(argv, *, timeout_s):
        return 0, json.dumps([]) + "\n", "", False

    monkeypatch.setattr(detector, "_run_bounded_child", _fake)
    assert detector.scan_imports() == []


def test_unknown_cgroup_runs_unguarded(tmp_path, monkeypatch):
    detector = _detector(tmp_path, cgroup_reader=lambda: (None, None))

    def _fake(argv, *, timeout_s):
        return 0, json.dumps([]) + "\n", "", False

    monkeypatch.setattr(detector, "_run_bounded_child", _fake)
    assert detector.scan_imports() == []


# -- parse contract unchanged -------------------------------------------


def test_failures_still_reported_with_old_severities(tmp_path, monkeypatch):
    detector = _detector(
        tmp_path, cgroup_reader=lambda: (100 * MB, 512 * MB)
    )
    failures = [
        {"module": "friday.desktop.app", "error": "ModuleNotFoundError: No module named 'PyQt6'"},
        {"module": "friday.broken", "error": "ImportError: boom"},
    ]

    def _fake(argv, *, timeout_s):
        return 0, json.dumps(failures) + "\n", "", False

    monkeypatch.setattr(detector, "_run_bounded_child", _fake)
    incidents = detector.scan_imports()
    assert [i.source for i in incidents] == ["friday.desktop.app", "friday.broken"]
    assert incidents[0].severity == IncidentSeverity.MEDIUM
    assert incidents[1].severity == IncidentSeverity.HIGH


def test_aborted_scan_reports_one_medium_incident(tmp_path, monkeypatch):
    detector = _detector(
        tmp_path, cgroup_reader=lambda: (100 * MB, 512 * MB)
    )

    def _fake(argv, *, timeout_s):
        return -9, "", "", True

    monkeypatch.setattr(detector, "_run_bounded_child", _fake)
    incidents = detector.scan_imports()
    assert len(incidents) == 1
    assert incidents[0].severity == IncidentSeverity.MEDIUM
    assert incidents[0].source == "import_scan"
    assert "288 MB bound" in incidents[0].summary


def test_timeout_still_reports_the_old_failure(tmp_path, monkeypatch):
    detector = _detector(
        tmp_path, cgroup_reader=lambda: (100 * MB, 512 * MB)
    )

    def _fake(argv, *, timeout_s):
        raise subprocess.TimeoutExpired(argv, timeout_s)

    monkeypatch.setattr(detector, "_run_bounded_child", _fake)
    incidents = detector.scan_imports()
    assert len(incidents) == 1
    assert incidents[0].severity == IncidentSeverity.MEDIUM
    assert "TimeoutExpired" in incidents[0].summary


# -- the watchdog itself, against real children --------------------------


def test_watchdog_kills_a_memory_hog(tmp_path):
    detector = _detector(tmp_path, import_scan_rss_mb=64)
    hog = [sys.executable, "-c", "x = bytearray(200 * 1024 * 1024); import time; time.sleep(10)"]
    started = time.monotonic()
    returncode, _out, _err, aborted = detector._run_bounded_child(hog, timeout_s=60)
    elapsed = time.monotonic() - started
    assert aborted is True
    assert returncode == -9  # SIGKILL
    assert elapsed < 10  # killed long before the 10 s sleep would end


def test_watchdog_allows_a_small_child(tmp_path):
    detector = _detector(tmp_path, import_scan_rss_mb=64)
    small = [sys.executable, "-c", "x = bytearray(10 * 1024 * 1024); print('hello')"]
    returncode, out, _err, aborted = detector._run_bounded_child(small, timeout_s=60)
    assert aborted is False
    assert returncode == 0
    assert out.strip() == "hello"


def test_bounded_child_timeout_raises(tmp_path):
    detector = _detector(tmp_path, import_scan_rss_mb=64)
    sleeper = [sys.executable, "-c", "import time; time.sleep(30)"]
    with pytest.raises(subprocess.TimeoutExpired):
        detector._run_bounded_child(sleeper, timeout_s=1)


# -- live reader degrades, never raises -----------------------------------


def test_live_cgroup_reader_never_raises():
    used, limit = _live_cgroup_memory()
    assert used is None or used >= 0
    assert limit is None or limit > 0
