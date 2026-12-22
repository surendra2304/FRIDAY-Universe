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


def test_recall_uses_valid_alias_and_rejects_non_text(client, test_db, monkeypatch):
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    searches = []

    def search(**kwargs):
        searches.append(kwargs["query_text"])
        return []

    monkeypatch.setattr(SearchService, "hybrid_search", search)
    response = client.post("/v1/task/execute", headers=headers, json={
        "action": "recall", "payload": {"query": "  ", "task_query": "  synthetic phrase  "},
    })
    assert response.status_code == 200, response.text
    assert response.json()["receipt"]["verification_evidence"]["recalled_count"] == 0

    response = client.post("/v1/task/execute", headers=headers, json={
        "action": "recall", "payload": {"query": {"id": "not a query"}, "prompt": 42},
    })
    assert response.status_code == 422, response.text
    assert response.json()["receipt"] is None
    assert searches == ["synthetic phrase"]


def test_recall_storage_outage_has_no_receipt_and_next_request_recovers(
    client, test_db, monkeypatch,
):
    from sqlalchemy.exc import OperationalError
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    calls = []

    def search(**kwargs):
        calls.append(kwargs["query_text"])
        if len(calls) == 1:
            raise OperationalError("SYNTHETIC SQL", {"private": "not public"}, RuntimeError("offline"))
        return []

    monkeypatch.setattr(SearchService, "hybrid_search", search)
    request = {"action": "recall", "payload": {"query": "synthetic recall"}}
    failed = client.post("/v1/task/execute", headers=headers, json=request)
    assert failed.status_code == 503, failed.text
    assert failed.json()["status"] == "UNAVAILABLE"
    assert failed.json()["receipt"] is None
    assert "SYNTHETIC SQL" not in failed.text
    assert "not public" not in failed.text

    recovered = client.post("/v1/task/execute", headers=headers, json=request)
    assert recovered.status_code == 200, recovered.text
    assert recovered.json()["receipt"]["verification_evidence"]["recalled_count"] == 0
    assert calls == ["synthetic recall", "synthetic recall"]


def test_store_recovery_does_not_claim_a_new_write_for_a_reused_record(
    client, test_db, monkeypatch,
):
    from types import SimpleNamespace
    from sqlalchemy.exc import OperationalError
    from apps.api.routers import v1_task
    from core.memory.pipeline.write_service import MemoryWriteService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    monkeypatch.setattr(v1_task, "storage_receipt", lambda: {
        "backend": "fixture", "durable": True, "durability": "fixture_durable",
    })
    calls = []
    record = SimpleNamespace(id="canonical-record", owner_agent="forge", scope="private",
                             namespace=SimpleNamespace(path="memora://forge/general"))

    def store(**kwargs):
        calls.append(kwargs["content_text"])
        if len(calls) == 1:
            raise OperationalError("SYNTHETIC SQL", {}, RuntimeError("offline after write"))
        return SimpleNamespace(record=record, is_duplicate=len(calls) == 2)

    monkeypatch.setattr(MemoryWriteService, "execute_pipeline", store)
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    def request(content):
        return client.post("/v1/task/execute", headers=headers, json={
            "action": "store", "payload": {"content": content},
        })

    failed = request("synthetic previously committed memory")
    assert failed.status_code == 503, failed.text
    assert failed.json()["receipt"] is None
    assert "unconfirmed" in failed.json()["error"]
    assert "SYNTHETIC SQL" not in failed.text

    retry = request("synthetic previously committed memory")
    assert retry.status_code == 200, retry.text
    data = retry.json()
    assert data["result"]["memory_id"] == "canonical-record"
    assert data["result"]["duplicate"] is True
    assert data["summary"].startswith("Reused existing memory")
    evidence = data["receipt"]["verification_evidence"]
    assert evidence["durable"] is True
    assert evidence["memory_created"] is False
    assert evidence["durable_write"] is False

    fresh = request("another synthetic memory")
    assert fresh.status_code == 200, fresh.text
    evidence = fresh.json()["receipt"]["verification_evidence"]
    assert evidence["memory_created"] is True
    assert evidence["durable_write"] is True


