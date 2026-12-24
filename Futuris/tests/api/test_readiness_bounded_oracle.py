"""Readiness uses one bounded dialect-independent schema check, never SELECT 1;."""
import asyncio
from types import SimpleNamespace
from weakref import WeakSet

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


@pytest.fixture
def bounded_probe_fixture(monkeypatch):
    monkeypatch.setattr(storage_db, "engine", OracleFixture())
    monkeypatch.setattr(storage_db, "_schema_probe_task", None)
    monkeypatch.setattr(storage_db, "_schema_probe_started", 0.0)
    monkeypatch.setattr(storage_db, "_schema_probe_detached", None)
    monkeypatch.setattr(storage_db, "_schema_probe_abandoned", WeakSet())
    monkeypatch.setattr(storage_db, "_SCHEMA_PROBE_TIMEOUT_SECONDS", 0.01)
    monkeypatch.setattr(storage_db, "_SCHEMA_PROBE_MAX_AGE_SECONDS", 15.0)
    # Only the storage probe sees synthetic time; asyncio's own clock is real.
    clock = [100.0]
    monkeypatch.setattr(storage_db, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    gates = [asyncio.Event() for _ in range(4)]
    started = [asyncio.Event() for _ in range(4)]
    calls, cancelled = [], []
    async def probe():
        idx = len(calls)
        calls.append(idx)
        started[idx].set()
        try:
            await gates[idx].wait()
        except asyncio.CancelledError:
            cancelled.append(idx)
            raise
        return _ready()
    monkeypatch.setattr(storage_db, "verify_schema", probe)
    return clock, gates, started, calls, cancelled


@pytest.mark.asyncio
async def test_ready_probe_capacity_hard_cap_and_recovery(bounded_probe_fixture):
    clock, gates, started, calls, cancelled = bounded_probe_fixture
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        tasks = []
        waiters = []
        try:
            # First request keeps waiting, then a stale replacement is permitted.
            first_waiter = asyncio.create_task(storage_db.verify_schema_bounded(timeout_seconds=10))
            waiters.append(first_waiter)
            await asyncio.wait_for(started[0].wait(), 1)
            assert calls == [0]
            tasks.append(storage_db._schema_probe_task)
            clock[0] += 16
            r = await client.get("/ready")
            assert r.status_code == 503
            assert calls == [0, 1]
            tasks.append(storage_db._schema_probe_task)
            assert storage_db._schema_probe_detached is tasks[0]

            # Even repeated stale polls don't create a third driver checkout.
            for _ in range(10):
                clock[0] += 16
                one, two = await asyncio.gather(client.get("/ready"), client.get("/ready"))
                assert one.status_code == two.status_code == 503
                assert one.json()["probe_capacity_exhausted"] is True
                assert two.json()["database"] == "check_pending"
            assert calls == [0, 1] and not cancelled

            # A late success from the detached probe is not readiness evidence,
            # including for the original waiter. Its slot can now recover.
            gates[0].set()
            await tasks[0]
            stale = await first_waiter
            assert stale["ready"] is False and stale["pending"] is True

            clock[0] += 1
            third_waiter = asyncio.create_task(client.get("/ready"))
            waiters.append(third_waiter)
            await asyncio.wait_for(started[2].wait(), 1)
            assert calls == [0, 1, 2]
            tasks.append(storage_db._schema_probe_task)
            gates[2].set()
            fresh = await third_waiter
            assert fresh.status_code == 200

            # Superseded second probe completes, but cannot poison the next
            # independently checked readiness request with its old success.
            gates[1].set()
            await tasks[1]
            clock[0] += 1
            pending = await client.get("/ready")
            assert pending.status_code == 503
            assert calls == [0, 1, 2, 3] and not cancelled
            tasks.append(storage_db._schema_probe_task)
        finally:
            for gate in gates:
                gate.set()
            await asyncio.gather(*(task for task in tasks + waiters if task is not None), return_exceptions=True)


@pytest.mark.asyncio
async def test_completed_but_stale_probe_is_not_fresh_readiness(bounded_probe_fixture):
    clock, gates, started, calls, cancelled = bounded_probe_fixture
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        try:
            assert (await client.get("/ready")).status_code == 503
            task = storage_db._schema_probe_task
            clock[0] += 16
            gates[0].set()
            await task
            # A completed stale result is ignored rather than relabelled as
            # newly observed. A fresh check is started within the normal cap.
            response = await client.get("/ready")
            assert response.status_code == 503
            assert calls == [0, 1]
            gates[1].set()
            await storage_db._schema_probe_task
            assert (await client.get("/ready")).status_code == 200
            assert not cancelled
        finally:
            for gate in gates:
                gate.set()
            if storage_db._schema_probe_task:
                await storage_db._schema_probe_task
