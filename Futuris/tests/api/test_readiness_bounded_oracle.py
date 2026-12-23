"""Readiness uses one bounded dialect-independent schema check, never SELECT 1;."""
import asyncio
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from futuris.api.app import app
from futuris.storage import db as storage_db


def _ready(**overrides):
    return {"ready": True, "expected": 2, "present": 2, "missing": [], "error": None} | overrides


class OracleFixture:
    dialect = SimpleNamespace(name="oracle")

    def connect(self):
        raise AssertionError("/ready must not open a second direct checkout")


@pytest.mark.asyncio
@pytest.mark.parametrize("report,code,database", [
    (_ready(), 200, "connected"),
    (_ready(ready=False, pending=True, expected=0, present=0), 503, "check_pending"),
    (_ready(ready=False, present=1, missing=["forecast"]), 503, "schema_incomplete"),
    (_ready(ready=False, error="DatabaseError"), 503, "disconnected"),
    (_ready(ready=True, present=1, missing=["forecast"]), 503, "check_unverified"),
    (_ready(expected=True, present=True), 503, "check_unverified"),
    (_ready(ready=False, error="postgres://private-fixture"), 503, "disconnected"),
])
async def test_ready_classifies_bounded_schema_evidence(monkeypatch, report, code, database):
    monkeypatch.setattr(storage_db, "engine", OracleFixture())
    calls = []
    async def probe():
        calls.append(1)
        return report
    monkeypatch.setattr(storage_db, "verify_schema_bounded", probe)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        response = await client.get("/ready")
        assert response.status_code == code
        data = response.json()
        assert data["database"] == database
        assert data["database_backend"] == "oracle"
        assert data["evidence_class"] == "bounded_live_schema_inspection"
        assert "private-fixture" not in response.text
        assert calls == [1]
        if database == "check_pending":
            assert data["storage_status"] == "unknown" and data["pending"] is True
        head = await client.head("/ready")
        assert head.status_code == code


@pytest.mark.asyncio
async def test_ready_shares_real_bounded_probe_and_recovers_without_cancel(monkeypatch):
    monkeypatch.setattr(storage_db, "engine", OracleFixture())
    monkeypatch.setattr(storage_db, "_schema_probe_task", None)
    monkeypatch.setattr(storage_db, "_schema_probe_started", 0.0)
    monkeypatch.setattr(storage_db, "_SCHEMA_PROBE_TIMEOUT_SECONDS", 0.01)
    gate = asyncio.Event()
    calls, cancelled = [], []
    async def unresolved():
        calls.append(1)
        try:
            await gate.wait()
        except asyncio.CancelledError:
            cancelled.append(True)
            raise
        return _ready()
    monkeypatch.setattr(storage_db, "verify_schema", unresolved)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        try:
            one, two = await asyncio.gather(client.get("/ready"), client.get("/ready"))
            assert one.status_code == two.status_code == 503
            assert one.json()["database"] == two.json()["database"] == "check_pending"
            assert calls == [1] and not cancelled
            gate.set()
            task = storage_db._schema_probe_task
            if task is not None:
                await task
            recovered = await client.get("/ready")
            assert recovered.status_code == 200
            assert recovered.json()["database"] == "connected"
            assert calls == [1] and not cancelled
        finally:
            gate.set()
            if storage_db._schema_probe_task:
                await storage_db._schema_probe_task
