"""Cached bounded Oracle probe for /health and /ready (db_probe_cache).

The probe must not pay a fresh Oracle logon per call: verdict cached for
a TTL, single background refresh, guard-busy serves last verdict labelled
stale with age, cold call hard-bounded, env values clamped.
"""
import threading
import time

import pytest

from db_probe_cache import CachedProbe, env_seconds


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    monkeypatch.delenv("TEST_PROBE_TTL", raising=False)
    monkeypatch.delenv("TEST_PROBE_TIMEOUT", raising=False)


def _probe(live):
    return CachedProbe(live, "TEST_PROBE_TTL", "TEST_PROBE_TIMEOUT")


def test_cache_hit_avoids_repeat_live_probe():
    calls = []
    probe = _probe(lambda: calls.append(1) or ("oracle", "connected"))
    assert probe.verdict() == ("oracle", "connected")
    assert probe.verdict() == ("oracle", "connected")
    meta = probe.meta()
    assert len(calls) == 1
    assert meta["stale"] is False
    assert meta["age_seconds"] is not None and meta["age_seconds"] < 5
    assert meta["last_success_age_seconds"] is not None


def test_guard_busy_serves_stale_labelled():
    release = threading.Event()
    calls = []

    def slow_live():
        calls.append(1)
        release.wait(5)
        return ("oracle", "connected")

    probe = _probe(slow_live)
    with probe._lock:
        probe._backend = "oracle"
        probe._status = "connected"
        probe._checked_at = time.monotonic() - 30
        probe._last_success_at = time.monotonic() - 30
    started = time.monotonic()
    meta = probe.meta()
    assert time.monotonic() - started < 1  # cache serve, background refresh
    assert meta["status"] == "connected"
    assert meta["stale"] is True
    assert meta["age_seconds"] >= 30
    probe.meta()  # refreshing: must not start a second probe
    time.sleep(0.1)
    assert len(calls) == 1
    release.set()


def test_cold_call_hard_bounded(monkeypatch):
    monkeypatch.setenv("TEST_PROBE_TIMEOUT", "0.5")

    def hung_live():
        time.sleep(3)
        return ("oracle", "connected")

    probe = _probe(hung_live)
    started = time.monotonic()
    meta = probe.meta()
    assert time.monotonic() - started < 2
    assert meta["status"] == "unavailable"
    assert meta["age_seconds"] is None


def test_env_clamp(monkeypatch):
    monkeypatch.setenv("TEST_PROBE_TTL", "99999")
    assert env_seconds("TEST_PROBE_TTL", 20, 5, 60) == 60
    monkeypatch.setenv("TEST_PROBE_TTL", "nan")
    assert env_seconds("TEST_PROBE_TTL", 20, 5, 60) == 20
    monkeypatch.setenv("TEST_PROBE_TTL", "junk")
    assert env_seconds("TEST_PROBE_TTL", 20, 5, 60) == 20
    monkeypatch.setenv("TEST_PROBE_TTL", "1")
    assert env_seconds("TEST_PROBE_TTL", 20, 5, 60) == 5
