"""Startup never prewarms a listener whose storage is not verified."""
import asyncio
from types import SimpleNamespace

import pytest

from futuris.api import app as api_module
from futuris.storage import db as storage_db


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", ["not_ready", "exception"])
async def test_startup_skips_warmup_when_schema_failed(monkeypatch, failure):
    warm_calls = 0
    async def schema():
        if failure == "exception":
            raise RuntimeError("fixture")
        return {"ready": False, "missing": ["forecasts"], "error": "OperationalError"}
    async def warm():
        nonlocal warm_calls
        warm_calls += 1
        return {}
    monkeypatch.setattr(api_module, "ensure_schema", schema)
    monkeypatch.setattr(storage_db, "warm_pool", warm)
    await api_module._startup_db_init()
    assert warm_calls == 0


@pytest.mark.asyncio
async def test_startup_waits_for_verified_schema_before_warmup(monkeypatch):
    started = asyncio.Event()
    gate = asyncio.Event()
    order = []
    async def schema():
        order.append("schema")
        started.set()
        await gate.wait()
        order.append("verified")
        return {"ready": True, "present": 3}
    async def warm():
        order.append("warm")
        return {"requested": 3, "warmed": 3, "pending": 0, "failed": 0}
    monkeypatch.setattr(api_module, "ensure_schema", schema)
    monkeypatch.setattr(storage_db, "warm_pool", warm)
    task = asyncio.create_task(api_module._startup_db_init())
    try:
        await started.wait()
        await asyncio.sleep(0)
        assert order == ["schema"]
        gate.set()
        await task
        assert order == ["schema", "verified", "warm"]
    finally:
        gate.set()
        await task


@pytest.mark.asyncio
async def test_default_warmup_has_small_bounded_connection_burst(monkeypatch):
    calls = 0
    finished = 0
    cancelled = False
    gate = asyncio.Event()
    class Context:
        async def __aenter__(self):
            nonlocal calls, cancelled
            calls += 1
            try:
                await gate.wait()
            except asyncio.CancelledError:
                cancelled = True
                raise
        async def __aexit__(self, *args):
            nonlocal finished
            finished += 1
    engine = SimpleNamespace(
        pool=SimpleNamespace(size=lambda: 10, checkedin=lambda: 0),
        connect=lambda: Context(),
    )
    monkeypatch.setattr(storage_db, "engine", engine)
    try:
        result = await storage_db.warm_pool(budget_seconds=0.01)
        assert result == {"requested": 3, "warmed": 0, "pending": 3, "failed": 0}
        assert calls == 3 and not cancelled
    finally:
        gate.set()
        for _ in range(10):
            await asyncio.sleep(0)
    assert finished == 3 and not cancelled
