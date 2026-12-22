"""Stored task state is not worker liveness; exercise the actual HTTP list route."""
import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api import tasks, routes
from app.memory.models import TaskEntity, TaskState


def row(task_id, state):
    old = datetime.now(timezone.utc) - timedelta(days=18)
    return TaskEntity(id=task_id, goal="synthetic fixture", workspace_path="/fixture",
                      state=state, created_at=old, updated_at=old,
                      metadata={"project_type": "default"})


@pytest.mark.asyncio
async def test_list_records_local_worker_evidence_and_no_mutation(monkeypatch):
    gate = asyncio.Event()
    active = asyncio.create_task(gate.wait())
    waiting = asyncio.create_task(gate.wait())
    done = asyncio.create_task(asyncio.sleep(0))
    await done
    monkeypatch.setattr(tasks, "_running_tasks", {"active": active, "waiting": waiting, "done": done})
    monkeypatch.setattr(tasks, "_executing_tasks", {"active", "done"})
    store = AsyncMock()
    store.list_tasks.return_value = [
        row("old", TaskState.RUNNING), row("active", TaskState.RUNNING),
        row("waiting", TaskState.READY), row("done", TaskState.VERIFYING),
        row("failed", TaskState.FAILED),
    ]
    app = FastAPI()
    app.include_router(routes.router, prefix="/api/v1")
    app.include_router(tasks.tasks_router, prefix="/api/v1")
    app.dependency_overrides[tasks.get_state_store] = lambda: store
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/tasks?limit=5")
            assert response.status_code == 200
            bodies = {x["id"]: x for x in response.json()}
            assert bodies["old"]["state"] == "RUNNING"
            assert bodies["old"]["worker_observation"] == "stored_active_unverified"
            assert bodies["active"]["worker_observation"] == "local_runner_active"
            assert bodies["waiting"]["worker_observation"] == "local_runner_waiting"
            assert bodies["done"]["worker_observation"] == "stored_active_unverified"
            assert bodies["failed"]["worker_observation"] == "no_local_runner_observed"
            for body in bodies.values():
                assert body["worker_observation_scope"] == "this_process_only"
                assert datetime.fromisoformat(body["worker_observed_at"]) > datetime.fromisoformat(body["updated_at"])
            q = await client.get("/api/v1/tasks/queue")
            assert q.json()["running"] == ["active"]
            assert q.json()["waiting"] == ["waiting"]
        store.list_tasks.assert_awaited_once()
        assert not store.save_task.called and not store.update_task_state.called
    finally:
        for task in (active, waiting):
            task.cancel()
        await asyncio.gather(active, waiting, return_exceptions=True)


@pytest.mark.asyncio
@pytest.mark.parametrize("phase", ["database", "provider_stamp"])
async def test_list_timeout_is_not_empty_success(monkeypatch, phase):
    cancelled = asyncio.Event()
    async def stalled(*args, **kwargs):
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.set()
    store = AsyncMock()
    if phase == "database":
        store.list_tasks.side_effect = stalled
    else:
        store.list_tasks.return_value = [row("completed", TaskState.COMPLETED)]
        monkeypatch.setattr(tasks, "get_provider_stamp", stalled)
    monkeypatch.setattr(tasks, "TASK_LIST_BUDGET_SECONDS", 0.05)
    app = FastAPI()
    app.include_router(routes.router, prefix="/api/v1")
    app.include_router(tasks.tasks_router, prefix="/api/v1")
    app.dependency_overrides[tasks.get_state_store] = lambda: store
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/tasks?limit=5")
    assert response.status_code == 503
    assert "no snapshot verified" in response.json()["detail"]
    assert cancelled.is_set()
    assert not store.save_task.called and not store.update_task_state.called
