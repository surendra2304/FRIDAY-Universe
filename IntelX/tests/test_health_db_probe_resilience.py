"""DB health probe: bounded, ok-cached briefly, failures never cached."""

from __future__ import annotations

import asyncio

import pytest

from intelx.api.v1 import health as health_module


@pytest.mark.asyncio
async def test_healthy_db_probe_cached_briefly(monkeypatch):
    calls = {"db": 0}

    async def db():
        calls["db"] += 1
        return True

    monkeypatch.setattr(health_module, "_probe_database", db)
    health_module._HEALTH_CACHE.clear()
    assert await health_module._bounded_db_probe() is True
    assert await health_module._bounded_db_probe() is True
    assert calls["db"] == 1


@pytest.mark.asyncio
async def test_refused_db_never_cached(monkeypatch):
    calls = {"db": 0}

    async def db():
        calls["db"] += 1
        return False

    monkeypatch.setattr(health_module, "_probe_database", db)
    health_module._HEALTH_CACHE.clear()
    assert await health_module._bounded_db_probe() is False
    assert await health_module._bounded_db_probe() is False
    assert calls["db"] == 2


@pytest.mark.asyncio
async def test_slow_db_probe_times_out_degraded(monkeypatch):
    async def db():
        await asyncio.sleep(5)
        return True

    monkeypatch.setattr(health_module, "_probe_database", db)
    monkeypatch.setattr(health_module, "_HEALTH_PROBE_TIMEOUT_SECONDS", 0.05)
    health_module._HEALTH_CACHE.clear()
    assert await health_module._bounded_db_probe() is False


def test_invalid_env_seconds_fallback(monkeypatch):
    monkeypatch.setenv("INTELX_HEALTH_PROBE_TIMEOUT_SECONDS", "abc")
    assert health_module._env_seconds("INTELX_HEALTH_PROBE_TIMEOUT_SECONDS", 3.0) == 3.0
    monkeypatch.setenv("INTELX_HEALTH_PROBE_TIMEOUT_SECONDS", "inf")
    assert health_module._env_seconds("INTELX_HEALTH_PROBE_TIMEOUT_SECONDS", 3.0) == 3.0
