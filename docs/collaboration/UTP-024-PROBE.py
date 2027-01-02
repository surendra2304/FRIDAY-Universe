#!/usr/bin/env python3
"""UTP-024 probe: deletion propagates to recall, including after restart.

Isolated file-backed SQLite + in-process vector mock + warmed cache.
Disposable owner/guest agents, synthetic marker value only. No production
data, no live service. Run from Memora/ with the Memora venv:
  python ../docs/collaboration/UTP-024-PROBE.py
Prints one PASS/FAIL line per leg and a summary; exit 1 on any FAIL.

Replacement for PR #4711 (Muse 3 NEEDS WORK review 6509700301): also
probes unauthorized deletion, forget replay/unknown IDs, cross-tenant
isolation, a real subprocess restart, tombstone-retry convergence, and
a vector leg isolated from the keyword leg.
"""
import json
import os
import subprocess
import sys
import tempfile

os.environ.setdefault("MEMORA_ALLOW_ANONYMOUS_DEV", "1")
os.environ.setdefault("MEMORA_EMBEDDING_MODE", "hashing")
os.environ["MEMORA_ENV"] = "testing"
os.environ["ENVIRONMENT"] = "testing"
_tmp = tempfile.mkdtemp(prefix="utp024_")
os.environ.setdefault(
    "MEMORA_TEST_DATABASE_URL", f"sqlite:///{_tmp}/utp024.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/utp024.db"

_MEMORA_ROOT = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "Memora")) \
    if os.path.basename(os.path.dirname(os.path.abspath(__file__))) \
    == "collaboration" else os.getcwd()