@pytest.mark.parametrize("action,field", [("recall", "query"), ("store", "content")])
def test_task_invalid_namespace_never_falls_back_to_default_scope(
    client, test_db, monkeypatch, action, field,
):
    from types import SimpleNamespace
    from apps.api.routers import v1_task

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    scopes = []

    def search(**kwargs):
        scopes.append(kwargs["namespace_path"])
        return []

    def write(**kwargs):
        scopes.append(kwargs["target_namespace_path"])
        record = SimpleNamespace(id="synthetic-record", owner_agent="forge", scope="private",
                                 namespace=SimpleNamespace(path=kwargs["target_namespace_path"]))
        return SimpleNamespace(record=record, is_duplicate=False)

    monkeypatch.setattr(v1_task.SearchService, "hybrid_search", search)
    monkeypatch.setattr(v1_task.MemoryWriteService, "execute_pipeline", write)

    def request(namespace):
        return client.post("/v1/task/execute", headers={
            "X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key",
        }, json={
            "action": action,
            "payload": {field: "synthetic memory", "target_namespace_path": namespace},
        })

    for namespace in ("", "  ", False, [], " memora://forge/private "):
        response = request(namespace)
        assert response.status_code == 422, response.text
        assert response.json()["receipt"] is None
    assert scopes == []

    response = request("memora://forge/private")
    assert response.status_code == 200, response.text
    assert scopes == ["memora://forge/private"]
    response = request(None)
    assert response.status_code == 200, response.text
    assert scopes[-1] == (None if action == "recall" else "memora://forge/general")


def test_scoped_recall_withholds_inconsistent_backend_results_and_recovers(client, test_db, monkeypatch):
    from types import SimpleNamespace
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    scope = "memora://forge/fixture"

    def match(path, text):
        return SimpleNamespace(
            record=SimpleNamespace(
                id="fixture", content_text=text, memory_type=SimpleNamespace(value="episodic"),
                namespace=SimpleNamespace(path=path) if path else None,
            ),
            final_score=0.75,
        )

    right = match(scope, "synthetic scoped result")
    outcomes = iter([
        [right, match("memora://forge/other-fixture", "wrong-scope fixture result")],
        [match(None, "unscoped fixture result")],
        [right],
        [],
    ])

    def search(**kwargs):
        assert kwargs["namespace_path"] == scope
        return next(outcomes)

    monkeypatch.setattr(SearchService, "hybrid_search", search)
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    payload = {"action": "recall", "payload": {"query": "synthetic topic", "target_namespace_path": scope}}
    for _ in range(2):
        failed = client.post("/v1/task/execute", headers=headers, json=payload)
        assert failed.status_code == 503, failed.text
        assert failed.json()["result"] == {}
        assert failed.json()["receipt"] is None
        assert "fixture result" not in failed.text

    recovered = client.post("/v1/task/execute", headers=headers, json=payload)
    assert recovered.status_code == 200
    assert recovered.json()["result"]["memories"][0]["content_text"] == "synthetic scoped result"
    assert recovered.json()["receipt"]["verification_evidence"]["namespace_path"] == scope

    empty = client.post("/v1/task/execute", headers=headers, json=payload)
    assert empty.status_code == 200
    assert empty.json()["receipt"]["verification_evidence"]["recalled_count"] == 0
    assert empty.json()["receipt"]["verification_evidence"]["namespace_path"] == scope


def test_store_scope_receipt_matches_storage_result_even_on_replay(client, test_db, monkeypatch):
    from types import SimpleNamespace
    from apps.api.routers import v1_task
    from core.memory.pipeline.write_service import MemoryWriteService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    monkeypatch.setattr(v1_task, "storage_receipt", lambda: {
        "backend": "fixture", "durable": True, "durability": "fixture_durable",
    })
    scope = "memora://forge/fixture"

    def saved(record_id, path, duplicate):
        return SimpleNamespace(
            record=SimpleNamespace(
                id=record_id, owner_agent="forge", scope="private",
                namespace=SimpleNamespace(path=path) if path else None,
            ),
            is_duplicate=duplicate,
        )

    outcomes = iter([
        saved("wrong-scope-id", "memora://forge/other-fixture", True),
        saved("missing-scope-id", None, False),
        saved("", scope, False),
        saved("verified-fixture", scope, True),
    ])

    def store(**kwargs):
        assert kwargs["target_namespace_path"] == scope
        return next(outcomes)

    monkeypatch.setattr(MemoryWriteService, "execute_pipeline", store)
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    body = {"action": "store", "payload": {"content": "synthetic observation", "target_namespace_path": scope}}

    for _ in range(3):
        failed = client.post("/v1/task/execute", headers=headers, json=body)
        assert failed.status_code == 503, failed.text
        assert failed.json()["result"] == {}
        assert failed.json()["receipt"] is None
        assert "unconfirmed" in failed.json()["error"]
        assert "wrong-scope-id" not in failed.text
        assert "other-fixture" not in failed.text

    replay = client.post("/v1/task/execute", headers=headers, json=body)
    assert replay.status_code == 200, replay.text
    assert replay.json()["result"]["memory_id"] == "verified-fixture"
    assert replay.json()["result"]["duplicate"] is True
    assert replay.json()["receipt"]["verification_evidence"]["namespace_path"] == scope


