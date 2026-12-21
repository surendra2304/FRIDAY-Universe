"""Write receipts must name the real storage backend and the record scope."""
from __future__ import annotations

from core.identity.service import IdentityService
from storage.relational import session as relational_session


def _mesh(test_db, monkeypatch):
    monkeypatch.setenv("FRIDAY_API_KEY", "receipt-friday-key")
    monkeypatch.setenv("FORGE_API_KEY", "receipt-forge-key")
    monkeypatch.setenv("MEMORA_API_KEY", "receipt-memora-key")
    for name in ("friday", "forge", "memora"):
        IdentityService.register_agent(test_db, name)
    return {
        name: {"X-Agent-Name": name, "X-API-Key": f"receipt-{name}-key"}
        for name in ("friday", "forge", "memora")
    }


def _sqlite_receipt(monkeypatch):
    monkeypatch.setattr(relational_session, "_active_storage_backend", "sqlite")
    monkeypatch.setattr(relational_session, "_active_storage_durable", False)


def test_memory_write_receipt_names_backend_scope_and_owner(client, test_db, monkeypatch):
    headers = _mesh(test_db, monkeypatch)
    _sqlite_receipt(monkeypatch)

    private = client.post(
        "/v1/memories",
        headers=headers["friday"],
        json={
            "content_text": "receipt private marker one",
            "memory_type": "episodic",
            "target_namespace_path": "memora://friday/private",
            "scope": "PRIVATE",
            "idempotency_key": "receipt-private-1",
        },
    )
    assert private.status_code == 201, private.text
    body = private.json()
    assert body["storage_backend"] == "sqlite"
    assert body["scope"] == "PRIVATE"
    assert body["owner_agent"] == "friday"
    assert body["shared_with"] == []

    shared = client.post(
        "/v1/memories",
        headers=headers["friday"],
        json={
            "content_text": "receipt shared marker one",
            "memory_type": "episodic",
            "target_namespace_path": "memora://friday/private",
            "scope": "SHARED",
            "shared_with": ["forge"],
            "idempotency_key": "receipt-shared-1",
        },
    )
    assert shared.status_code == 201, shared.text
    shared_body = shared.json()
    assert shared_body["storage_backend"] == "sqlite"
    assert shared_body["scope"] == "SHARED"
    assert shared_body["owner_agent"] == "friday"
    assert shared_body["shared_with"] == ["forge"]

    universal = client.post(
        "/v1/memories",
        headers=headers["memora"],
        json={
            "content_text": "receipt universal marker one",
            "memory_type": "episodic",
            "scope": "UNIVERSAL",
            "idempotency_key": "receipt-universal-1",
        },
    )
    assert universal.status_code == 201, universal.text
    universal_body = universal.json()
    assert universal_body["storage_backend"] == "sqlite"
    assert universal_body["scope"] == "UNIVERSAL"
    assert universal_body["owner_agent"] == "memora"


def test_interaction_receipt_names_backend_and_scope_per_record(client, test_db, monkeypatch):
    headers = _mesh(test_db, monkeypatch)
    _sqlite_receipt(monkeypatch)

    response = client.post(
        "/v1/memories/record-interaction",
        headers=headers["friday"],
        json={
            "user_text": "receipt interaction marker remember that blue kettle is on the shelf",
            "agent_text": "noted",
            "event_type": "stage3_receipt",
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["storage_backend"] == "sqlite"
    assert body["scope"] == "PRIVATE"
    assert body["owner_agent"] == "friday"
    assert body["receipts"]
    for receipt in body["receipts"]:
        assert receipt["storage_backend"] == "sqlite"
        assert receipt["scope"] == "PRIVATE"
        assert receipt["owner_agent"] == "friday"


def test_experience_and_outcome_receipts_name_backend_and_scope(client, test_db, monkeypatch):
    headers = _mesh(test_db, monkeypatch)
    _sqlite_receipt(monkeypatch)

    experience = client.post(
        "/v1/memories/learn-experience",
        headers=headers["forge"],
        json={
            "agent_id": "forge",
            "namespace_path": "memora://forge/private",
            "outcomes": [
                {
                    "task_name": "receipt experience marker one",
                    "status": "failure",
                    "domain": "stage3",
                    "error_log": "receipt experience timeout",
                }
            ],
        },
    )
    assert experience.status_code == 201, experience.text
    exp = experience.json()
    assert exp["storage_backend"] == "sqlite"
    assert exp["scope"] == "PRIVATE"
    assert exp["owner_agent"] == "forge"

    outcome = client.post(
        "/v1/memories/learn-outcome",
        headers=headers["forge"],
        json={
            "agent_name": "forge",
            "task_name": "receipt outcome marker one",
            "status": "failure",
            "error_log": "receipt outcome timeout",
        },
    )
    assert outcome.status_code == 201, outcome.text
    out = outcome.json()
    assert out["storage_backend"] == "sqlite"
    assert out["scope"] == "PRIVATE"
    assert out["owner_agent"] == "forge"


def test_task_store_receipt_names_backend_and_scope(client, test_db, monkeypatch):
    headers = _mesh(test_db, monkeypatch)
    _sqlite_receipt(monkeypatch)

    response = client.post(
        "/v1/task/execute",
        headers=headers["forge"],
        json={
            "action": "store",
            "payload": {
                "content": "receipt task marker one",
                "target_namespace_path": "memora://forge/private",
            },
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["result"]["scope"] == "PRIVATE"
    assert body["result"]["owner_agent"] == "forge"
    evidence = body["receipt"]["verification_evidence"]
    assert evidence["backend"] == "sqlite"
    assert evidence["scope"] == "PRIVATE"
    assert evidence["owner_agent"] == "forge"
