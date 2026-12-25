"""Partial interaction receipts must not claim a fully recorded turn."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from apps.api.routers import v1_memories as routes


def _stored(memory_id):
    return SimpleNamespace(record=SimpleNamespace(
        id=memory_id, owner_agent="friday", scope="PRIVATE"
    ))


@pytest.mark.parametrize(
    "fact_outcome,turn_outcome,http_status,receipt_status,count,episodic",
    [
        (_stored("fact"), _stored("turn"), 201, "success", 2, True),
        (_stored("fact"), RuntimeError("synthetic write failure"), 207, "partial_failure", 1, False),
        (routes.PermissionDeniedError("synthetic denied"), _stored("turn"), 207, "partial_failure", 1, True),
        (RuntimeError("synthetic"), RuntimeError("synthetic"), 400, "NothingRecorded", 0, False),
        (routes.PoisonMemoryViolation("synthetic", ["fixture"]), _stored("turn"), 207, "partial_security_rejection", 1, True),
        (_stored("fact"), routes.SecretDetectedSecurityViolation(["fixture"]), 207, "partial_security_rejection", 1, False),
        (routes.SecretDetectedSecurityViolation(["fixture"]), routes.PoisonMemoryViolation("synthetic", ["fixture"]), 422, "SecurityPolicyViolation", 0, False),
    ],
)
def test_partial_receipt_on_mounted_interaction_route(
    monkeypatch, fact_outcome, turn_outcome, http_status, receipt_status, count, episodic
):
    fact = SimpleNamespace(
        normalized_fact="synthetic preference", category="preference",
        entities=[], raw_statement="synthetic", confidence=1.0, importance=0.5,
        to_dict=lambda: {"category": "preference"},
    )
    monkeypatch.setattr(routes.PreferenceExtractor, "extract_facts", lambda _: [fact])
    write = Mock(side_effect=[fact_outcome, turn_outcome])
    monkeypatch.setattr(routes.MemoryWriteService, "execute_pipeline", write)
    monkeypatch.setattr(routes, "storage_receipt", lambda: {
        "backend": "fixture", "durable": False, "durability": "synthetic"
    })

    # Actual route, synthetic auth and session; the write service above is
    # mocked. Do not initialize the application or a database.
    app = FastAPI()
    app.include_router(routes.router)
    app.dependency_overrides[routes.authenticate_agent] = lambda: "friday"
    app.dependency_overrides[routes.get_actor_header] = lambda: "friday"
    app.dependency_overrides[routes.get_purpose_header] = lambda: None
    app.dependency_overrides[routes.get_db] = lambda: object()
    monkeypatch.setattr(routes, "resolve_agent_selector", lambda *_: "friday")
    with TestClient(app) as client:
        response = client.post(
            "/v1/memories/record-interaction", headers={"X-Agent-Name": "friday"},
            json={"user_text": "synthetic fact", "agent_text": "synthetic answer"},
        )
    assert response.status_code == http_status
    assert write.call_count == 2
    body = response.json()
    if http_status >= 400:
        assert body["detail"]["error"] == receipt_status
        return
    assert body["status"] == receipt_status
    assert body["recorded_count"] == count
    assert body["episodic_recorded"] is episodic
    assert len(body["receipts"]) == count
    assert all(row["owner_agent"] == "friday" and row["scope"] == "PRIVATE"
               for row in body["receipts"])
    assert body["storage_durable"] is False
    if receipt_status == "partial_failure":
        assert body["skipped"] and not body["security_rejections"]
    if receipt_status == "partial_security_rejection":
        assert body["security_rejections"]
