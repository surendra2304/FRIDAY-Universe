from __future__ import annotations

import pytest

from core.identity.service import IdentityService
from storage.relational import session as relational_session


def test_task_store_receipt_reports_active_non_durable_sqlite_backend(
    client, test_db, monkeypatch
):
    """A local test write must never be reported as a durable Oracle write."""
    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    # Patch the canonical storage state read by storage_receipt(), not the
    # router's imported function name. This exercises the actual provider
    # boundary used by every module that imports the function.
    monkeypatch.setattr(relational_session, "_active_storage_backend", "sqlite")
    monkeypatch.setattr(relational_session, "_active_storage_durable", False)
    IdentityService.register_agent(test_db, "forge")

    response = client.post(
        "/v1/task/execute",
        headers={
            "X-Agent-Name": "forge",
            "X-API-Key": "task-receipt-test-key",
        },
        json={
            "action": "store",
            "payload": {
                "content": "synthetic task receipt storage-backend probe",
                "target_namespace_path": "memora://forge/private",
            },
        },
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "SUCCESS", body
    evidence = body["receipt"]["verification_evidence"]
    assert evidence["backend"] == "sqlite"
    assert evidence["durable"] is False
    assert evidence["durability"] == "process_local"
    assert evidence["durable_write"] is False

@pytest.mark.parametrize("payload", [
    {},
    {"memory_type": "observation"},
    {"content": "  \n\t", "memory_type": "observation"},
    {"content": {"event": "metadata, not a memory"}},
])
def test_task_store_without_text_does_not_issue_a_receipt(
    client, test_db, monkeypatch, payload
):
    """An empty or metadata-only retry must not create a synthetic memory."""
    from core.memory.pipeline.write_service import MemoryWriteService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    writes = []

    def unexpected_write(**kwargs):
        writes.append(kwargs)
        pytest.fail("invalid store reached the write pipeline")

    monkeypatch.setattr(MemoryWriteService, "execute_pipeline", unexpected_write)
    response = client.post(
        "/v1/task/execute",
        headers={"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"},
        json={"action": "store", "payload": payload},
    )
    assert response.status_code == 422, response.text
    assert response.json()["status"] == "ERROR"
    assert response.json()["receipt"] is None
    assert not writes


def test_task_store_uses_non_blank_text_alias(client, test_db, monkeypatch):
    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    response = client.post(
        "/v1/task/execute",
        headers={"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"},
        json={"action": "store", "payload": {"content": " ", "text": "synthetic fallback alias"}},
    )
    assert response.status_code == 200, response.text
    assert response.json()["receipt"]["verification_evidence"]["memory_id"]
