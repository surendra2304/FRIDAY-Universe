"""Mounted Universal Task quota preflight parity with non-reserving admission."""

from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.inference_runtime.quotas import TenantQuotaManager
from app.main import app
from app.providers.unified_manager import UnifiedExecutionResponse


@pytest.mark.parametrize("case,expected", [
    ("strict_minimum", False),
    ("context_heavy", False),
    ("burst_tokens", True),
    ("burst_requests", True),
    ("aggregate_tokens", False),
    ("aggregate_requests", False),
    ("expired", True),
    ("unknown", True),
])
def test_task_preflight_uses_same_nonreserving_quota_decision(auth, monkeypatch, case, expected):
    from types import SimpleNamespace
    from app.api import universal_task_routes as routes
    from app.inference_runtime import quotas as quota_module

    clock = [100.0]
    monkeypatch.setattr(quota_module, "time", SimpleNamespace(time=lambda: clock[0]))
    manager = TenantQuotaManager(default_rpm=2, default_tpm=100)
    agent = "fixture_quota_actor"
    payload = {"prompt": "Summarize fixture"}
    if case == "strict_minimum":
        manager.configure(agent, rpm=2, tpm=75)
    elif case == "context_heavy":
        manager.configure(agent, rpm=2, tpm=125)
        payload["context"] = {"fixture": "x" * 600}
    elif case == "burst_tokens":
        manager.configure(agent, rpm=2, tpm=75, allow_burst=True)
    elif case == "burst_requests":
        manager.configure(agent, rpm=1, tpm=10000, allow_burst=True)
        manager.admit(agent, estimated_tokens=100)
    elif case == "aggregate_tokens":
        for name in quota_module.DEFAULT_AGENT_QUOTAS:
            manager.configure(name, rpm=10, tpm=100)
            manager.admit(name, estimated_tokens=100)
        manager.configure(agent, rpm=2, tpm=75, allow_burst=True)
    elif case == "aggregate_requests":
        for name in quota_module.DEFAULT_AGENT_QUOTAS:
            manager.configure(name, rpm=1, tpm=10000)
            manager.admit(name, estimated_tokens=100)
        manager.configure(agent, rpm=1, tpm=10000, allow_burst=True)
        manager.admit(agent, estimated_tokens=100)
    elif case == "expired":
        manager.configure(agent, rpm=1, tpm=100)
        manager.admit(agent, estimated_tokens=100)
        clock[0] += 60.0

    monkeypatch.setattr(routes, "agent_quota_manager", manager)
    monkeypatch.setattr(routes.outcome_learning_engine, "record_outcome", lambda *a, **k: None)
    fake = AsyncMock(return_value=UnifiedExecutionResponse(
        content="synthetic answer", model_used="fixture-model", provider_used="fixture-provider",
        agent_role="system_architect", latency_ms=1, timestamp=1,
    ))
    monkeypatch.setattr(routes.unified_provider_manager, "execute", fake)

    def snapshot():
        return {k: (q.requests, q.tokens, q.window_start) for k, q in manager._q.items()}
    before = snapshot()
    body = {"source_agent": agent, "action": "reason", "payload": payload}
    client = TestClient(app)
    for _ in range(2):
        validated = client.post("/v1/task/validate", json=body, headers=auth)
        assert validated.status_code == 200
        report = validated.json()
        assert report["estimated_tokens"] == max(100, len(str(payload)) // 4)
        assert report["quota_available"] is expected
        assert report["quota_reserved"] is False
        assert report["valid"] is expected
        assert snapshot() == before
        assert fake.await_count == 0

    executed = client.post("/v1/task/execute", json=body, headers=auth)
    assert executed.status_code == (200 if expected else 429)
    assert fake.await_count == (1 if expected else 0)
    if expected:
        assert executed.json()["status"] == "SUCCESS"


def test_task_preflight_does_not_reserve_capacity_against_later_admission(auth, monkeypatch):
    from app.api import universal_task_routes as routes

    manager = TenantQuotaManager()
    manager.configure("fixture_quota_race", rpm=1, tpm=100)
    monkeypatch.setattr(routes, "agent_quota_manager", manager)
    monkeypatch.setattr(routes.outcome_learning_engine, "record_outcome", lambda *a, **k: None)
    fake = AsyncMock(return_value=UnifiedExecutionResponse(
        content="synthetic answer", model_used="fixture-model", provider_used="fixture-provider",
        agent_role="system_architect", latency_ms=1, timestamp=1,
    ))
    monkeypatch.setattr(routes.unified_provider_manager, "execute", fake)
    body = {"source_agent": "fixture_quota_race", "payload": {"prompt": "Summarize fixture"}}
    client = TestClient(app)
    for _ in range(2):
        report = client.post("/v1/task/validate", json=body, headers=auth).json()
        assert report["quota_available"] is True and report["quota_reserved"] is False
    assert manager.get_status("fixture_quota_race")["tokens_used"] == 0
    assert client.post("/v1/task/execute", json=body, headers=auth).status_code == 200
    assert client.post("/v1/task/execute", json=body, headers=auth).status_code == 429
    report = client.post("/v1/task/validate", json=body, headers=auth).json()
    assert report["quota_available"] is False and report["quota_reserved"] is False
    assert fake.await_count == 1
