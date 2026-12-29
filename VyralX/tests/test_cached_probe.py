"""Cached bounded dependency probe for /health and /ready (app.probe_cache)."""
import threading
import time

import pytest

from app.probe_cache import CachedResult, env_seconds


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    monkeypatch.delenv("TEST_PROBE_TTL", raising=False)
    monkeypatch.delenv("TEST_PROBE_TIMEOUT", raising=False)


def _probe(live):
    return CachedResult(live, "TEST_PROBE_TTL", "TEST_PROBE_TIMEOUT")


def test_cache_hit_avoids_repeat_live_probe():
    calls = []
    probe = _probe(lambda: calls.append(1) or {"database_ok": True})
    assert probe.meta()["result"] == {"database_ok": True}
    meta = probe.meta()
    assert len(calls) == 1
    assert meta["stale"] is False
    assert meta["age_seconds"] is not None and meta["age_seconds"] < 5


def test_guard_busy_serves_stale_labelled():
    release = threading.Event()
    calls = []

    def slow_live():
        calls.append(1)
        release.wait(5)
        return {"database_ok": True}

    probe = _probe(slow_live)
    with probe._lock:
        probe._result = {"database_ok": True}
        probe._checked_at = time.monotonic() - 30
    started = time.monotonic()
    meta = probe.meta()
    assert time.monotonic() - started < 1
    assert meta["result"] == {"database_ok": True}
    assert meta["stale"] is True
    assert meta["age_seconds"] >= 30
    probe.meta()
    time.sleep(0.1)
    assert len(calls) == 1
    release.set()


def test_cold_call_hard_bounded(monkeypatch):
    monkeypatch.setenv("TEST_PROBE_TIMEOUT", "0.5")

    def hung_live():
        time.sleep(3)
        return {"database_ok": True}

    probe = _probe(hung_live)
    started = time.monotonic()
    meta = probe.meta()
    assert time.monotonic() - started < 2
    assert meta["result"] is None
    assert meta["age_seconds"] is None


def test_env_clamp(monkeypatch):
    monkeypatch.setenv("TEST_PROBE_TTL", "99999")
    assert env_seconds("TEST_PROBE_TTL", 20, 5, 60) == 60
    monkeypatch.setenv("TEST_PROBE_TTL", "nan")
    assert env_seconds("TEST_PROBE_TTL", 20, 5, 60) == 20
    monkeypatch.setenv("TEST_PROBE_TTL", "junk")
    assert env_seconds("TEST_PROBE_TTL", 20, 5, 60) == 20