sys.path.insert(0, _MEMORA_ROOT)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.cache.memory_cache import memory_cache
from core.identity.service import IdentityService
from core.memory.schemas import MemoryQuery
from core.memory.search_service import SearchService
from core.memory.service import (
    MemoryNotFoundError, MemoryService, PermissionDeniedError,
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
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'} {name} {detail}".rstrip())


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    except Exception:
        return False
    return False


def open_db(path):
    engine = create_engine(
        f"sqlite:///{path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return engine, sessionmaker(
        autocommit=False, autoflush=False, bind=engine)()


def plant(db, owner, ns, mid, content, tenant_id="default", embedding=None):
    rec = MemoryRecord(
        id=mid, tenant_id=tenant_id, namespace_id=ns.id, owner_id=owner.id,
        memory_type=MemoryType.EPISODIC, content_text=content,
        lifecycle_state=LifecycleState.ACTIVE)
    db.add(rec)
    db.commit()
    vector_adapter.upsert_embedding(
        mid,
        embedding if embedding is not None
        else EmbeddingGenerator.generate_deterministic_embedding(content),
        tenant_id=tenant_id)
    memory_cache.set(tenant_id, mid, {"content_text": content})
    return rec


def recall_ids(db, actor, text, tenant_id="default"):
    rows = MemoryService.query_memories(
        db, MemoryQuery(query_text=text, limit=20, tenant_id=tenant_id),
        actor_name=actor)
    return [r.id for r in rows]


def hybrid_rows(db, actor, text, tenant_id="default"):
    return SearchService.hybrid_search(
        db=db, query_text=text, actor_name=actor,
        tenant_id=tenant_id, limit=20)


def hybrid_ids(db, actor, text, tenant_id="default"):
    return [r.record.id for r in hybrid_rows(db, actor, text, tenant_id)]


_CHILD = r"""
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
    "pid": os.getpid(), "owner_recall": recall(owner),
    "guest_recall": recall(guest), "owner_hybrid": hybrid(owner),
    "guest_hybrid": hybrid(guest), "owner_get": get_ok,
    "cache_present": memory_cache.get("default", mid) is not None,
    "vector_present": mid in vector_adapter._mock_store,
    "tombstone_status": tomb.status if tomb else None,
    "erased": MemoryService.verify_erasure(db, mid)["erased"],
}))
db.close(); engine.dispose()
"""


def child_state(path, mid):
    env = dict(os.environ)
    env.update({
        "UTP024_MEMORA_ROOT": _MEMORA_ROOT,
        "PYTHONPATH": _MEMORA_ROOT,
        "DATABASE_URL": f"sqlite:///{path}",
        "MEMORA_TEST_DATABASE_URL": f"sqlite:///{path}",
    })
    proc = subprocess.run(
        [sys.executable, "-c", _CHILD, path, MARKER, mid, OWNER, GUEST],
        capture_output=True, text=True, timeout=180, env=env,
        cwd=_MEMORA_ROOT)
    if proc.returncode != 0:
        print(proc.stderr[-2000:])
        return {}
    return json.loads(proc.stdout.strip().splitlines()[-1])


def main():
    path = os.path.join(_tmp, "utp024.db")
    engine, db = open_db(path)
    owner = IdentityService.register_agent(db, OWNER, role="supervisor")
    IdentityService.register_agent(db, GUEST, role="agent")
    ns = IdentityService.resolve_namespace(
        db, f"memora://{OWNER}/private", owner_agent_id=owner.id)

    rec = plant(db, owner, ns, "utp024-main",
                f"Synthetic recall value {MARKER} for deletion proof.")
    other = plant(db, owner, ns, "utp024-other",
                  "Unrelated synthetic memory that must survive.")
    db.add(MemoryRelationship(
        source_memory_id=rec.id, target_memory_id=other.id,
        relationship_type="relates_to"))
    db.commit()

    check("prime-owner-recall", rec.id in recall_ids(db, OWNER, MARKER))
    check("guest-no-recall-before",
          rec.id not in recall_ids(db, GUEST, MARKER))
    check("guest-get-not-found-before", raises(
        MemoryNotFoundError,
        lambda: MemoryService.get_memory_by_id(
            db, rec.id, actor_name=GUEST)))
    check("prime-owner-hybrid", rec.id in hybrid_ids(db, OWNER, MARKER))
    check("guest-no-hybrid-before",
          rec.id not in hybrid_ids(db, GUEST, MARKER))
    check("warmed-cache-present",
          memory_cache.get("default", rec.id) is not None)
    check("vector-present", rec.id in vector_adapter._mock_store)

    # Unauthorized deletion: guest, padded, blank, unregistered.
    check("guest-forget-refused", raises(
        MemoryNotFoundError,
        lambda: MemoryService.forget_memory(
            db, memory_id=rec.id, actor_name=GUEST)))
    check("padded-owner-forget-refused", raises(
        PermissionDeniedError,
        lambda: MemoryService.forget_memory(
            db, memory_id=rec.id, actor_name=f" {OWNER} ")))
    check("blank-actor-forget-refused", raises(
        PermissionDeniedError,
        lambda: MemoryService.forget_memory(
            db, memory_id=rec.id, actor_name="   ")))
    check("unregistered-forget-refused", raises(
        PermissionDeniedError,
        lambda: MemoryService.forget_memory(
            db, memory_id=rec.id, actor_name="utp024-unregistered")))
    check("record-survives-unauthorized",
          rec.id in recall_ids(db, OWNER, MARKER))

    res = MemoryService.forget_memory(
        db, memory_id=rec.id, actor_name=OWNER)
    print("forget receipt:", {k: res.get(k) for k in
          ("status", "deletion_converged", "tombstone_status",
           "erasure_verified")},
          res.get("verification", {}).get("stores"))
    check("forget-converged", res["status"] == "hard_deleted"
          and res["erasure_verified"] is True)
    check("receipt-lists-stores", res["verification"]["stores"] ==
          {"relational": True, "vector": True, "graph": True,
           "cache": True})
    check("owner-no-recall-after",
          rec.id not in recall_ids(db, OWNER, MARKER))
    check("guest-no-recall-after",
          rec.id not in recall_ids(db, GUEST, MARKER))
    check("owner-get-gone-after", raises(
        MemoryNotFoundError,
        lambda: MemoryService.get_memory_by_id(
            db, rec.id, actor_name=OWNER)))
    check("owner-no-hybrid-after",
          rec.id not in hybrid_ids(db, OWNER, MARKER))
    check("cache-evicted", memory_cache.get("default", rec.id) is None)
    check("vector-evicted", rec.id not in vector_adapter._mock_store)
    check("graph-evicted", db.query(MemoryRelationship).filter(
        (MemoryRelationship.source_memory_id == rec.id) |
        (MemoryRelationship.target_memory_id == rec.id)).count() == 0)
    check("unrelated-survives",
          other.id in recall_ids(db, OWNER, "Unrelated synthetic"))

    # Replay + unknown ID: typed not-found, no second tombstone.
    check("forget-replay-not-found", raises(
        MemoryNotFoundError,
        lambda: MemoryService.forget_memory(
            db, memory_id=rec.id, actor_name=OWNER)))
    check("forget-unknown-not-found", raises(
        MemoryNotFoundError,
        lambda: MemoryService.forget_memory(
            db, memory_id="utp024-never-existed", actor_name=OWNER)))
    check("replay-no-second-tombstone", db.query(DeletionTombstone).filter(
        DeletionTombstone.memory_id == rec.id).count() == 1)

    # Cross-tenant isolation.
    owner_b = IdentityService.register_agent(
        db, OWNER_B, role="supervisor", tenant_id=TENANT_B)
    ns_b = IdentityService.resolve_namespace(
        db, f"memora://{OWNER_B}/private",
        owner_agent_id=owner_b.id, tenant_id=TENANT_B)
    rec_a = plant(db, owner, ns, "utp024-tenant-a",
                  f"Tenant A deletion value {MARKER}.")
    rec_b = plant(db, owner_b, ns_b, "utp024-tenant-b-rec",
                  f"Tenant B deletion value {MARKER}.", tenant_id=TENANT_B)
    check("tenant-a-recalls-only-a",
          recall_ids(db, OWNER, MARKER) == [rec_a.id])
    check("tenant-b-recalls-only-b",
          recall_ids(db, OWNER_B, MARKER, TENANT_B) == [rec_b.id])
    check("cross-tenant-forget-refused", raises(
        MemoryNotFoundError,
        lambda: MemoryService.forget_memory(
            db, memory_id=rec_a.id, actor_name=OWNER_B,
            tenant_id=TENANT_B)))
    res_a = MemoryService.forget_memory(
        db, memory_id=rec_a.id, actor_name=OWNER)
    check("tenant-a-forget-converged",
          res_a["erasure_verified"] is True)
    check("tenant-b-survives-a-deletion",
          recall_ids(db, OWNER_B, MARKER, TENANT_B) == [rec_b.id]
          and rec_b.id in hybrid_ids(db, OWNER_B, MARKER, TENANT_B))
    res_b = MemoryService.forget_memory(
        db, memory_id=rec_b.id, actor_name=OWNER_B, tenant_id=TENANT_B)
    check("tenant-b-forget-converged",
          res_b["erasure_verified"] is True)

    # Vector leg isolated from keyword.
    query = "zephyr quill nebula"
    vec = plant(
        db, owner, ns, "utp024-vector-only",
        "Plain synthetic record about harbour lanterns.",
        embedding=EmbeddingGenerator.generate_deterministic_embedding(query))
    check("vector-only-no-keyword-hit",
          vec.id not in recall_ids(db, OWNER, query))
    hits = vector_adapter.search_similarity(
        query_vector=EmbeddingGenerator.generate_deterministic_embedding(
            query),
        tenant_id="default", limit=10, score_threshold=0.30,
        fail_soft=True)
    check("vector-direct-hit",
          {h.memory_id: h.score for h in hits}.get(vec.id, 0.0) > 0.9)
    rows = [r for r in hybrid_rows(db, OWNER, query)
            if r.record.id == vec.id]
    check("vector-hybrid-semantic-only",
          len(rows) == 1 and rows[0].semantic_score > 0.3
          and rows[0].keyword_score == 0.0)
    MemoryService.forget_memory(db, memory_id=vec.id, actor_name=OWNER)
    check("vector-gone-after-forget",
          vec.id not in hybrid_ids(db, OWNER, query)
          and vec.id not in vector_adapter._mock_store)

    # Real subprocess restart: fresh process before and after deletion.
    restart = plant(db, owner, ns, "utp024-restart",
                    f"Restart deletion value {MARKER}.")
    restart_id = restart.id
    db.close()
    engine.dispose()
    before = child_state(path, restart_id)
    check("restart-child-recalls-before",
          before.get("pid") not in (None, os.getpid())
          and restart_id in before.get("owner_recall", [])
          and before.get("owner_get") is True)
    engine, db = open_db(path)
    owner = IdentityService.register_agent(db, OWNER, role="supervisor")
    ns = IdentityService.resolve_namespace(
        db, f"memora://{OWNER}/private", owner_agent_id=owner.id)
    res_r = MemoryService.forget_memory(
        db, memory_id=restart_id, actor_name=OWNER)
    check("restart-forget-converged",
          res_r["erasure_verified"] is True)
    db.close()
    engine.dispose()
    after = child_state(path, restart_id)
    check("restart-child-no-recall-after",
          after.get("pid") not in (None, os.getpid())
          and restart_id not in after.get("owner_recall", [restart_id])
          and restart_id not in after.get("guest_recall", [restart_id])
          and restart_id not in after.get("owner_hybrid", [restart_id])
          and after.get("owner_get") is False)
    check("restart-tombstone-converged",
          after.get("tombstone_status") == "CONVERGED"
          and after.get("erased") is True
          and after.get("cache_present") is False
          and after.get("vector_present") is False)

    # Lagging replica: pending, never exposed, then retry converges.
    engine, db = open_db(path)
    owner = IdentityService.register_agent(db, OWNER, role="supervisor")
    ns = IdentityService.resolve_namespace(
        db, f"memora://{OWNER}/private", owner_agent_id=owner.id)
    lag = plant(db, owner, ns, "utp024-lagging",
                f"Lagging replica value {MARKER}-LAG.")
    orig = vector_adapter.delete_embedding
    vector_adapter.delete_embedding = lambda *a, **k: False
    try:
        res2 = MemoryService.forget_memory(
            db, memory_id=lag.id, actor_name=OWNER)
    finally:
        vector_adapter.delete_embedding = orig
    print("lagging receipt:", {k: res2.get(k) for k in
          ("status", "deletion_converged", "tombstone_status",
           "erasure_verified")},
          res2.get("verification", {}).get("stores"))
    check("lagging-reports-pending", res2["status"] == "forget_incomplete"
          and res2["tombstone_status"] == "PENDING_RETRY"
          and res2["verification"]["stores"]["vector"] is False)
    check("lagging-not-exposed-owner",
          lag.id not in recall_ids(db, OWNER, MARKER))
    check("lagging-not-exposed-guest",
          lag.id not in recall_ids(db, GUEST, MARKER))
    receipt = TombstoneConvergenceWorker().run_convergence_pass(
        db, tenant_id="default")
    tomb = db.query(DeletionTombstone).filter(
        DeletionTombstone.memory_id == lag.id).first()
    check("lagging-retry-converges",
          f"{lag.id}: CONVERGED" in receipt["details"]
          and tomb is not None and tomb.status == "CONVERGED"
          and tomb.vector_deleted is True
          and lag.id not in vector_adapter._mock_store
          and MemoryService.verify_erasure(db, lag.id)["erased"] is True)
    db.close()
    engine.dispose()

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"SUMMARY {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
