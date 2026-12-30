"""Inference readiness DB probe: bounded, ok-cached, failures never cached."""

from __future__ import annotations

import asyncio

import pytest

from app import health as health_module


@pytest.mark.asyncio
async def test_healthy_cached(monkeypatch):
    calls = {"db": 0}

    async def db():
        calls["db"] += 1
        return True

    monkeypatch.setattr(health_module, "_probe_database", db)
    health_module._health_db_ok_at = float("-inf")
    assert await health_module._bounded_db_probe() is True
    assert await health_module._bounded_db_probe() is True
    assert calls["db"] == 1


@pytest.mark.asyncio
async def test_refused_never_cached(monkeypatch):
    calls = {"db": 0}

    async def db():
        calls["db"] += 1
        raise ConnectionError("refused")

    monkeypatch.setattr(health_module, "_probe_database", db)
    health_module._health_db_ok_at = float("-inf")
    assert await health_module._bounded_db_probe() is False
    assert await health_module._bounded_db_probe() is False
    assert calls["db"] == 2


@pytest.mark.asyncio
async def test_slow_times_out(monkeypatch):
    async def db():
        await asyncio.sleep(5)
        return True

    monkeypatch.setattr(health_module, "_probe_database", db)
    monkeypatch.setattr(health_module, "_HEALTH_DB_TIMEOUT_SECONDS", 0.05)
    health_module._health_db_ok_at = float("-inf")
    assert await health_module._bounded_db_probe() is False


def test_invalid_env_fallback(monkeypatch):
    monkeypatch.setenv("INFERENCE_HEALTH_DB_TIMEOUT_SECONDS", "abc")
    assert health_module._health_env_seconds("INFERENCE_HEALTH_DB_TIMEOUT_SECONDS", 2.0) == 2.0
