"""Readiness reuses the non-cancelling schema probe rather than issuing SQL."""
import asyncio
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from futuris.api.app import app
from futuris.storage import db as storage_db

READY = {"ready": True, "expected": 2, "present": 2, "missing": [], "error": None}


@pytest.mark.asyncio
@pytest.mark.parametrize("verdict,status,detail,database", [
    (READY, 200, "SCHEMA_VERIFIED", "connected"),
    ({"ready": False, "missing": ["forecasts"], "error": None},
     503, "SCHEMA_INCOMPLETE", "schema_incomplete"),
    ({"ready": False, "error": "OperationalError", "missing": ["forecasts"]},
     503, "STORAGE_PROBE_FAILED", "unknown"),
])
async def test_readiness_only_uses_schema_probe(monkeypatch, verdict, status, detail, database):
    calls = 0
    async def probe():
        nonlocal calls
        calls += 1
        return verdict
    monkeypatch.setattr(storage_db, "verify_schema", probe)
    monkeypatch.setattr(storage_db, "_schema_probe_task", None)
    # A real DB checkout would break this test; the probe is the only allowed boundary.
    def forbidden_checkout():
        raise AssertionError("duplicate checkout")
    monkeypatch.setattr(storage_db, "engine", SimpleNamespace(dialect=SimpleNamespace(name="oracle"), connect=forbidden_checkout))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/ready")
    assert response.status_code == status
    payload = response.json()
    assert payload["database"] == database and payload["detail"] == detail
    assert calls == 1


@pytest.mark.asyncio
async def test_pending_readiness_coalesces_and_does_not_cancel(monkeypatch):
    calls = 0
    gate = asyncio.Event()
    cancelled = False
    async def probe():
        nonlocal calls, cancelled
        calls += 1
        try:
            await gate.wait()
            return READY
        except asyncio.CancelledError:
            cancelled = True
            raise
    original = storage_db.verify_schema_bounded
    async def short_budget(timeout_seconds=None):
        assert timeout_seconds == 2.0
        return await original(timeout_seconds=0.01)
    monkeypatch.setattr(storage_db, "verify_schema", probe)
    monkeypatch.setattr(storage_db, "verify_schema_bounded", short_budget)
    monkeypatch.setattr(storage_db, "_schema_probe_task", None)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        try:
            first, second = await asyncio.gather(client.get("/ready"), client.get("/ready"))
            for response in (first, second):
                assert response.status_code == 503
                assert response.json()["detail"] == "STORAGE_CHECK_PENDING"
                assert response.json()["database"] == "unknown"
            assert calls == 1 and not cancelled
            task = storage_db._schema_probe_task
            assert task is not None and not task.done()
            gate.set()
            await task
            last = await client.get("/ready")
            assert last.status_code == 200 and calls == 1 and not cancelled
        finally:
            gate.set()
            task = storage_db._schema_probe_task
            if task is not None and not task.done():
                await task


@pytest.mark.asyncio
async def test_probe_exception_redacted(monkeypatch):
    async def error(timeout_seconds=None):
        raise RuntimeError("private fixture details")
    monkeypatch.setattr(storage_db, "verify_schema_bounded", error)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/ready")
    assert response.status_code == 503
    assert response.json()["error"] == "RuntimeError"
    assert "private fixture" not in response.text
    assert response.json()["database"] == "unknown"
