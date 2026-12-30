"""FRIDAY health DB probe: bounded, ok-cached, failures never cached."""

from __future__ import annotations

import time

import pytest

from friday.api import server as server_module


@pytest.mark.asyncio
async def test_healthy_cached(monkeypatch):
    calls = {"db": 0}

    def db():
        calls["db"] += 1
        return "connected", "oracle", None

    monkeypatch.setattr(server_module, "_probe_memory_database", db)
    server_module._health_db_ok = None
    assert (await server_module._bounded_probe_memory_database())[0] == "connected"
    assert (await server_module._bounded_probe_memory_database())[0] == "connected"
    assert calls["db"] == 1


@pytest.mark.asyncio
async def test_refused_never_cached(monkeypatch):
    calls = {"db": 0}

    def db():
        calls["db"] += 1
        return "unavailable", "oracle", "DPY6000"

    monkeypatch.setattr(server_module, "_probe_memory_database", db)
    server_module._health_db_ok = None
    assert (await server_module._bounded_probe_memory_database())[0] == "unavailable"
    assert (await server_module._bounded_probe_memory_database())[0] == "unavailable"
    assert calls["db"] == 2


@pytest.mark.asyncio
async def test_slow_times_out(monkeypatch):
    def db():
        time.sleep(5)
        return "connected", "oracle", None

    monkeypatch.setattr(server_module, "_probe_memory_database", db)
    monkeypatch.setattr(server_module, "_HEALTH_DB_TIMEOUT_SECONDS", 0.05)
    server_module._health_db_ok = None
    result = await server_module._bounded_probe_memory_database()
    assert result[0] == "unavailable"
    assert result[2] == "HealthProbeTimeout"


def test_invalid_env_fallback(monkeypatch):
    monkeypatch.setenv("FRIDAY_HEALTH_DB_TIMEOUT_SECONDS", "abc")
    assert server_module._health_env_seconds("FRIDAY_HEALTH_DB_TIMEOUT_SECONDS", 2.0) == 2.0
