"""Application-mounted synthetic owner write/recall/correction/forget chain.

No production tenant, credentials, provider calls, or external stores.
This fixture intentionally verifies retained audit/tombstone effects instead
of calling a successful content erasure a complete transaction rollback.
"""
import importlib
from collections import Counter

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.orm import sessionmaker

from apps.api.routers.v1_memories import router
from core.identity.service import IdentityService
from storage.relational.models import DeletionTombstone, EventLog, MemoryRecord
from storage.relational import session as relational_session

lane = importlib.import_module("core.memory.owner_lexical_search")
OWNER = {"X-Agent-Name": "friday", "X-API-Key": "isolated-lifecycle-friday-fixture"}
OTHER = {"X-Agent-Name": "intelx", "X-API-Key": "isolated-lifecycle-intelx-fixture"}
CORTEX = {"X-Agent-Name": "cortex", "X-API-Key": "isolated-lifecycle-cortex-fixture"}
URL = "/v1/memories"
QUERY = "zephyr harbor cabinet"


def test_actual_owner_write_recall_supersede_forget_chain(test_db, monkeypatch):
    monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV", "0")
    monkeypatch.setenv("MEMORA_EMBEDDING_MODE", "hashing")
    monkeypatch.setenv("FRIDAY_API_KEY", OWNER["X-API-Key"])
    monkeypatch.setenv("INTELX_API_KEY", OTHER["X-API-Key"])
    monkeypatch.setenv("CORTEX_API_KEY", CORTEX["X-API-Key"])
    monkeypatch.setenv("MEMORA_MASTER_KEY", "")
    monkeypatch.setenv("MEMORA_DELEGATIONS", "")
    monkeypatch.setattr(relational_session, "_active_storage_backend", "sqlite")
    monkeypatch.setattr(relational_session, "_active_storage_durable", False)
    IdentityService.register_agent(test_db, "friday", role="supervisor")
    IdentityService.register_agent(test_db, "intelx")
    IdentityService.register_agent(test_db, "cortex")
    monkeypatch.setattr(lane, "SessionLocal", sessionmaker(bind=test_db.get_bind()))
    monkeypatch.setattr(lane, "_pending", None)

    application = FastAPI()
    application.include_router(router)
    def get_fixture_db():
        yield test_db
    application.dependency_overrides[relational_session.get_db] = get_fixture_db
    statements = []
    @event.listens_for(test_db.get_bind(), "before_cursor_execute")
    def observe(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement.lstrip().split(None, 1)[0].upper())

    def recall(c, headers):
        statements.clear()
        response = c.get(URL + "/owner-search", headers=headers, params={"q": QUERY})
        assert response.status_code == 200, response.text
        assert set(statements) <= {"SELECT"}, statements
        return response.json()

    def write(c, text, token, confidence, headers=OWNER, namespace="memora://friday/private", *, quarantined=False):
        r = c.post(URL, headers=headers, json={
            "content_text": text, "source": "synthetic_lifecycle_fixture",
            "user_id": "fixture_user", "workspace_id": "fixture_workspace",
            "memory_type": "episodic", "target_namespace_path": namespace,
            "scope": "PRIVATE", "confidence": confidence, "idempotency_key": token,
            "allow_duplicates": True,
        })
        assert r.status_code == 201, r.text
        d = r.json()
        assert d["tenant_id"] == "default"
        assert d["scope"] == "PRIVATE"
        assert d["owner_agent"] == headers["X-Agent-Name"]
        assert d["storage_backend"] == "sqlite" and d["storage_durable"] is False
        assert d["lifecycle_state"] == "active"
        assert bool(d["provenance"].get("is_tainted")) is quarantined
        assert bool(d["provenance"].get("quarantine")) is quarantined
        if quarantined:
            assert d["provenance"]["taint"] == "untrusted_web_fact"
            assert d["provenance"]["trust_level"] == "candidate"
        return d["id"]

    with TestClient(application) as c:
        denied = c.post(URL, json={"content_text": "synthetic denied write"})
        assert denied.status_code in (401, 403)
        old = write(c, "Synthetic zephyr harbor cabinet setting is amber.",
                    "fixture-lifecycle-original", .70)
        # The writer intentionally quarantines all authenticated external
        # IntelX/Cortex observations regardless of caller-supplied source label.
        # A 201 is a persistence receipt, not authorization to replay tainted
        # text as owner-visible memory. Both rows must exist but be withheld.
        foreign = write(c, "Synthetic zephyr harbor cabinet belongs to separate actor.",
                        "fixture-lifecycle-foreign", .90, OTHER, "memora://intelx/private", quarantined=True)
        cortex = write(c, "Synthetic zephyr harbor cabinet external cortex observation.",
                       "fixture-lifecycle-cortex", .90, CORTEX, "memora://cortex/private", quarantined=True)
        assert [x["id"] for x in recall(c, OWNER)] == [old]
        assert recall(c, OTHER) == []
        assert recall(c, CORTEX) == []
        # Unauthorized cross-actor and delegated owner recall/forget never expose
        # or delete the owner's synthetic row.
        delegated = c.get(URL + "/owner-search", headers={**OTHER, "X-On-Behalf-Of": "friday"},
                          params={"q": QUERY})
        assert delegated.status_code == 403
        cortex_delegated = c.get(URL + "/owner-search", headers={**CORTEX, "X-On-Behalf-Of":"friday"}, params={"q":QUERY})
        assert cortex_delegated.status_code == 403
        forbidden = c.post(f"{URL}/{old}/forget", headers=OTHER)
        assert forbidden.status_code in (403, 404)
        assert [x["id"] for x in recall(c, OWNER)] == [old]

        new = write(c, "Synthetic zephyr harbor cabinet setting is cobalt.",
                    "fixture-lifecycle-corrected", .99)
        assert new != old
        response = c.post(f"{URL}/{old}/supersede", headers=OWNER,
                          json={"new_memory_id": new, "reason": "synthetic owner correction"})
        assert response.status_code == 200, response.text
        correction = response.json()
        assert correction["winner_id"] == new and correction["superseded_id"] == old
        after = recall(c, OWNER)
        assert [x["id"] for x in after] == [new]
        assert "cobalt" in after[0]["content_text"] and "amber" not in after[0]["content_text"]

        for memory_id in (old, new):
            response = c.post(f"{URL}/{memory_id}/forget", headers=OWNER)
            assert response.status_code == 200, response.text
            result = response.json()
            assert result["status"] == "hard_deleted"
            assert result["deletion_converged"] is True and result["erasure_verified"] is True
            assert all(result["verification"]["stores"].get(k) is True
                       for k in ("relational", "vector", "graph", "cache"))
        assert recall(c, OWNER) == []
        assert recall(c, OTHER) == []
        assert recall(c, CORTEX) == []

    test_db.expire_all()
    assert test_db.query(MemoryRecord).filter(MemoryRecord.id.in_([old, new])).count() == 0
    for memory_id, actor in ((foreign, "intelx"), (cortex, "cortex")):
        persisted = test_db.query(MemoryRecord).filter(MemoryRecord.id == memory_id).one()
        assert persisted.owner_agent == actor
        assert persisted.provenance["is_tainted"] is True
        assert persisted.provenance["quarantine"] is True
    # Hard-erase receipts prove absence from the content stores, not a void
    # transaction: durable synthetic audit tombstones and event records remain.
    assert test_db.query(DeletionTombstone).filter(DeletionTombstone.memory_id.in_([old, new])).count() >= 2
    assert test_db.query(EventLog).count() > 0
