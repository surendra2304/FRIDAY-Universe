"""Queue and status must distinguish persisted lifecycle from an observed local runner."""
import asyncio
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api import delegate, tasks as tasks_api
from app.memory.models import TaskMode, TaskState


@pytest.mark.asyncio
async def test_actual_queue_and_status_track_slots_not_coroutine_frame(monkeypatch):
    monkeypatch.setattr(tasks_api, "_running_tasks", {})
    monkeypatch.setattr(tasks_api, "_execution_slot_holders", set())
    monkeypatch.setattr(tasks_api, "_execution_slots", asyncio.Semaphore(1))
    monkeypatch.setattr(tasks_api, "MAX_CONCURRENT_TASKS", 1)
    gates = {name: asyncio.Event() for name in ("one", "two", "cancelled")}
    entered = {name: asyncio.Event() for name in gates}

    async def synthetic_body(task_id, *_):
        entered[task_id].set()
        await gates[task_id].wait()

    monkeypatch.setattr(tasks_api, "_run_task_body", synthetic_body)
    task = SimpleNamespace(state=TaskState.RUNNING, mode=TaskMode.AUTONOMOUS,
                           goal="synthetic", progress_percentage=10,
                           created_at=datetime.now(UTC), updated_at=datetime.now(UTC),
                           error_message=None)
    async def get_task(_):
        return task
    async def list_tasks(**_):
        return [task] * 5
    async def stamp(*_):
        return None
    monkeypatch.setattr(delegate, "get_provider_stamp", stamp)
    monkeypatch.setattr(delegate.workspace_manager, "get_workspace_paths", lambda _: None)
    monkeypatch.setattr(delegate, "_task_artifact_paths", lambda _: [])
    app = FastAPI()
    app.include_router(tasks_api.tasks_router)
    app.include_router(delegate.delegate_router)
    app.dependency_overrides[delegate.get_state_store] = lambda: SimpleNamespace(get_task=get_task, list_tasks=list_tasks)
    app.dependency_overrides[delegate.get_orchestrator] = lambda: SimpleNamespace()
    tasks_api._schedule_execution("one")
    tasks_api._schedule_execution("two")
    tasks_api._schedule_execution("cancelled")
    all_tasks = list(tasks_api._running_tasks.values())
    try:
        await asyncio.wait_for(entered["one"].wait(), timeout=1)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture") as client:
            q = (await client.get("/tasks/queue")).json()
            assert q["running"] == ["one"] and q["waiting"] == ["cancelled", "two"]
            assert q["worker_progress_verified"] is False
            summary = await client.post("/forge/delegate", json={"action": "status", "source_agent": "fixture"})
            assert summary.status_code == 200
            result = summary.json()["result"]
            assert result["active_tasks"] == 1 and result["queued_tasks"] == 2
            assert result["recent_stored_task_count"] == 5 and result["engine_status"] == "API_RESPONDED"
            for tid, expected, evidence in (
                ("one", "RUNNING", "executing"), ("two", "PENDING", "queued"),
                ("stale", "DEGRADED", "unverified"),
            ):
                response = await client.get(f"/forge/tasks/{tid}/status")
                assert response.status_code == 200
                result = response.json()
                assert result["status"] == expected
                assert result["result"]["state"] == "RUNNING"
                assert result["result"]["execution_evidence"]["state"] == evidence
                assert result["result"]["execution_evidence"]["worker_progress_verified"] is False
                assert result["receipt"] is None
            cancelled = tasks_api._running_tasks["cancelled"]
            cancelled.cancel()
            with pytest.raises(asyncio.CancelledError):
                await cancelled
            await asyncio.sleep(0)
            assert "cancelled" not in tasks_api._running_tasks
            assert not entered["cancelled"].is_set()
            gates["one"].set()
            await asyncio.wait_for(entered["two"].wait(), timeout=1)
            q = (await client.get("/tasks/queue")).json()
            assert q["running"] == ["two"] and q["waiting"] == []
            task.state = TaskState.VERIFYING
            assert (await client.get("/forge/tasks/two/status")).json()["status"] == "VERIFYING"
            stale = (await client.get("/forge/tasks/stale/status")).json()
            assert stale["status"] == "DEGRADED"
            assert stale["result"]["state"] == "VERIFYING"
            gates["two"].set()
            await asyncio.gather(*all_tasks, return_exceptions=True)
            await asyncio.sleep(0)
            q = (await client.get("/tasks/queue")).json()
            assert q["running_count"] == q["waiting_count"] == 0
            assert tasks_api._execution_slot_holders == set()
    finally:
        for gate in gates.values():
            gate.set()
        await asyncio.gather(*all_tasks, return_exceptions=True)
