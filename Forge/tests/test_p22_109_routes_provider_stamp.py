"""TASK-P22-109: FRG-009 provider stamp on the routes.py task-detail twin.

Slice 1 (TASK-P22-379) wired the provider stamp into ``app.api.tasks``'
``GET /tasks/{id}``, the delegate status poll, and the completion webhook;
slice 2 (TASK-P22-401) added the task list view. ``app.api.routes`` carries
a second ``GET /tasks/{task_id}`` handler returning the same
``TaskDetailResponse`` — mounted bare and under ``/api/v1``, where it
shadows the ``app.api.tasks`` handler by registration order (see the
TASK-REL-019 note on the twin ``POST /tasks``). That twin never populated
``provider_stamp``, so a degraded (mock/fallback) build looked clean on
this read. These tests pin the stamp on the twin: reported for a degraded
build, ``None`` for a clean build. Fake stores only; no DB.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest


def _stamp_task():
    from app.memory.models import TaskEntity, TaskMode, TaskState

    return TaskEntity(
        id="task_stamp",
        goal="Build a converter",
        workspace_path="/tmp/forge-test-workspace",
        mode=TaskMode.AUTONOMOUS,
        state=TaskState.COMPLETED,
        progress_percentage=100,
    )


def _degraded_event(provider="mock/direct"):
    from app.memory.models import AuditEvent

    return AuditEvent(
        task_id="task_stamp",
        event_type="task.provider_degraded",
        payload={
            "provider": provider,
            "providers": [provider],
            "generation_degraded": True,
        },
    )


def _clean_graph():
    from app.memory.models import TaskGraph, TaskNode, TaskState

    node = TaskNode(
        id="n_clean",
        title="Run tests",
        status=TaskState.COMPLETED,
        result={"status": "success"},
    )
    return TaskGraph(
        id="graph_task_stamp",
        project_id="task_stamp",
        goal="Build a converter",
        nodes={"n_clean": node},
    )


def _patch_workspace(monkeypatch):
    from app.api import routes

    monkeypatch.setattr(
        routes.workspace_manager,
        "get_workspace_paths",
        lambda _: SimpleNamespace(to_dict=lambda: {}),
    )


@pytest.mark.asyncio
async def test_routes_task_detail_reports_provider_stamp(monkeypatch):
    from app.api import routes

    _patch_workspace(monkeypatch)
    store = SimpleNamespace(
        get_task=AsyncMock(return_value=_stamp_task()),
        list_checkpoints=AsyncMock(return_value=[]),
        get_audit_trail=AsyncMock(return_value=[_degraded_event()]),
        get_latest_task_graph_for_project=AsyncMock(return_value=None),
    )
    detail = await routes.get_task("task_stamp", store=store)
    assert detail.provider_stamp == {
        "provider": "mock/direct",
        "providers": ["mock/direct"],
        "generation_degraded": True,
    }


@pytest.mark.asyncio
async def test_routes_task_detail_reports_no_stamp_for_clean_build(monkeypatch):
    from app.api import routes

    _patch_workspace(monkeypatch)
    store = SimpleNamespace(
        get_task=AsyncMock(return_value=_stamp_task()),
        list_checkpoints=AsyncMock(return_value=[]),
        get_audit_trail=AsyncMock(return_value=[]),
        get_latest_task_graph_for_project=AsyncMock(return_value=_clean_graph()),
    )
    detail = await routes.get_task("task_stamp", store=store)
    assert detail.provider_stamp is None
