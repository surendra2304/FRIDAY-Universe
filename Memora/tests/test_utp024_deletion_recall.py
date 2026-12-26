"""UTP-024 — deletion propagates to recall, including after restart.

Disposable owner/guest scopes, synthetic marker only. A memory is primed
in relational + vector + warmed cache + graph, recalled by the owner
(query and hybrid search), never readable or deletable by the guest,
forgotten by the owner, and then must be absent from every recall path
— including in a fresh child process on the same database file.

Replacement for PR #4711 (Muse 3 NEEDS WORK review 6509700301): the
residual legs that review named are now asserted directly —
unauthorized deletion (guest, padded/blank/unregistered actors, with
the case-variant canonicalisation pinned), forget replay and unknown
IDs, cross-tenant isolation of recall and deletion, a real subprocess
restart (not an in-process cache delete), lagging-replica convergence
through the tombstone worker's retry pass, and a vector leg isolated
from the keyword leg (embedding of the query, content sharing no token
with it, semantic score asserted).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.cache.memory_cache import memory_cache
from core.identity.service import IdentityService
from core.memory.schemas import MemoryQuery
from core.memory.search_service import SearchService
from core.memory.service import (
    MemoryNotFoundError,
    MemoryService,
    PermissionDeniedError,
)
from storage.convergence.tombstone_worker import TombstoneConvergenceWorker
from storage.relational.base import Base
from storage.relational.models import (
    DeletionTombstone, LifecycleState, MemoryRecord, MemoryRelationship,
    MemoryType,
)
from storage.vector.embedding import EmbeddingGenerator
from storage.vector.qdrant_adapter import vector_adapter

MARKER = "UTP024-SYNTHETIC-VALUE-7f3a"
OWNER = "utp024-owner"
GUEST = "utp024-guest"
TENANT_B = "utp024-tenant-b"
OWNER_B = "utp024-owner-b"


def _actors(db, tenant_id="default", owner_name=OWNER, guest_name=GUEST):
    owner = IdentityService.register_agent(
        db, owner_name, role="supervisor", tenant_id=tenant_id)
    if guest_name:
        IdentityService.register_agent(
            db, guest_name, role="agent", tenant_id=tenant_id)
    ns = IdentityService.resolve_namespace(
        db, f"memora://{owner_name}/private",
        owner_agent_id=owner.id, tenant_id=tenant_id)
    return owner, ns


def _plant(db, owner, ns, mid, content, tenant_id="default", embedding=None):
    rec = MemoryRecord(
        id=mid, tenant_id=tenant_id, namespace_id=ns.id, owner_id=owner.id,
        memory_type=MemoryType.EPISODIC, content_text=content,
        lifecycle_state=LifecycleState.ACTIVE)
    db.add(rec)
    db.commit()
    # The planted embedding is the embedding OF THE CONTENT, so the
    # vector leg is bound to the marker query instead of an unrelated
    # constant vector.
    vector_adapter.upsert_embedding(
        mid,
        embedding if embedding is not None
        else EmbeddingGenerator.generate_deterministic_embedding(content),
        tenant_id=tenant_id)
    memory_cache.set(tenant_id, mid, {"content_text": content})
    return rec


def _recall(db, actor, text=MARKER, tenant_id="default"):
    rows = MemoryService.query_memories(
        db, MemoryQuery(query_text=text, limit=20, tenant_id=tenant_id),
        actor_name=actor)
    return [r.id for r in rows]


def _hybrid(db, actor, text=MARKER, tenant_id="default"):
    rows = SearchService.hybrid_search(
        db=db, query_text=text, actor_name=actor,
        tenant_id=tenant_id, limit=20)
    return rows


def _hybrid_ids(db, actor, text=MARKER, tenant_id="default"):
    return [r.record.id for r in _hybrid(db, actor, text, tenant_id)]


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
    # The guest denial is the specific not-found error (existence is not
    # confirmed), not any crash.
    assert rec.id in _recall(test_db, OWNER)
    assert rec.id in _hybrid_ids(test_db, OWNER)
    assert rec.id not in _recall(test_db, GUEST)
    assert rec.id not in _hybrid_ids(test_db, GUEST)
    with pytest.raises(MemoryNotFoundError):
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
    assert rec.id not in _hybrid_ids(test_db, OWNER)
    assert rec.id not in _hybrid_ids(test_db, GUEST)
    with pytest.raises(MemoryNotFoundError):
        MemoryService.get_memory_by_id(test_db, rec.id, actor_name=OWNER)
    assert memory_cache.get("default", rec.id) is None
    assert rec.id not in vector_adapter._mock_store
    assert test_db.query(MemoryRelationship).filter(
        (MemoryRelationship.source_memory_id == rec.id) |
        (MemoryRelationship.target_memory_id == rec.id)).count() == 0
    assert other.id in _recall(test_db, OWNER, "Unrelated synthetic")


def test_unauthorized_deletion_refused_and_record_survives(test_db):
    owner, ns = _actors(test_db)
    rec = _plant(test_db, owner, ns, "utp024-unauthorized",
                 f"Unauthorized deletion value {MARKER}.")

    # Guest forget: the private row is indistinguishable from missing.
    with pytest.raises(MemoryNotFoundError):
        MemoryService.forget_memory(
            test_db, memory_id=rec.id, actor_name=GUEST)
    # Case-variant guest resolves to the same guest, same refusal.
    with pytest.raises(MemoryNotFoundError):
        MemoryService.forget_memory(
            test_db, memory_id=rec.id, actor_name=GUEST.upper())
    # Padded actor names are NOT canonicalised into the owner/guest:
    # identity lookup lowercases but does not strip, so a padded name
    # is an unregistered actor and is refused as such.
    for padded in (f" {OWNER}", f"{OWNER} ", f" {GUEST} "):
        with pytest.raises(PermissionDeniedError):
            MemoryService.forget_memory(
                test_db, memory_id=rec.id, actor_name=padded)
    # Blank / missing / unregistered actors are refused before lookup.
    for actor in ("", "   ", None, "utp024-unregistered"):
        with pytest.raises(PermissionDeniedError):
            MemoryService.forget_memory(
                test_db, memory_id=rec.id, actor_name=actor)

    # Every refusal left the record fully recallable and unerased.
    assert rec.id in _recall(test_db, OWNER)
    assert rec.id in _hybrid_ids(test_db, OWNER)
    assert MemoryService.get_memory_by_id(
        test_db, rec.id, actor_name=OWNER).id == rec.id
    assert test_db.query(DeletionTombstone).filter(
        DeletionTombstone.memory_id == rec.id).count() == 0

    # The case-variant OWNER is canonicalised (lowercase lookup) and
    # may delete: pin that behaviour explicitly instead of assuming it.
    res = MemoryService.forget_memory(
        test_db, memory_id=rec.id, actor_name=OWNER.upper())
    assert res["status"] == "hard_deleted"
    assert res["erasure_verified"] is True
    assert rec.id not in _recall(test_db, OWNER)


def test_forget_replay_and_unknown_id(test_db):
    owner, ns = _actors(test_db)
    rec = _plant(test_db, owner, ns, "utp024-replay",
                 f"Replay deletion value {MARKER}.")
    res = MemoryService.forget_memory(
        test_db, memory_id=rec.id, actor_name=OWNER)
    assert res["status"] == "hard_deleted"
    assert res["erasure_verified"] is True

    # Replay is not an idempotent receipt: the second forget of the
    # same ID is a typed not-found, exactly like an unknown ID, and it
    # must not mint a second tombstone.
    with pytest.raises(MemoryNotFoundError):
        MemoryService.forget_memory(
            test_db, memory_id=rec.id, actor_name=OWNER)
    with pytest.raises(MemoryNotFoundError):
        MemoryService.forget_memory(
            test_db, memory_id="utp024-never-existed", actor_name=OWNER)
    assert test_db.query(DeletionTombstone).filter(
        DeletionTombstone.memory_id == rec.id).count() == 1
    assert MemoryService.verify_erasure(test_db, rec.id)["erased"] is True
    assert rec.id not in _recall(test_db, OWNER)


def test_cross_tenant_deletion_isolation(test_db):
    owner_a, ns_a = _actors(test_db)
    owner_b, ns_b = _actors(
        test_db, tenant_id=TENANT_B, owner_name=OWNER_B, guest_name=None)
    rec_a = _plant(test_db, owner_a, ns_a, "utp024-tenant-a",
                   f"Tenant A deletion value {MARKER}.")
    rec_b = _plant(test_db, owner_b, ns_b, "utp024-tenant-b-rec",
                   f"Tenant B deletion value {MARKER}.",
                   tenant_id=TENANT_B)

    # Each tenant recalls only its own record on both paths.
    assert _recall(test_db, OWNER) == [rec_a.id]
    assert _recall(test_db, OWNER_B, tenant_id=TENANT_B) == [rec_b.id]
    assert rec_a.id in _hybrid_ids(test_db, OWNER)
    assert rec_b.id not in _hybrid_ids(test_db, OWNER)
    assert rec_b.id in _hybrid_ids(test_db, OWNER_B, tenant_id=TENANT_B)
    assert rec_a.id not in _hybrid_ids(test_db, OWNER_B, tenant_id=TENANT_B)

    # Cross-tenant reads/deletes fail closed in both directions.
    with pytest.raises(PermissionDeniedError):
        _recall(test_db, OWNER, tenant_id=TENANT_B)
    assert _hybrid_ids(test_db, OWNER, tenant_id=TENANT_B) == []
    with pytest.raises(MemoryNotFoundError):
        MemoryService.forget_memory(
            test_db, memory_id=rec_a.id, actor_name=OWNER_B,
            tenant_id=TENANT_B)
    with pytest.raises(PermissionDeniedError):
        MemoryService.forget_memory(
            test_db, memory_id=rec_a.id, actor_name=OWNER_B)
    with pytest.raises(MemoryNotFoundError):
        MemoryService.forget_memory(
            test_db, memory_id=rec_b.id, actor_name=OWNER,
            tenant_id="default")

    # Deleting tenant A's record leaves tenant B's fully intact.
    res = MemoryService.forget_memory(
        test_db, memory_id=rec_a.id, actor_name=OWNER)
    assert res["status"] == "hard_deleted"
    assert res["erasure_verified"] is True
    assert rec_a.id not in _recall(test_db, OWNER)
    assert rec_a.id not in _hybrid_ids(test_db, OWNER)
    assert _recall(test_db, OWNER_B, tenant_id=TENANT_B) == [rec_b.id]
    assert rec_b.id in _hybrid_ids(test_db, OWNER_B, tenant_id=TENANT_B)
    assert memory_cache.get(TENANT_B, rec_b.id) is not None
    assert rec_b.id in vector_adapter._mock_store
    assert MemoryService.verify_erasure(
        test_db, rec_b.id, tenant_id=TENANT_B)["erased"] is False

    res_b = MemoryService.forget_memory(
        test_db, memory_id=rec_b.id, actor_name=OWNER_B,
        tenant_id=TENANT_B)
    assert res_b["status"] == "hard_deleted"
    assert res_b["erasure_verified"] is True
    assert _recall(test_db, OWNER_B, tenant_id=TENANT_B) == []


def test_vector_leg_isolated_from_keyword(test_db):
    owner, ns = _actors(test_db)
    query = "zephyr quill nebula"
    # Content shares no token with the query, so the keyword leg cannot
    # surface this record; only the vector leg can.
    content = "Plain synthetic record about harbour lanterns."
    rec = _plant(
        test_db, owner, ns, "utp024-vector-only", content,
        embedding=EmbeddingGenerator.generate_deterministic_embedding(query))

    assert rec.id not in _recall(test_db, OWNER, query)
    hits = vector_adapter.search_similarity(
        query_vector=EmbeddingGenerator.generate_deterministic_embedding(
            query),
        tenant_id="default", limit=10, score_threshold=0.30,
        fail_soft=True)
    direct = {hit.memory_id: hit.score for hit in hits}
    assert direct.get(rec.id, 0.0) > 0.9

    rows = [r for r in _hybrid(test_db, OWNER, query)
            if r.record.id == rec.id]
    assert len(rows) == 1
    assert rows[0].semantic_score > 0.3
    assert rows[0].keyword_score == 0.0

    res = MemoryService.forget_memory(
        test_db, memory_id=rec.id, actor_name=OWNER)
    assert res["erasure_verified"] is True
    hits_after = vector_adapter.search_similarity(
        query_vector=EmbeddingGenerator.generate_deterministic_embedding(
            query),
        tenant_id="default", limit=10, score_threshold=0.30,
        fail_soft=True)
    assert rec.id not in {hit.memory_id for hit in hits_after}
    assert rec.id not in _hybrid_ids(test_db, OWNER, query)


_CHILD_SCRIPT = r"""
import json, os, sys
sys.path.insert(0, os.environ["UTP024_MEMORA_ROOT"])
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.cache.memory_cache import memory_cache
from core.memory.schemas import MemoryQuery
from core.memory.search_service import SearchService
from core.memory.service import MemoryNotFoundError, MemoryService
from storage.relational.base import Base
from storage.relational.models import DeletionTombstone
from storage.vector.qdrant_adapter import vector_adapter

