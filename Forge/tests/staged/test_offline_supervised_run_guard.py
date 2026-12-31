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
    (TaskState.PENDING, TaskMode.AUTONOMOUS),
    (TaskState.VERIFYING, TaskMode.AUTONOMOUS),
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


def _setup(tmp_path, monkeypatch, state):
    db_path = tmp_path / "supervised2.sqlite"
    store = StateStore(SQLiteTestDatabase(db_path))
    task = TaskEntity(goal="owned fixture", workspace_path=str(tmp_path),
                      state=state, mode=TaskMode.AUTONOMOUS)
    orch = SimpleNamespace(run_task=AsyncMock(return_value=task),
                           apply_final_verdict=AsyncMock(return_value=task))
    verifier = SimpleNamespace(
        verify_task=AsyncMock(return_value=object()),
        generate_manifest=Mock(return_value=SimpleNamespace(
            all_passed=True, total_stages=1)))
    tracker = SimpleNamespace(complete_task=AsyncMock())
    webhook = SimpleNamespace(dispatch_event=AsyncMock())
    memora_client = SimpleNamespace(a_record_interaction=AsyncMock())
    memora = Mock(return_value=memora_client)
    monkeypatch.setattr(tasks_api, "StateStore", lambda db: store)
    monkeypatch.setattr(tasks_api, "OrchestratorCore", lambda store: orch)
    monkeypatch.setattr(tasks_api, "verification_engine", verifier)
    monkeypatch.setattr(tasks_api, "ProgressTracker",
                        SimpleNamespace(get_tracker=lambda tid: tracker))
    monkeypatch.setattr(tasks_api, "webhook_dispatcher", webhook)
    monkeypatch.setattr(tasks_api, "get_memora_client", memora)
    monkeypatch.setattr(tasks_api, "get_provider_stamp", AsyncMock(return_value=None))
    monkeypatch.setattr(tasks_api, "workspace_manager",
                        SimpleNamespace(get_workspace_paths=lambda tid: None))
    return db_path, store, task, orch, verifier, tracker, webhook, memora, memora_client


@pytest.mark.asyncio
@pytest.mark.parametrize("state", [TaskState.COMPLETED, TaskState.CANCELLED])
async def test_deleted_task_stale_snapshot_never_settles(tmp_path, monkeypatch, state):
    """UTP-041 residual: `or final` fallback settled deleted tasks."""
    db_path, store, task, orch, verifier, tracker, webhook, memora, _ = _setup(
        tmp_path, monkeypatch, state)
    await store.create_task(task)
    store.get_task = AsyncMock(return_value=None)
    await tasks_api._run_task_body(task.id, "https://example.invalid/noop",
                                   require_sentinel=True, memora_goal="owned fixture")
    verifier.verify_task.assert_not_awaited()
    orch.apply_final_verdict.assert_not_awaited()
    memora.assert_not_called()
    tracker.complete_task.assert_not_awaited()
    webhook.dispatch_event.assert_not_awaited()


@pytest.mark.asyncio
async def test_reread_error_leaves_paused_task_untouched(tmp_path, monkeypatch):
    """UTP-041 residual: transient re-read error converted BLOCKED to FAILED."""
    db_path, store, task, orch, verifier, tracker, webhook, memora, _ = _setup(
        tmp_path, monkeypatch, TaskState.BLOCKED)
    await store.create_task(task)
    store.get_task = AsyncMock(side_effect=RuntimeError("db down"))
    store.update_task_state = AsyncMock()
    await tasks_api._run_task_body(task.id, "https://example.invalid/noop",
                                   require_sentinel=True, memora_goal="owned fixture")
    verifier.verify_task.assert_not_awaited()
    tracker.complete_task.assert_not_awaited()
    webhook.dispatch_event.assert_not_awaited()
    store.update_task_state.assert_not_awaited()
    reopened = StateStore(SQLiteTestDatabase(db_path))
    assert (await reopened.get_task(task.id)).state == TaskState.BLOCKED


@pytest.mark.asyncio
async def test_deleted_before_tracker_settlement_never_settles(tmp_path, monkeypatch):
    """Second re-read: deletion during verification stops tracker/webhook."""
    db_path, store, task, orch, verifier, tracker, webhook, memora, _ = _setup(
        tmp_path, monkeypatch, TaskState.COMPLETED)
    await store.create_task(task)
    store.get_task = AsyncMock(side_effect=[task, task, None])
    await tasks_api._run_task_body(task.id, "https://example.invalid/noop",
                                   require_sentinel=True)
    verifier.verify_task.assert_awaited_once()
    tracker.complete_task.assert_not_awaited()
    webhook.dispatch_event.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("state,success,event", [
    (TaskState.COMPLETED, True, "task_completed"),
    (TaskState.FAILED, False, "task_failed"),
])
async def test_settled_task_retains_supervised_settlement(
        tmp_path, monkeypatch, state, success, event):
    """API COMPLETED/FAILED controls: battery, tracker, webhook still run."""
    db_path, store, task, orch, verifier, tracker, webhook, memora, client = _setup(
        tmp_path, monkeypatch, state)
    await store.create_task(task)
    await tasks_api._run_task_body(task.id, "https://example.invalid/noop",
                                   require_sentinel=True, memora_goal="owned fixture")
    verifier.verify_task.assert_awaited_once_with(task.id)
    orch.apply_final_verdict.assert_awaited_once()
    if state == TaskState.COMPLETED:
        memora.assert_called_once_with()
        client.a_record_interaction.assert_awaited_once()
    else:
        memora.assert_not_called()
    tracker.complete_task.assert_awaited_once_with(success=success)
    webhook.dispatch_event.assert_awaited_once()
    assert webhook.dispatch_event.call_args.kwargs["event"] == event
    assert webhook.dispatch_event.call_args.kwargs["data"]["state"] == state.value


@pytest.mark.asyncio
@pytest.mark.parametrize("state", [TaskState.BLOCKED, TaskState.CANCELLED])
async def test_execution_error_preserves_stopped_task(tmp_path, monkeypatch, state):
    """Raising around a stop must not overwrite BLOCKED/CANCELLED with FAILED."""
    db_path, store, task, orch, verifier, tracker, webhook, memora, _ = _setup(
        tmp_path, monkeypatch, state)
    await store.create_task(task)
    orch.run_task = AsyncMock(side_effect=RuntimeError("boom"))
    await tasks_api._run_task_body(task.id, "https://example.invalid/noop")
    reopened = StateStore(SQLiteTestDatabase(db_path))
    assert (await reopened.get_task(task.id)).state == state
    webhook.dispatch_event.assert_not_awaited()


@pytest.mark.asyncio
async def test_execution_error_running_task_still_fails(tmp_path, monkeypatch):
    """Control: genuine failure of a RUNNING task still settles FAILED."""
    db_path, store, task, orch, verifier, tracker, webhook, memora, _ = _setup(
        tmp_path, monkeypatch, TaskState.RUNNING)
    await store.create_task(task)
    orch.run_task = AsyncMock(side_effect=RuntimeError("boom"))
    await tasks_api._run_task_body(task.id, "https://example.invalid/noop")
    reopened = StateStore(SQLiteTestDatabase(db_path))
    assert (await reopened.get_task(task.id)).state == TaskState.FAILED
    webhook.dispatch_event.assert_awaited_once()
    assert webhook.dispatch_event.call_args.kwargs["event"] == "task_failed"
