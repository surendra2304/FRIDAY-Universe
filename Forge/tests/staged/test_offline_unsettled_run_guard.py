"""UTP-041: unfinished or stopped builds must not enter final repair."""
from unittest.mock import AsyncMock, Mock

import pytest

from app.core.config import Settings
from app.core.orchestrator import OrchestratorCore
from app.core.workspace import WorkspaceManager
from app.memory.models import TaskEntity, TaskGraph, TaskNode, TaskState
from app.memory.sqlite_test_backend import SQLiteTestDatabase
from app.memory.state_store import StateStore


@pytest.mark.asyncio
@pytest.mark.parametrize("state,iterations", [
    (TaskState.CANCELLED, 20),
    (TaskState.BLOCKED, 20),
    (TaskState.RUNNING, 20),
    (TaskState.READY, 0),
    (TaskState.PENDING, 0),
    (TaskState.VERIFYING, 0),
])
async def test_unsettled_task_never_runs_final_repair(tmp_path, state, iterations):
    db_path = tmp_path / "guard.sqlite"
    store = StateStore(SQLiteTestDatabase(db_path))
    task = TaskEntity(goal="owned fixture", workspace_path=str(tmp_path), state=state)
    await store.create_task(task)
    graph = TaskGraph(project_id=task.id, goal=task.goal)
    graph.add_node(TaskNode(id="build", title="build", status=TaskState.RUNNING))
    graph.add_node(TaskNode(id="verify", title="verify"))
    graph.add_edge("build", "verify")
    await store.save_task_graph(graph)
    fresh = StateStore(SQLiteTestDatabase(db_path))
    settings = Settings(base_dir=tmp_path)
    registry = Mock()
    orch = OrchestratorCore(store=fresh, wm=WorkspaceManager(settings=settings),
                            registry=registry)
    orch._module_completeness = AsyncMock()
    orch._verify_and_repair = AsyncMock()
    orch.apply_final_verdict = AsyncMock(return_value=None)

    result = await orch.run_task(task.id, max_iterations=iterations)

    assert result.state == state
    reopened = StateStore(SQLiteTestDatabase(db_path))
    assert (await reopened.get_task(task.id)).state == state
    saved = await reopened.get_latest_task_graph_for_project(task.id)
    assert saved.nodes["build"].status == TaskState.RUNNING
    assert saved.nodes["verify"].status == TaskState.PENDING
    assert not registry.mock_calls
    orch._module_completeness.assert_not_awaited()
    orch._verify_and_repair.assert_not_awaited()
    orch.apply_final_verdict.assert_not_awaited()
    assert not any(e.event_type == "task.completed"
                   for e in await reopened.get_audit_trail(task.id))


@pytest.mark.asyncio
@pytest.mark.parametrize("state", [TaskState.COMPLETED, TaskState.FAILED])
async def test_settled_task_retains_final_verification(tmp_path, state):
    store = StateStore(SQLiteTestDatabase(tmp_path / "settled.sqlite"))
    task = TaskEntity(goal="owned fixture", workspace_path=str(tmp_path), state=state)
    await store.create_task(task)
    settings = Settings(base_dir=tmp_path)
    orch = OrchestratorCore(store=store, wm=WorkspaceManager(settings=settings))
    orch.step_task = AsyncMock(return_value=(task, []))
    orch._module_completeness = AsyncMock(return_value=None)
    report = object()
    orch._verify_and_repair = AsyncMock(return_value=report)
    orch.apply_final_verdict = AsyncMock(return_value=task)
    result = await orch.run_task(task.id)
    assert result.state == state
    orch._module_completeness.assert_awaited_once()
    orch._verify_and_repair.assert_awaited_once_with(task.id)
    orch.apply_final_verdict.assert_awaited_once_with(task.id, report)


@pytest.mark.asyncio
async def test_deleted_task_at_guard_never_runs_final_repair(tmp_path):
    """UTP-041 residual: deletion between loop and guard fails closed."""
    store = StateStore(SQLiteTestDatabase(tmp_path / "deleted.sqlite"))
    task = TaskEntity(goal="owned fixture", workspace_path=str(tmp_path),
                      state=TaskState.COMPLETED)
    await store.create_task(task)
    settings = Settings(base_dir=tmp_path)
    orch = OrchestratorCore(store=store, wm=WorkspaceManager(settings=settings))
    orch.step_task = AsyncMock(return_value=(task, []))
    orch._module_completeness = AsyncMock()
    orch._verify_and_repair = AsyncMock()
    orch.apply_final_verdict = AsyncMock()
    orch.store.get_task = AsyncMock(side_effect=[task, None])
    with pytest.raises(ValueError, match="not found"):
        await orch.run_task(task.id)
    orch._module_completeness.assert_not_awaited()
    orch._verify_and_repair.assert_not_awaited()
    orch.apply_final_verdict.assert_not_awaited()


@pytest.mark.asyncio
async def test_guard_reread_error_skips_final_repair(tmp_path):
    """UTP-041 residual: transient re-read error must not repair stale state."""
    store = StateStore(SQLiteTestDatabase(tmp_path / "reread.sqlite"))
    task = TaskEntity(goal="owned fixture", workspace_path=str(tmp_path),
                      state=TaskState.COMPLETED)
    await store.create_task(task)
    settings = Settings(base_dir=tmp_path)
    orch = OrchestratorCore(store=store, wm=WorkspaceManager(settings=settings))
    orch.step_task = AsyncMock(return_value=(task, []))
    orch._module_completeness = AsyncMock()
    orch._verify_and_repair = AsyncMock()
    orch.apply_final_verdict = AsyncMock()
    orch.store.get_task = AsyncMock(side_effect=[task, RuntimeError("db down")])
    result = await orch.run_task(task.id)
    assert result.state == TaskState.COMPLETED
    orch._module_completeness.assert_not_awaited()
    orch._verify_and_repair.assert_not_awaited()
    orch.apply_final_verdict.assert_not_awaited()
