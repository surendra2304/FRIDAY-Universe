#!/usr/bin/env python3
"""UTP-024 probe: deletion propagates to recall, including after restart.

Isolated file-backed SQLite + in-process vector mock + warmed cache.
Disposable owner/guest agents, synthetic marker value only. No production
data, no live service. Run from Memora/ with the Memora venv:
  python ../docs/collaboration/UTP-024-PROBE.py
Prints one PASS/FAIL line per leg and a summary; exit 1 on any FAIL.
"""
import os, sys, tempfile

os.environ.setdefault("MEMORA_ALLOW_ANONYMOUS_DEV", "1")
os.environ.setdefault("MEMORA_EMBEDDING_MODE", "hashing")
os.environ["MEMORA_ENV"] = "testing"
os.environ["ENVIRONMENT"] = "testing"
_tmp = tempfile.mkdtemp(prefix="utp024_")
os.environ.setdefault("MEMORA_TEST_DATABASE_URL", f"sqlite:///{_tmp}/probe.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/probe.db"

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Memora")
                if os.path.basename(os.path.dirname(__file__)) == "collaboration"
                else os.getcwd())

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
RESULTS = []

def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'} {name} {detail}".rstrip())

def open_db(path):
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return engine, sessionmaker(autocommit=False, autoflush=False, bind=engine)()

def plant(db, owner, ns, mid, content):
    rec = MemoryRecord(id=mid, namespace_id=ns.id, owner_id=owner.id,
                       memory_type=MemoryType.EPISODIC, content_text=content,
                       lifecycle_state=LifecycleState.ACTIVE)
    db.add(rec); db.commit()
    vector_adapter.upsert_embedding(mid, [0.1, 0.2, 0.3], tenant_id="default")
    memory_cache.set("default", mid, {"content_text": content})
    return rec

def hybrid_ids(db, actor, text):
    rows = SearchService.hybrid_search(db=db, query_text=text, actor_name=actor,
                                       tenant_id="default", limit=20)
    return [r.record.id for r in rows]

def recall_ids(db, actor, text):
    rows = MemoryService.query_memories(
        db, MemoryQuery(query_text=text, limit=20), actor_name=actor)
    return [r.id for r in rows]

def main():
    path = os.path.join(_tmp, "utp024.db")
    engine, db = open_db(path)
    owner = IdentityService.register_agent(db, "utp024-owner", role="supervisor")
    guest = IdentityService.register_agent(db, "utp024-guest", role="agent")
    ns = IdentityService.resolve_namespace(
        db, "memora://utp024-owner/private", owner_agent_id=owner.id)

    rec = plant(db, owner, ns, "utp024-main", f"Synthetic recall value {MARKER} for deletion proof.")
    other = plant(db, owner, ns, "utp024-other", "Unrelated synthetic memory that must survive.")
    db.add(MemoryRelationship(source_memory_id=rec.id, target_memory_id=other.id,
                              relationship_type="relates_to"))
    db.commit()

    # Prime recall; guest must never read the private value.
    check("prime-owner-recall", rec.id in recall_ids(db, "utp024-owner", MARKER))
    check("guest-no-recall-before", rec.id not in recall_ids(db, "utp024-guest", MARKER))
    try:
        MemoryService.get_memory_by_id(db, rec.id, actor_name="utp024-guest")
        check("guest-get-denied-before", False)
    except (MemoryNotFoundError, Exception):
        check("guest-get-denied-before", True)
    check("prime-owner-hybrid", rec.id in hybrid_ids(db, "utp024-owner", MARKER))
    check("guest-no-hybrid-before", rec.id not in hybrid_ids(db, "utp024-guest", MARKER))
    check("warmed-cache-present", memory_cache.get("default", rec.id) is not None)
    check("vector-present", rec.id in vector_adapter._mock_store)

    # Owner revokes (forget = hard erase + verified absence).
    res = MemoryService.forget_memory(db, memory_id=rec.id, actor_name="utp024-owner")
    print("forget receipt:", {k: res.get(k) for k in
          ("status", "deletion_converged", "tombstone_status", "erasure_verified")},
          res.get("verification", {}).get("stores"))
    check("forget-converged", res["status"] == "hard_deleted" and res["erasure_verified"] is True)
    check("receipt-lists-stores", res["verification"]["stores"] ==
          {"relational": True, "vector": True, "graph": True, "cache": True})
    check("owner-no-recall-after", rec.id not in recall_ids(db, "utp024-owner", MARKER))
    check("guest-no-recall-after", rec.id not in recall_ids(db, "utp024-guest", MARKER))
    try:
        MemoryService.get_memory_by_id(db, rec.id, actor_name="utp024-owner")
        check("owner-get-gone-after", False)
    except MemoryNotFoundError:
        check("owner-get-gone-after", True)
    check("owner-no-hybrid-after", rec.id not in hybrid_ids(db, "utp024-owner", MARKER))
    check("cache-evicted", memory_cache.get("default", rec.id) is None)
    check("vector-evicted", rec.id not in vector_adapter._mock_store)
    check("graph-evicted", db.query(MemoryRelationship).filter(
        (MemoryRelationship.source_memory_id == rec.id) |
        (MemoryRelationship.target_memory_id == rec.id)).count() == 0)
    check("unrelated-survives", other.id in recall_ids(db, "utp024-owner", "Unrelated synthetic"))

    # Restart: new engine/session on the same file, cache cold.
    db.close(); engine.dispose()
    memory_cache.delete("default", rec.id)
    engine, db = open_db(path)
    check("owner-no-recall-after-restart", rec.id not in recall_ids(db, "utp024-owner", MARKER))
    check("guest-no-recall-after-restart", rec.id not in recall_ids(db, "utp024-guest", MARKER))
    tomb = db.query(DeletionTombstone).filter(
        DeletionTombstone.memory_id == rec.id).first()
    check("tombstone-persists-converged", tomb is not None and tomb.status == "CONVERGED",
          tomb.status if tomb else "missing")
    check("owner-no-hybrid-after-restart", rec.id not in hybrid_ids(db, "utp024-owner", MARKER))
    check("verify-erasure-after-restart",
          MemoryService.verify_erasure(db, rec.id)["erased"] is True)

    # Lagging replica: vector delete fails -> pending, never exposed.
    lag = plant(db, owner, ns, "utp024-lagging", f"Lagging replica value {MARKER}-LAG.")
    orig = vector_adapter.delete_embedding
    vector_adapter.delete_embedding = lambda *a, **k: False
    try:
        res2 = MemoryService.forget_memory(db, memory_id=lag.id, actor_name="utp024-owner")
    finally:
        vector_adapter.delete_embedding = orig
    print("lagging receipt:", {k: res2.get(k) for k in
          ("status", "deletion_converged", "tombstone_status", "erasure_verified")},
          res2.get("verification", {}).get("stores"))
    check("lagging-reports-pending", res2["status"] == "forget_incomplete"
          and res2["tombstone_status"] == "PENDING_RETRY"
          and res2["verification"]["stores"]["vector"] is False)
    check("lagging-not-exposed-owner", lag.id not in recall_ids(db, "utp024-owner", MARKER))
    check("lagging-not-exposed-guest", lag.id not in recall_ids(db, "utp024-guest", MARKER))
    # Cleanup the lagging vector entry the probe planted.
    vector_adapter.delete_embedding(lag.id, tenant_id="default")

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"SUMMARY {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1

if __name__ == "__main__":
    raise SystemExit(main())
