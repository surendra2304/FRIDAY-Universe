"""Live-preimage Forge stored-summary mount proof; synthetic records only."""
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api import tasks as tasks_api
from app.config.production import production_settings
from app.memory.models import TaskState

KEY = "fixture-dedicated-forge-key-0123456789"
FRIDAY_KEY = "fixture-friday-key-not-for-forge-012345"
SECRET = "SYNTHETIC-SENSITIVE-ERROR-NEVER-RETURN"


def row(id, state=TaskState.READY, archive=False, updated_at=None):
    return SimpleNamespace(
        id=id, state=state, metadata={"archived": archive, "note": SECRET},
        updated_at=updated_at or datetime.now(timezone.utc), goal=SECRET,
        progress_percentage=99,
    )


class FakeStore:
    def __init__(self):
        self.rows = []
        self.calls = []
        self.fail = False
        self.lookup = []

    async def list_tasks(self, **kwargs):
        self.calls.append(kwargs)
        if self.fail:
            raise RuntimeError(SECRET)
        return self.rows

    async def get_task(self, task_id):
        self.lookup.append(task_id)
        return None

    async def get_audit_trail(self, task_id):
        if task_id == "unknown":
            raise RuntimeError(SECRET)
        if task_id == "degraded":
            return [SimpleNamespace(event_type="task.provider_degraded", payload={"provider": SECRET})]
        return []

    async def get_latest_task_graph_for_project(self, task_id):
        return SimpleNamespace(nodes={"node": SimpleNamespace(result={"generation_degraded": False})})


@pytest.fixture
def mounted(monkeypatch):
    monkeypatch.setattr(production_settings, "forge_api_key", KEY)
    monkeypatch.setattr(production_settings, "friday_api_key", FRIDAY_KEY)
    store = FakeStore()
    app = FastAPI()
    app.include_router(tasks_api.tasks_router, prefix="/api/v1")
    app.dependency_overrides[tasks_api.get_state_store] = lambda: store
    return app, store


@pytest.mark.asyncio
async def test_exact_typed_route_metadata_auth_and_dynamic_order(mounted):
    app, store = mounted
    store.rows = [
        row("archived", archive=True), row("degraded", TaskState.COMPLETED),
        row("unknown", TaskState.COMPLETED), row("clean", TaskState.COMPLETED),
        row("ready"), row("future", updated_at=datetime.now(timezone.utc)+timedelta(days=1)),
        row("outside"),
    ]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture") as c:
        for supplied, expected in ((None, 401), (FRIDAY_KEY, 403), ("wrong", 403)):
            headers = {} if supplied is None else {"Authorization": "Bearer "+supplied}
            r = await c.get("/api/v1/tasks/stored-summary", headers=headers)
            assert r.status_code == expected and store.calls == [] and store.lookup == []
        headers = {"Authorization": "Bearer "+KEY}
        r = await c.get("/api/v1/tasks/stored-summary", headers=headers)
        assert r.status_code == 200, r.text
        assert SECRET not in r.text and KEY not in r.text
        out = r.json()
        assert out["evidence_scope"] == "bounded_stored_task_lifecycle"
        assert out["source"] == "stored_task_records"
        assert out["limit"] == 5 and out["complete_inventory"] is False
        assert out["live_execution_verified"] is False
        assert [x["id"] for x in out["records"]] == ["degraded", "unknown", "clean", "ready", "future"]
        assert [x["provider_degradation_status"] for x in out["records"]] == [
            "recorded", "unavailable", "not_recorded", "not_applicable", "not_applicable"]
        assert out["records"][-1]["updated_at"] is None
        assert out["records"][-1]["timestamp_status"] == "unverified"
        assert all(set(x) == {"id","state","archived","updated_at","timestamp_status","provider_degradation_status"} for x in out["records"])
        assert store.calls == [{"state": None, "limit": 55, "since_timestamp": None}]
        assert store.lookup == []
        r = await c.get("/api/v1/tasks/missing-task", headers=headers)
        assert r.status_code == 404 and store.lookup == ["missing-task"]


@pytest.mark.asyncio
async def test_endpoint_bounds_bad_metadata_and_unavailable(mounted, monkeypatch, caplog):
    app, store = mounted
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture") as c:
        headers = {"X-API-Key": KEY}
        for limit in (0, 6):
            r = await c.get("/api/v1/tasks/stored-summary", headers=headers, params={"limit": limit})
            assert r.status_code == 422 and store.calls == []
        store.fail = True
        r = await c.get("/api/v1/tasks/stored-summary", headers=headers)
        assert r.status_code == 503 and SECRET not in r.text and SECRET not in caplog.text
        store.fail = False
        for rows in ([row("same"), row("same")], [row("sk-fixture")], [row("bad", archive=False)]*56):
            store.rows = rows
            r = await c.get("/api/v1/tasks/stored-summary", headers=headers)
            assert r.status_code == 503 and SECRET not in r.text
        store.rows = []
        r = await c.get("/api/v1/tasks/stored-summary", headers=headers)
        assert r.status_code == 200 and r.json()["records"] == []
        monkeypatch.setattr(production_settings, "forge_api_key", FRIDAY_KEY)
        r = await c.get("/api/v1/tasks/stored-summary", headers={"Authorization": "Bearer "+FRIDAY_KEY})
        assert r.status_code == 503

