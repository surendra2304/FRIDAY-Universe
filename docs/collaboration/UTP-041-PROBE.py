"""UTP-041 probe: unsettled/cancelled/deleted guard scenarios (mocks).

Run from repo root with Forge on sys.path:
  PYTHONPATH=Forge:. python docs/collaboration/UTP-041-PROBE.py
Expected: no verification/tracker/webhook for unsettled, deleted or
re-read-error cases; settled COMPLETED control settles normally.
"""
import asyncio, sys
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
sys.path.insert(0, 'Forge'); sys.path.insert(0, '.')
from app.api import tasks as tasks_api
from app.memory.models import TaskEntity, TaskState


def setup(state, get_task):
    task = TaskEntity(goal='g', workspace_path='/tmp'); task.state = state
    store = Mock()
    store.get_task = get_task
    store.update_task_state = AsyncMock()
    orch = SimpleNamespace(run_task=AsyncMock(return_value=task),
                           apply_final_verdict=AsyncMock(return_value=task))
    verifier = SimpleNamespace(
        verify_task=AsyncMock(return_value=object()),
        generate_manifest=Mock(return_value=SimpleNamespace(all_passed=True, total_stages=1)))
    tracker = SimpleNamespace(complete_task=AsyncMock())
    webhook = SimpleNamespace(dispatch_event=AsyncMock())
    tasks_api.StateStore = lambda db: store
    tasks_api.OrchestratorCore = lambda store: orch
    tasks_api.verification_engine = verifier
    tasks_api.ProgressTracker = SimpleNamespace(get_tracker=lambda tid: tracker)
    tasks_api.webhook_dispatcher = webhook
    tasks_api.get_memora_client = Mock(return_value=SimpleNamespace(
        a_record_interaction=AsyncMock()))
    tasks_api.get_provider_stamp = AsyncMock(return_value=None)
    tasks_api.workspace_manager = SimpleNamespace(get_workspace_paths=lambda tid: None)
    return task, store, verifier, tracker, webhook


async def case(name, state, get_task_factory):
    task, store, verifier, tracker, webhook = setup(state, None)
    store.get_task = get_task_factory(task)
    await tasks_api._run_task_body(task.id, 'https://example.invalid/noop',
                                   require_sentinel=True, memora_goal='g')
    print(name, '| verify', verifier.verify_task.await_count,
          '| tracker', tracker.complete_task.await_count,
          '| webhook', webhook.dispatch_event.await_count,
          '| mark_failed', store.update_task_state.await_count)


async def main():
    await case('blocked', TaskState.BLOCKED, lambda t: AsyncMock(return_value=t))
    await case('pending', TaskState.PENDING, lambda t: AsyncMock(return_value=t))
    await case('verifying', TaskState.VERIFYING, lambda t: AsyncMock(return_value=t))
    await case('deleted-stale-completed', TaskState.COMPLETED,
               lambda t: AsyncMock(return_value=None))
    await case('deleted-stale-cancelled', TaskState.CANCELLED,
               lambda t: AsyncMock(return_value=None))
    await case('reread-error-blocked', TaskState.BLOCKED,
               lambda t: AsyncMock(side_effect=RuntimeError('db down')))
    await case('completed-control', TaskState.COMPLETED,
               lambda t: AsyncMock(return_value=t))
    await case('failed-control', TaskState.FAILED,
               lambda t: AsyncMock(return_value=t))

asyncio.run(main())
