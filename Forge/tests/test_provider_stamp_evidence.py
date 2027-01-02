"""Forge provider provenance must not present unreadable evidence as clean."""

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.api.provider_stamp import get_provider_stamp

UNKNOWN = {
    "provider": None, "providers": [],
    "generation_degraded": None, "verification_status": "unavailable",
}
DEGRADED = {
    "provider": "mock/direct", "providers": ["mock/direct"],
    "generation_degraded": True,
}


def _graph(result):
    return SimpleNamespace(nodes={"node": SimpleNamespace(result=result)})


def _store(events=None, graph=None, *, audit_error=False, graph_error=False):
    return SimpleNamespace(
        get_audit_trail=AsyncMock(side_effect=OSError("audit unavailable")
                                  if audit_error else None, return_value=events),
        get_latest_task_graph_for_project=AsyncMock(side_effect=OSError("graph unavailable")
                                                   if graph_error else None, return_value=graph),
    )


@pytest.mark.asyncio
async def test_audit_failure_still_reports_observed_degraded_graph():
    store = _store(graph=_graph({"generation_degraded": True, "provider": "mock/direct"}),
                   audit_error=True)
    assert await get_provider_stamp(store, "fixture") == DEGRADED
    store.get_latest_task_graph_for_project.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize("store_factory", [
    lambda: _store(graph=_graph({"status": "success"}), audit_error=True),
    lambda: _store(events=[], graph_error=True),
    lambda: _store(events=[], graph=None),
    lambda: _store(events=[], graph=_graph(None)),
    lambda: _store(events=[], graph=_graph({"generation_degraded": "false"})),
    lambda: _store(events=[SimpleNamespace(payload={})], graph=_graph({"status": "success"})),
])
async def test_unavailable_provenance_is_not_a_clean_build(store_factory):
    assert await get_provider_stamp(store_factory(), "fixture") == UNKNOWN


@pytest.mark.asyncio
async def test_completed_clean_evidence_retains_legacy_none():
    store = _store(events=[], graph=_graph({"status": "success"}))
    assert await get_provider_stamp(store, "fixture") is None


@pytest.mark.asyncio
async def test_positive_degraded_event_retains_verified_label():
    store = _store(events=[SimpleNamespace(event_type="task.provider_degraded",
                                          payload={"providers": ["mock/direct"]})],
                   graph_error=True)
    assert await get_provider_stamp(store, "fixture") == DEGRADED


@pytest.mark.asyncio
@pytest.mark.parametrize("payload", [None, {"providers": [None, 123]}, {"provider": ""}])
async def test_degraded_event_without_provider_discloses_unknown_label(payload):
    store = _store(events=[SimpleNamespace(event_type="task.provider_degraded", payload=payload)])
    assert await get_provider_stamp(store, "fixture") == {
        "provider": "unknown", "providers": ["unknown"], "generation_degraded": True,
    }


@pytest.mark.asyncio
async def test_completed_task_list_preserves_unknown_stamp():
    from datetime import datetime, timezone
    from app.api.tasks import list_tasks
    from app.memory.models import TaskState

    now = datetime.now(timezone.utc)
    task = SimpleNamespace(
        id="fixture", goal="Synthetic review fixture", requirements=[],
        state=TaskState.COMPLETED, progress_percentage=100,
        metadata={"project_type": "default"}, created_at=now, updated_at=now,
    )
    store = _store(audit_error=True, graph_error=True)
    store.list_tasks = AsyncMock(return_value=[task])
    summaries = await list_tasks(
        status=None, limit=1, since_timestamp=None, include_archived=False, store=store,
    )
    assert len(summaries) == 1
    assert summaries[0].provider_stamp == UNKNOWN


@pytest.mark.asyncio
@pytest.mark.parametrize("result", [
    {}, {"generation_degraded": None},
    {"generation_degraded": None, "status": "success"},
    {"provider": "real/unknown"}, {"generation_degraded": False},
    {"status": "running"},
])
async def test_incomplete_graph_results_never_prove_clean(result):
    assert await get_provider_stamp(_store(events=[], graph=_graph(result)), "fixture") == UNKNOWN


@pytest.mark.asyncio
@pytest.mark.parametrize("status,result,expected", [
    ("COMPLETED", {"artifact": "verified"}, None),
    ("COMPLETED", {"generation_degraded": False}, None),
    ("RUNNING", {"status": "success"}, UNKNOWN),
    ("COMPLETED", {"status": "failed"}, UNKNOWN),
    ("COMPLETED", {}, UNKNOWN),
    ("COMPLETED", {"generation_degraded": None}, UNKNOWN),
])
async def test_native_node_status_distinguishes_terminal_evidence(status, result, expected):
    node = SimpleNamespace(status=status, result=result)
    graph = SimpleNamespace(nodes={"node": node})
    assert await get_provider_stamp(_store(events=[], graph=graph), "fixture") == expected
