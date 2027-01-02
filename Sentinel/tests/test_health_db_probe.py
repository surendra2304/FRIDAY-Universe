"""Sentinel DB probe: bounded, ok-cached, failures never cached."""

from __future__ import annotations

import asyncio

import pytest

from sentinel.apps.api import main as main_module


@pytest.mark.asyncio
async def test_healthy_cached(monkeypatch):
    calls = {"db": 0}

    async def db():
        calls["db"] += 1
        return True

    monkeypatch.setattr(main_module, "_probe_database", db)
    main_module._health_db_ok_at = float("-inf")
    assert await main_module._bounded_db_probe() is True
    assert await main_module._bounded_db_probe() is True
    assert calls["db"] == 1


@pytest.mark.asyncio
async def test_refused_never_cached(monkeypatch):
    calls = {"db": 0}

    async def db():
        calls["db"] += 1
        raise ConnectionError("refused")

    monkeypatch.setattr(main_module, "_probe_database", db)
    main_module._health_db_ok_at = float("-inf")
    assert await main_module._bounded_db_probe() is False
    assert await main_module._bounded_db_probe() is False
    assert calls["db"] == 2


@pytest.mark.asyncio
async def test_slow_times_out_fail_closed(monkeypatch):
    async def db():
        await asyncio.sleep(5)
        return True

    monkeypatch.setattr(main_module, "_probe_database", db)
    monkeypatch.setattr(main_module, "_HEALTH_DB_TIMEOUT_SECONDS", 0.05)
    main_module._health_db_ok_at = float("-inf")
    assert await main_module._bounded_db_probe() is False


def test_invalid_env_fallback(monkeypatch):
    monkeypatch.setenv("SENTINEL_HEALTH_DB_TIMEOUT_SECONDS", "abc")
    assert main_module._health_env_seconds("SENTINEL_HEALTH_DB_TIMEOUT_SECONDS", 2.0) == 2.0