@pytest.mark.parametrize("receipt", [
    None,
    {"backend": "fixture", "durable": True},
    {"backend": "fixture", "durable": "false", "durability": "fixture_durable"},
    {"backend": "fixture", "durable": 1, "durability": "fixture_durable"},
    {"backend": " ", "durable": True, "durability": "fixture_durable"},
])
def test_unusable_storage_metadata_preserves_store_result_without_durability_claim(
    client, test_db, monkeypatch, receipt
):
    from types import SimpleNamespace
    from apps.api.routers import v1_task
    from core.memory.pipeline.write_service import MemoryWriteService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    monkeypatch.setattr(v1_task, "storage_receipt", lambda: receipt)
    scope = "memora://forge/fixture"
    record = SimpleNamespace(
        id="verified-fixture", owner_agent="forge", scope="private",
        namespace=SimpleNamespace(path=scope),
    )
    monkeypatch.setattr(MemoryWriteService, "execute_pipeline", lambda **_: SimpleNamespace(
        record=record, is_duplicate=False,
    ))
    response = client.post("/v1/task/execute", headers={
        "X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key",
    }, json={"action": "store", "payload": {
        "content": "synthetic observation", "target_namespace_path": scope,
    }})
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["result"]["memory_id"] == "verified-fixture"
    evidence = result["receipt"]["verification_evidence"]
    assert evidence["backend"] == evidence["durability"] == "unknown"
    assert evidence["durable"] is False
    assert evidence["durable_write"] is False


def test_invalid_recall_ranking_has_no_partial_receipt_and_retry_can_recover(client, test_db, monkeypatch):
    from types import SimpleNamespace
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    scope = "memora://forge/fixture"

    def match(score):
        return SimpleNamespace(
            record=SimpleNamespace(
                id="fixture", content_text="synthetic only",
                memory_type=SimpleNamespace(value="episodic"),
                namespace=SimpleNamespace(path=scope),
            ),
            final_score=score,
        )

    good = match(0.75)
    replies = iter([
        [good, match(float("nan"))], [good, match(float("inf"))],
        [good, match("0.8")], [good, match(True)], [good, match(10**400)],
        [good, match(-0.1)], [good, match(1.1)], [good],
    ])
    monkeypatch.setattr(SearchService, "hybrid_search", lambda **_: next(replies))
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    payload = {"action": "recall", "payload": {"query": "synthetic topic", "target_namespace_path": scope}}
    for _ in range(7):
        failed = client.post("/v1/task/execute", headers=headers, json=payload)
        assert failed.status_code == 503, failed.text
        assert failed.json()["receipt"] is None
        assert failed.json()["result"] == {}
    recovered = client.post("/v1/task/execute", headers=headers, json=payload)
    assert recovered.status_code == 200, recovered.text
    assert recovered.json()["result"]["memories"][0]["score"] == 0.75
    assert recovered.json()["receipt"]["verification_evidence"]["recalled_count"] == 1