path, marker, mid, owner, guest = sys.argv[1:6]
engine = create_engine(f"sqlite:///{path}",
                       connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)
db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()
def recall(actor):
    return [r.id for r in MemoryService.query_memories(
        db, MemoryQuery(query_text=marker, limit=20), actor_name=actor)]
def hybrid(actor):
    return [r.record.id for r in SearchService.hybrid_search(
        db=db, query_text=marker, actor_name=actor,
        tenant_id="default", limit=20)]
try:
    MemoryService.get_memory_by_id(db, mid, actor_name=owner)
    get_ok = True
except MemoryNotFoundError:
    get_ok = False
tomb = db.query(DeletionTombstone).filter(
    DeletionTombstone.memory_id == mid).first()
print(json.dumps({
    "pid": os.getpid(),
    "owner_recall": recall(owner),
    "guest_recall": recall(guest),
    "owner_hybrid": hybrid(owner),
    "guest_hybrid": hybrid(guest),
    "owner_get": get_ok,
    "cache_present": memory_cache.get("default", mid) is not None,
    "vector_present": mid in vector_adapter._mock_store,
    "tombstone_status": tomb.status if tomb else None,
    "erased": MemoryService.verify_erasure(db, mid)["erased"],
}))
db.close(); engine.dispose()
"""


def _child_state(db_path, mid):
    memora_root = str(Path(__file__).resolve().parents[1])
    env = dict(os.environ)
    env.update({
        "UTP024_MEMORA_ROOT": memora_root,
        "PYTHONPATH": memora_root,
        "MEMORA_ALLOW_ANONYMOUS_DEV": "1",
        "MEMORA_EMBEDDING_MODE": "hashing",
        "MEMORA_ENV": "testing",
        "ENVIRONMENT": "testing",
        "DATABASE_URL": f"sqlite:///{db_path}",
        "MEMORA_TEST_DATABASE_URL": f"sqlite:///{db_path}",
    })
    proc = subprocess.run(
        [sys.executable, "-c", _CHILD_SCRIPT,
         str(db_path), MARKER, mid, OWNER, GUEST],
        capture_output=True, text=True, timeout=180, env=env,
        cwd=memora_root)
    assert proc.returncode == 0, proc.stderr[-4000:]
    return json.loads(proc.stdout.strip().splitlines()[-1])


def test_deletion_survives_process_restart(tmp_path):
    path = tmp_path / "utp024.db"
    engine = create_engine(
        f"sqlite:///{path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()
    owner, ns = _actors(db)
    rec = _plant(db, owner, ns, "utp024-restart",
                 f"Restart deletion value {MARKER}.")
    rec_id = rec.id
    db.close()
    engine.dispose()

    # A fresh process (cold cache, empty in-process vector store)
    # recalls the record before deletion: restart alone loses nothing.
    before = _child_state(path, rec_id)
    assert before["pid"] != os.getpid()
    assert rec_id in before["owner_recall"]
    assert rec_id not in before["guest_recall"]
    assert before["owner_get"] is True
    assert before["tombstone_status"] is None
    assert before["erased"] is False

    engine = create_engine(
        f"sqlite:///{path}", connect_args={"check_same_thread": False})
    db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()
    res = MemoryService.forget_memory(db, memory_id=rec_id, actor_name=OWNER)
    assert res["erasure_verified"] is True
    db.close()
    engine.dispose()

    # Another fresh process after deletion: no recall path exposes the
    # value, the tombstone persisted CONVERGED, erasure verifies.
    after = _child_state(path, rec_id)
    assert after["pid"] != os.getpid()
    assert rec_id not in after["owner_recall"]
    assert rec_id not in after["guest_recall"]
    assert rec_id not in after["owner_hybrid"]
    assert rec_id not in after["guest_hybrid"]
    assert after["owner_get"] is False
    assert after["cache_present"] is False
    assert after["vector_present"] is False
    assert after["tombstone_status"] == "CONVERGED"
    assert after["erased"] is True


def test_lagging_replica_converges_via_tombstone_retry(test_db, monkeypatch):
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
    assert rec.id in vector_adapter._mock_store

    # While revoked, no recall path may expose the value.
    assert rec.id not in _recall(test_db, OWNER)
    assert rec.id not in _recall(test_db, GUEST)
    assert rec.id not in _hybrid_ids(test_db, OWNER)
    with pytest.raises(MemoryNotFoundError):
        MemoryService.get_memory_by_id(test_db, rec.id, actor_name=OWNER)

    # The replica recovers; the tombstone worker's retry pass — not a
    # manual store delete — drives the deletion to convergence.
    monkeypatch.undo()
    receipt = TombstoneConvergenceWorker().run_convergence_pass(
        test_db, tenant_id="default")
    assert receipt["processed"] >= 1
    assert receipt["converged"] >= 1
    assert f"{rec.id}: CONVERGED" in receipt["details"]
    tomb = test_db.query(DeletionTombstone).filter(
        DeletionTombstone.memory_id == rec.id).first()
    assert tomb is not None
    assert tomb.status == "CONVERGED"
    assert tomb.vector_deleted is True
    assert tomb.is_converged() is True
    assert rec.id not in vector_adapter._mock_store
    assert MemoryService.verify_erasure(test_db, rec.id)["erased"] is True
    assert rec.id not in _recall(test_db, OWNER)
    assert rec.id not in _hybrid_ids(test_db, OWNER)
