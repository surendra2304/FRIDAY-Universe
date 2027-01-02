"""UTP-024 — deletion propagates to recall, including after restart.

Disposable owner/guest scopes, synthetic marker only. A memory is primed
in relational + vector + warmed cache + graph, recalled by the owner
(query and hybrid search), never readable by the guest, forgotten by the
owner, and then must be absent from every recall path — including after
a restart (new engine/session on the same file). A lagging replica leg
(vector delete failing) must report pending and never expose the value.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.cache.memory_cache import memory_cache
from core.identity.service import IdentityService
from core.memory.schemas import MemoryQuery
from core.memory.search_service import SearchService
from core.memory.service import MemoryNotFoundError, MemoryService
from storage.relational.base import Base
from storage.relational.models import (
    DeletionTombstone, LifecycleState, MemoryRecord, MemoryRelationship,
    MemoryType,
)
from storage.vector.qdrant_adapter import vector_adapter

MARKER = "UTP024-SYNTHETIC-VALUE-7f3a"
OWNER = "utp024-owner"
GUEST = "utp024-guest"


def _actors(db):
    owner = IdentityService.register_agent(db, OWNER, role="supervisor")
    IdentityService.register_agent(db, GUEST, role="agent")
    ns = IdentityService.resolve_namespace(
        db, f"memora://{OWNER}/private", owner_agent_id=owner.id)
    return owner, ns


def _plant(db, owner, ns, mid, content):
    rec = MemoryRecord(
        id=mid, namespace_id=ns.id, owner_id=owner.id,
        memory_type=MemoryType.EPISODIC, content_text=content,
        lifecycle_state=LifecycleState.ACTIVE)
    db.add(rec)
    db.commit()
    vector_adapter.upsert_embedding(mid, [0.1, 0.2, 0.3], tenant_id="default")
    memory_cache.set("default", mid, {"content_text": content})
    return rec


def _recall(db, actor, text=MARKER):
    rows = MemoryService.query_memories(
        db, MemoryQuery(query_text=text, limit=20), actor_name=actor)
    return [r.id for r in rows]


def _hybrid(db, actor, text=MARKER):
    rows = SearchService.hybrid_search(
        db=db, query_text=text, actor_name=actor,
        tenant_id="default", limit=20)
    return [r.record.id for r in rows]


def test_deletion_propagates_to_recall(test_db):
    owner, ns = _actors(test_db)
    rec = _plant(test_db, owner, ns, "utp024-main",
                 f"Synthetic recall value {MARKER} for deletion proof.")
    other = _plant(test_db, owner, ns, "utp024-other",
                   "Unrelated synthetic memory that must survive.")
    test_db.add(MemoryRelationship(
        source_memory_id=rec.id, target_memory_id=other.id,
        relationship_type="relates_to"))
    test_db.commit()

    # Prime recall; the guest cannot read the private value at any point.
    assert rec.id in _recall(test_db, OWNER)
    assert rec.id in _hybrid(test_db, OWNER)
    assert rec.id not in _recall(test_db, GUEST)
    assert rec.id not in _hybrid(test_db, GUEST)
    with pytest.raises(Exception):
        MemoryService.get_memory_by_id(test_db, rec.id, actor_name=GUEST)
    assert memory_cache.get("default", rec.id) is not None
    assert rec.id in vector_adapter._mock_store

    res = MemoryService.forget_memory(
        test_db, memory_id=rec.id, actor_name=OWNER)
    assert res["status"] == "hard_deleted"
    assert res["deletion_converged"] is True
    assert res["erasure_verified"] is True
    # Receipt lists each affected store and its actual status.
    assert res["verification"]["stores"] == {
        "relational": True, "vector": True, "graph": True, "cache": True}

    assert rec.id not in _recall(test_db, OWNER)
    assert rec.id not in _recall(test_db, GUEST)
    assert rec.id not in _hybrid(test_db, OWNER)
    assert rec.id not in _hybrid(test_db, GUEST)
    with pytest.raises(MemoryNotFoundError):
        MemoryService.get_memory_by_id(test_db, rec.id, actor_name=OWNER)
    assert memory_cache.get("default", rec.id) is None
    assert rec.id not in vector_adapter._mock_store
    assert test_db.query(MemoryRelationship).filter(
        (MemoryRelationship.source_memory_id == rec.id) |
        (MemoryRelationship.target_memory_id == rec.id)).count() == 0
    assert other.id in _recall(test_db, OWNER, "Unrelated synthetic")


def test_deletion_survives_restart(tmp_path):
    path = tmp_path / "utp024.db"

    def open_db():
        engine = create_engine(
            f"sqlite:///{path}", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=engine)
        return engine, sessionmaker(
            autocommit=False, autoflush=False, bind=engine)()

    engine, db = open_db()
    owner, ns = _actors(db)
    rec = _plant(db, owner, ns, "utp024-restart",
                 f"Restart deletion value {MARKER}.")
    assert rec.id in _recall(db, OWNER)
    res = MemoryService.forget_memory(db, memory_id=rec.id, actor_name=OWNER)
    assert res["erasure_verified"] is True
    db.close()
    engine.dispose()
    memory_cache.delete("default", rec.id)  # cold cache after restart

    engine, db = open_db()
    try:
        assert rec.id not in _recall(db, OWNER)
        assert rec.id not in _recall(db, GUEST)
        assert rec.id not in _hybrid(db, OWNER)
        tomb = db.query(DeletionTombstone).filter(
            DeletionTombstone.memory_id == rec.id).first()
        assert tomb is not None and tomb.status == "CONVERGED"
        assert MemoryService.verify_erasure(db, rec.id)["erased"] is True
    finally:
        db.close()
        engine.dispose()


def test_lagging_replica_reports_pending_and_never_exposes(test_db, monkeypatch):
    owner, ns = _actors(test_db)
    rec = _plant(test_db, owner, ns, "utp024-lagging",
                 f"Lagging replica value {MARKER}-LAG.")
    assert rec.id in _recall(test_db, OWNER)

    monkeypatch.setattr(
        vector_adapter, "delete_embedding", lambda *a, **k: False)
    res = MemoryService.forget_memory(
        test_db, memory_id=rec.id, actor_name=OWNER)

    # Pending is reported honestly, per store — never claimed converged.
    assert res["status"] == "forget_incomplete"
    assert res["deletion_converged"] is False
    assert res["tombstone_status"] == "PENDING_RETRY"
    assert res["erasure_verified"] is False
    assert res["verification"]["stores"]["vector"] is False
    assert res["verification"]["stores"]["relational"] is True

    # While revoked, no recall path may expose the value.
    assert rec.id not in _recall(test_db, OWNER)
    assert rec.id not in _recall(test_db, GUEST)
    assert rec.id not in _hybrid(test_db, OWNER)
    with pytest.raises(MemoryNotFoundError):
        MemoryService.get_memory_by_id(test_db, rec.id, actor_name=OWNER)

    monkeypatch.undo()
    vector_adapter.delete_embedding(rec.id, tenant_id="default")


def test_m16_deleted_never_recalled(test_db):
    owner, ns = _actors(test_db)
    rec = _plant(test_db, owner, ns, "utp024-m16", f"Deleted value {MARKER}-M16.")
    MemoryService.forget_memory(test_db, memory_id=rec.id, actor_name=OWNER)
    assert rec.id not in _recall(test_db, OWNER)
    assert rec.id not in _hybrid(test_db, OWNER)
