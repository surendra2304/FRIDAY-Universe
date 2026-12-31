"""Supervised Forge execution must not verify or publish unfinished builds."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from app.api import tasks as tasks_api
from app.memory.models import TaskEntity, TaskMode, TaskState
from app.memory.sqlite_test_backend import SQLiteTestDatabase
from app.memory.state_store import StateStore


@pytest.mark.asyncio
@pytest.mark.parametrize("state,mode", [
    (TaskState.READY, TaskMode.PLAN_ONLY),
    (TaskState.RUNNING, TaskMode.AUTONOMOUS),
    (TaskState.BLOCKED, TaskMode.AUTONOMOUS),
    (TaskState.CANCELLED, TaskMode.AUTONOMOUS),
])
async def test_supervisor_respects_non_success_state(tmp_path, monkeypatch, state, mode):
    db = SQLiteTestDatabase(tmp_path / "supervised.sqlite")
    store = StateStore(db)
    task = TaskEntity(goal="owned fixture", workspace_path=str(tmp_path),
                      state=state, mode=mode)
    await store.create_task(task)
    orch = SimpleNamespace(run_task=AsyncMock(return_value=task),
                           apply_final_verdict=AsyncMock(return_value=task))
    verifier = SimpleNamespace(verify_task=AsyncMock(return_value=object()),
                               generate_manifest=Mock(return_value=SimpleNamespace(all_passed=True)))
    tracker = SimpleNamespace(complete_task=AsyncMock())
    webhook = SimpleNamespace(dispatch_event=AsyncMock())
    memora = Mock()
    monkeypatch.setattr(tasks_api, "StateStore", lambda db: store)
    monkeypatch.setattr(tasks_api, "OrchestratorCore", lambda store: orch)
    monkeypatch.setattr(tasks_api, "verification_engine", verifier)
    monkeypatch.setattr(tasks_api, "ProgressTracker",
                        SimpleNamespace(get_tracker=lambda tid: tracker))
    monkeypatch.setattr(tasks_api, "webhook_dispatcher", webhook)
    monkeypatch.setattr(tasks_api, "get_memora_client", memora)
    monkeypatch.setattr(tasks_api, "get_provider_stamp", AsyncMock(return_value=None))

    await tasks_api._run_task_body(task.id, "https://example.invalid/noop",
                                   require_sentinel=True, memora_goal="owned fixture")

    verifier.verify_task.assert_not_awaited()
    verifier.generate_manifest.assert_not_called()
    orch.apply_final_verdict.assert_not_awaited()
    memora.assert_not_called()
    assert (await StateStore(SQLiteTestDatabase(tmp_path / "supervised.sqlite")).get_task(task.id)).state == state
    if state == TaskState.CANCELLED:
        tracker.complete_task.assert_awaited_once_with(success=False)
        webhook.dispatch_event.assert_awaited_once()
        assert webhook.dispatch_event.call_args.kwargs["data"]["state"] == "CANCELLED"
    else:
        tracker.complete_task.assert_not_awaited()
        webhook.dispatch_event.assert_not_awaited()


@pytest.mark.asyncio
async def test_cancelled_webhook_event_is_not_reported_as_failed(tmp_path, monkeypatch):
    """UTP-041 regression: a cancelled build's webhook must say cancelled."""
    db = SQLiteTestDatabase(tmp_path / "cancelled.sqlite")
    store = StateStore(db)
    task = TaskEntity(goal="owned fixture", workspace_path=str(tmp_path),
                      state=TaskState.CANCELLED, mode=TaskMode.AUTONOMOUS)
    await store.create_task(task)
    orch = SimpleNamespace(run_task=AsyncMock(return_value=task),
                           apply_final_verdict=AsyncMock(return_value=task))
    verifier = SimpleNamespace(verify_task=AsyncMock(return_value=object()),
                               generate_manifest=Mock(return_value=SimpleNamespace(all_passed=True)))
    tracker = SimpleNamespace(complete_task=AsyncMock())
    webhook = SimpleNamespace(dispatch_event=AsyncMock())
    monkeypatch.setattr(tasks_api, "StateStore", lambda db: store)
    monkeypatch.setattr(tasks_api, "OrchestratorCore", lambda store: orch)
    monkeypatch.setattr(tasks_api, "verification_engine", verifier)
    monkeypatch.setattr(tasks_api, "ProgressTracker",
                        SimpleNamespace(get_tracker=lambda tid: tracker))
    monkeypatch.setattr(tasks_api, "webhook_dispatcher", webhook)
    monkeypatch.setattr(tasks_api, "get_memora_client", Mock())
    monkeypatch.setattr(tasks_api, "get_provider_stamp", AsyncMock(return_value=None))

    await tasks_api._run_task_body(task.id, "https://example.invalid/noop",
                                   require_sentinel=True, memora_goal="owned fixture")

    verifier.verify_task.assert_not_awaited()
    webhook.dispatch_event.assert_awaited_once()
    assert webhook.dispatch_event.call_args.kwargs["event"] == "task_cancelled"
    assert webhook.dispatch_event.call_args.kwargs["data"]["state"] == "CANCELLED"
