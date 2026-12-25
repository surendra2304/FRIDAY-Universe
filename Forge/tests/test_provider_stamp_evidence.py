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


def test_metadata_only_stored_summary_uses_established_service_auth(monkeypatch):
    """Real route with fixture store only; no task execution or database."""
    from datetime import datetime, timedelta, timezone
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.api import tasks
    from app.config.production import production_settings
    from app.memory.models import TaskState

    key = "forge-fixture-service-authorization-only-123"
    generic = "friday-fixture-shared-authorization-only-456"
    monkeypatch.setattr(production_settings, "forge_api_key", key)
    monkeypatch.setattr(production_settings, "friday_api_key", generic)
    monkeypatch.setattr(production_settings, "api_key_required", False)
    now = datetime.now(timezone.utc)

    class MetadataOnlyTask:
        def __init__(self, ident, state, updated, archived=False):
            self.id, self.state, self.updated_at = ident, state, updated
            self.metadata = {"archived": archived}
        @property
        def goal(self):
            raise AssertionError("metadata-only route read a private goal")
        @property
        def progress_percentage(self):
            raise AssertionError("metadata-only route read stale progress")

    store = _store(events=[SimpleNamespace(event_type="task.provider_degraded",
                                          payload={"providers": ["ghp_fixture-secret-like-value-only"]})])
    store.list_tasks = AsyncMock(return_value=[
        MetadataOnlyTask("archived", TaskState.COMPLETED, now, True),
        MetadataOnlyTask("finished", TaskState.COMPLETED, now),
        MetadataOnlyTask("waiting", TaskState.RUNNING, now.replace(tzinfo=None)),
        MetadataOnlyTask("future", TaskState.RUNNING, now+timedelta(hours=1)),
    ])
    app = FastAPI()
    app.include_router(tasks.tasks_router, prefix="/api/v1")
    store_calls = []
    def get_store():
        store_calls.append(True)
        return store
    app.dependency_overrides[tasks.get_state_store] = get_store
    client = TestClient(app)
    path = "/api/v1/tasks/stored-summary"
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"X-API-Key":generic}).status_code == 403
    assert client.get(path, headers={"Authorization":"Bearer wrong-fixture"}).status_code == 403
    assert not store_calls
    monkeypatch.setattr(production_settings, "forge_api_key", "")
    assert client.get(path, headers={"X-API-Key":generic}).status_code == 503
    monkeypatch.setattr(production_settings, "forge_api_key", generic)
    assert client.get(path, headers={"X-API-Key":generic}).status_code == 503
    assert not store_calls
    monkeypatch.setattr(production_settings, "forge_api_key", key)

    response = client.get(path, headers={"Authorization":"Bearer "+key})
    assert response.status_code == 200
    payload = response.json()
    assert payload["evidence_scope"] == "bounded_stored_task_lifecycle"
    assert payload["source"] == "stored_task_records"
    assert payload["complete_inventory"] is payload["live_execution_verified"] is False
    assert payload["limit"] == 5 and len(payload["records"]) == 3
    first, second, third = payload["records"]
    assert first["id"] == "finished" and first["provider_degradation_status"] == "recorded"
    assert first["timestamp_status"] == "recorded" and first["updated_at"].endswith("+00:00")
    assert all(row["timestamp_status"] == "unverified" and row["updated_at"] is None for row in (second,third))
    assert all(row["provider_degradation_status"] == "not_applicable" for row in (second,third))
    assert all(set(row) == {"id","state","archived","updated_at","timestamp_status","provider_degradation_status"}
               for row in payload["records"])
    assert "ghp_" not in response.text and "goal" not in response.text and "progress_percentage" not in response.text
    store.list_tasks.assert_awaited_once_with(state=None, limit=55, since_timestamp=None)
    assert client.get(path, params={"limit":6}, headers={"X-API-Key":key}).status_code == 422
    assert store.list_tasks.await_count == 1
    assert client.post(path, headers={"X-API-Key":key}).status_code == 405


def test_metadata_only_stored_summary_unavailable_store_is_not_empty_success(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.api import tasks
    from app.config.production import production_settings

    key = "forge-fixture-service-authorization-only-123"
    monkeypatch.setattr(production_settings, "forge_api_key", key)
    monkeypatch.setattr(production_settings, "friday_api_key", None)
    store = SimpleNamespace(list_tasks=AsyncMock(side_effect=RuntimeError("private fixture exception")))
    app = FastAPI()
    app.include_router(tasks.tasks_router, prefix="/api/v1")
    app.dependency_overrides[tasks.get_state_store] = lambda: store
    response = TestClient(app).get("/api/v1/tasks/stored-summary", headers={"X-API-Key":key})
    assert response.status_code == 503
    assert "private fixture" not in response.text