def test_invalid_recall_record_is_not_acknowledged(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    scope = "memora://forge/fixture"
    def row(**changes):
        data = dict(id="synthetic-id", content_text="synthetic body",
                    namespace=Row(path=scope), memory_type=Row(value="episodic"))
        return Row(record=Row(**(data | changes)), final_score=0.75)

    responses = iter([
        [row(), Row(final_score=0.7)],
        [row(), row(content_text=None)],
        [row(), row(id=" ")],
        [row(), row(memory_type=None)],
        [row()],
    ])
    monkeypatch.setattr(SearchService, "hybrid_search", lambda **_: next(responses))
    request = {"action": "recall", "payload": {"query": "synthetic", "target_namespace_path": scope}}
    for _ in range(4):
        result = client.post("/v1/task/execute", json=request, headers=headers)
        assert result.status_code == 503
        assert result.json()["receipt"] is None
        assert result.json()["result"] == {}
    recovered = client.post("/v1/task/execute", json=request, headers=headers)
    assert recovered.status_code == 200
    assert recovered.json()["receipt"]["verification_evidence"]["recalled_count"] == 1


def test_retry_counts_identical_recall_records_once_and_rejects_conflicts(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    scope = "memora://forge/fixture"

    def row(record_id="fixture", content="synthetic only", score=0.75):
        return Row(
            record=Row(id=record_id, content_text=content, namespace=Row(path=scope),
                       memory_type=Row(value="episodic")),
            final_score=score,
        )

    responses = iter([
        [row(), row(content="different synthetic text")],
        [row(), row(score=0.25)],
        [row(), row(), row(record_id="second-fixture", score=0.62)],
    ])
    monkeypatch.setattr(SearchService, "hybrid_search", lambda **_: next(responses))
    request = {"action": "recall", "payload": {"query": "synthetic", "target_namespace_path": scope}}
    for _ in range(2):
        failed = client.post("/v1/task/execute", json=request, headers=headers)
        assert failed.status_code == 503
        assert failed.json()["receipt"] is None
        assert failed.json()["result"] == {}
    recovered = client.post("/v1/task/execute", json=request, headers=headers)
    assert recovered.status_code == 200
    body = recovered.json()
    assert [memory["id"] for memory in body["result"]["memories"]] == ["fixture", "second-fixture"]
    assert body["result"]["count"] == body["receipt"]["verification_evidence"]["recalled_count"] == 2


def test_absent_recall_batch_is_not_a_verified_empty_result(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    scope = "memora://forge/fixture"
    valid = Row(record=Row(id="fixture", content_text="synthetic only", namespace=Row(path=scope),
                           memory_type=Row(value="episodic")), final_score=0.75)
    batches = iter([None, {}, "", 7, [], [valid]])
    monkeypatch.setattr(SearchService, "hybrid_search", lambda **_: next(batches))
    request = {"action": "recall", "payload": {"query": "synthetic", "target_namespace_path": scope}}
    for _ in range(4):
        failed = client.post("/v1/task/execute", json=request, headers=headers)
        assert failed.status_code == 503
        assert failed.json()["receipt"] is None and failed.json()["result"] == {}
    empty = client.post("/v1/task/execute", json=request, headers=headers)
    assert empty.status_code == 200
    assert empty.json()["receipt"]["verification_evidence"]["recalled_count"] == 0
    recovered = client.post("/v1/task/execute", json=request, headers=headers)
    assert recovered.status_code == 200
    assert recovered.json()["result"]["memories"][0]["id"] == "fixture"


def test_store_requires_verified_duplicate_marker_and_record_id(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.pipeline.write_service import MemoryWriteService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    scope = "memora://forge/fixture"

    def saved(marker, record_id="fixture"):
        result = Row(record=Row(id=record_id, owner_agent="forge", scope="private",
                                namespace=Row(path=scope)))
        if marker != "missing":
            result.is_duplicate = marker
        return result

    outcomes = iter([
        saved("missing"), saved("false"), saved(None), saved(0),
        saved(False, True), saved(False, ["fixture"]),
        saved(False), saved(True),
    ])
    monkeypatch.setattr(MemoryWriteService, "execute_pipeline", lambda **_: next(outcomes))
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    request = {"action": "store", "payload": {
        "content": "synthetic observation", "target_namespace_path": scope,
    }}
    for _ in range(6):
        failed = client.post("/v1/task/execute", headers=headers, json=request)
        assert failed.status_code == 503, failed.text
        assert failed.json()["receipt"] is None and failed.json()["result"] == {}
    for marker in (False, True):
        recovered = client.post("/v1/task/execute", headers=headers, json=request)
        assert recovered.status_code == 200, recovered.text
        body = recovered.json()
        assert body["result"]["duplicate"] is marker
        assert body["receipt"]["verification_evidence"]["memory_created"] is (not marker)


def test_broad_recall_requires_a_verifiable_namespace_for_each_match(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    scope = "memora://forge/fixture"

    def match(path, record_id="fixture"):
        return Row(record=Row(id=record_id, content_text="synthetic only",
                              namespace=Row(path=path), memory_type=Row(value="episodic")),
                   final_score=0.75)

    good = match(scope)
    bad_paths = (None, "", "  ", [], " " + scope)
    other = "memora://forge/another-fixture"
    batches = iter([[good, match(path, "bad")] for path in bad_paths]
                   + [[good, match(other, "second-fixture")], []])
    monkeypatch.setattr(SearchService, "hybrid_search", lambda **_: next(batches))
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    request = {"action": "recall", "payload": {"query": "synthetic"}}
    for _ in bad_paths:
        failed = client.post("/v1/task/execute", json=request, headers=headers)
        assert failed.status_code == 503
        assert failed.json()["receipt"] is None and failed.json()["result"] == {}
    recovered = client.post("/v1/task/execute", json=request, headers=headers)
    assert recovered.status_code == 200
    body = recovered.json()
    assert body["receipt"]["verification_evidence"]["recalled_count"] == 2
    assert [row["namespace_path"] for row in body["result"]["memories"]] == [scope, other]
    empty = client.post("/v1/task/execute", json=request, headers=headers)
    assert empty.status_code == 200
    assert empty.json()["receipt"]["verification_evidence"]["recalled_count"] == 0


def test_store_requires_owner_and_scope_provenance(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.pipeline.write_service import MemoryWriteService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    scope = "memora://forge/fixture"
    def saved(owner, access):
        record = Row(id="fixture", owner_agent=owner, namespace=Row(path=scope))
        if access != "missing":
            record.scope = access
        return Row(record=record, is_duplicate=False)

    outcomes = iter([saved(None, "private"), saved(" ", "private"), saved([], "private"),
                     saved("forge", "missing"), saved("forge", None), saved("forge", True),
                     saved("forge", "private")])
    monkeypatch.setattr(MemoryWriteService, "execute_pipeline", lambda **_: next(outcomes))
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    request = {"action": "store", "payload": {
        "content": "synthetic observation", "target_namespace_path": scope,
    }}
    for _ in range(6):
        failed = client.post("/v1/task/execute", headers=headers, json=request)
        assert failed.status_code == 503, failed.text
        assert failed.json()["receipt"] is None and failed.json()["result"] == {}
    recovered = client.post("/v1/task/execute", headers=headers, json=request)
    assert recovered.status_code == 200, recovered.text
    assert recovered.json()["result"]["owner_agent"] == "forge"
    assert recovered.json()["result"]["scope"] == "private"


def test_recall_withholds_excess_distinct_results_and_recovers(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    scope = "memora://forge/fixture"

    def row(record_id):
        return Row(record=Row(id=record_id, content_text="synthetic only",
                              namespace=Row(path=scope), memory_type=Row(value="episodic")),
                   final_score=0.75)

    batches = iter([[row("first"), row("second")], [row("first"), row("first")], [row("first")]])
    def search(**kwargs):
        assert kwargs["limit"] == 1
        return next(batches)

    monkeypatch.setattr(SearchService, "hybrid_search", search)
    request = {"action": "recall", "payload": {"query": "synthetic", "limit": 1,
                                                     "target_namespace_path": scope}}
    failed = client.post("/v1/task/execute", json=request, headers=headers)
    assert failed.status_code == 503
    assert failed.json()["receipt"] is None
    assert failed.json()["result"] == {}
    for _ in range(2):
        recovered = client.post("/v1/task/execute", json=request, headers=headers)
        assert recovered.status_code == 200
        body = recovered.json()
        assert [m["id"] for m in body["result"]["memories"]] == ["first"]
        assert body["result"]["count"] == body["receipt"]["verification_evidence"]["recalled_count"] == 1


def test_invalid_recall_limits_do_not_broaden_search(client, test_db, monkeypatch):
    from types import SimpleNamespace as Row
    from core.memory.search_service import SearchService

    monkeypatch.delenv("MEMORA_ALLOW_ANONYMOUS_DEV", raising=False)
    monkeypatch.setenv("FORGE_API_KEY", "task-receipt-test-key")
    IdentityService.register_agent(test_db, "forge")
    scope = "memora://forge/fixture"
    calls = []
    def search(**kwargs):
        calls.append(kwargs["limit"])
        return []
    monkeypatch.setattr(SearchService, "hybrid_search", search)
    headers = {"X-Agent-Name": "forge", "X-API-Key": "task-receipt-test-key"}
    request = {"query": "synthetic", "target_namespace_path": scope}
    for limit in (False, True, 0, -1, 101, 0.5, "1", "", {}, [], None):
        response = client.post("/v1/task/execute", headers=headers,
                               json={"action": "recall", "payload": {**request, "limit": limit}})
        assert response.status_code == 422, response.text
        assert response.json()["receipt"] is None and response.json()["result"] == {}
        assert not calls
    for payload, expected in ((request, 5), ({**request, "limit": 1}, 1), ({**request, "limit": 100}, 100)):
        response = client.post("/v1/task/execute", headers=headers,
                               json={"action": "recall", "payload": payload})
        assert response.status_code == 200, response.text
        assert calls[-1] == expected
        assert response.json()["receipt"]["verification_evidence"]["recalled_count"] == 0
