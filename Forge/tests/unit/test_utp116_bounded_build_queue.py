"""UTP-116: queue a bounded build without blocking the request path.

Pass criteria: the fast path returns acceptance with a stable task id
before final task completion; exactly one worker starts; pending
status does not say completed; the terminal result comes from the
matching worker.

The bounded queue already exists in app.api.tasks (semaphore-bounded
supervised runners + duplicate-submission guard + /queue status);
these tests pin its semantics so a regression cannot silently
unbound it, double-start a worker, or report queued work as done.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from app.api import tasks as tasks_api
from app.api.schemas import TaskCreateRequest
from app.memory.models import TaskMode, TaskState


@pytest.fixture(autouse=True)
def _clean_registry(monkeypatch):
    monkeypatch.setattr(tasks_api, "_running_tasks", {})
    monkeypatch.setattr(tasks_api, "_executing_tasks", set())
    yield
    for task in list(tasks_api._running_tasks.values()):
        task.cancel()


@pytest.mark.asyncio
async def test_bounded_queue_one_worker_waiting_not_completed_terminal_matches(monkeypatch):
    """With one execution slot, a second build queues (not runs, not
    completed), a duplicate submission starts no second worker, and
    each terminal result is recorded against its own task id."""
    monkeypatch.setattr(tasks_api, "_execution_slots", asyncio.Semaphore(1))
    monkeypatch.setattr(tasks_api, "MAX_CONCURRENT_TASKS", 1)

    started: list[str] = []
    terminal: list[str] = []
    release_first = asyncio.Event()

    async def fake_body(task_id, webhook_url, require_sentinel=False, memora_goal=None):
        started.append(task_id)
        if task_id == "task_utp116_a":
            await release_first.wait()
        terminal.append(task_id)

    monkeypatch.setattr(tasks_api, "_run_task_body", fake_body)

    # Fast path: scheduling returns immediately, before any completion,
    # and the ids in the registry are the stable acceptance ids.
    tasks_api._schedule_execution("task_utp116_a")
    tasks_api._schedule_execution("task_utp116_a")  # duplicate: no 2nd worker
    tasks_api._schedule_execution("task_utp116_b")
    assert set(tasks_api._running_tasks) == {"task_utp116_a", "task_utp116_b"}
    assert terminal == []

    await asyncio.sleep(0.05)
    # Exactly one worker body has started; the other build is queued.
    assert started == ["task_utp116_a"]
    queue = await tasks_api.execution_queue_status()
    assert queue["max_concurrent"] == 1
    assert queue["running"] == ["task_utp116_a"]
    assert queue["waiting"] == ["task_utp116_b"]
    assert queue["running_count"] == 1
    assert queue["waiting_count"] == 1
    # Pending/queued work is not reported completed.
    assert terminal == []
    assert not tasks_api._running_tasks["task_utp116_b"].done()

    release_first.set()
    await asyncio.wait_for(
        asyncio.gather(*list(tasks_api._running_tasks.values())), timeout=5
    )
    # Terminal results arrive from the matching workers, in queue order.
    assert started == ["task_utp116_a", "task_utp116_b"]
    assert terminal == ["task_utp116_a", "task_utp116_b"]
    queue = await tasks_api.execution_queue_status()
    assert queue["running"] == []
    assert queue["waiting"] == []


@pytest.mark.asyncio
async def test_create_task_acceptance_before_completion_pending_not_completed(monkeypatch):
    """POST /api/tasks acceptance carries the stable id and a
    non-completed state, and schedules exactly one background worker
    instead of running the build on the request path."""
    scheduled: list[str] = []
    monkeypatch.setattr(
        tasks_api,
        "_schedule_execution",
        lambda task_id, url=None, require_sentinel=False, memora_goal=None: scheduled.append(task_id),
    )
    monkeypatch.setattr(
        tasks_api,
        "detect_project_type",
        lambda goal, requirements: SimpleNamespace(
            category=SimpleNamespace(value="default")
        ),
    )
    monkeypatch.setattr(
        tasks_api.ProgressTracker,
        "get_or_create",
        staticmethod(lambda task_id, project_type=None: None),
    )
    monkeypatch.setattr(tasks_api.ws_manager, "broadcast_global", AsyncMock())

    now = datetime.now(UTC)
    task = SimpleNamespace(
        id="task_utp116_accept",
        goal="Build a bounded queue proof",
        requirements=[],
        mode=TaskMode.AUTONOMOUS,
        workspace_path="/tmp/utp116",
        max_budget=10.0,
        budget_consumed=0.0,
        state=TaskState.READY,
        progress_percentage=0,
        error_message=None,
        metadata={},
        created_at=now,
        updated_at=now,
    )
    orchestrator = SimpleNamespace(
        intake_and_plan=AsyncMock(return_value=(task, SimpleNamespace(stages=[]))),
        run_task=AsyncMock(side_effect=AssertionError("build must not run on request path")),
    )
    store = SimpleNamespace(save_task=AsyncMock())

    response = await tasks_api.create_task(
        TaskCreateRequest(goal="Build a bounded queue proof"),
        orchestrator=orchestrator,
        store=store,
    )

    assert response.id == "task_utp116_accept"  # stable acceptance id
    assert response.state == TaskState.READY  # pending, not completed
    assert response.state != TaskState.COMPLETED
    assert scheduled == ["task_utp116_accept"]  # exactly one worker queued
    orchestrator.run_task.assert_not_called()
