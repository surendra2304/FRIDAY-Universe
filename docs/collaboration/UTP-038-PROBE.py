"""UTP-038 probe: same memory across PRIVATE -> SHARED -> UNIVERSAL via API,
plus shared_with validation, actor variants, demotion/revert, query/search.

Disposable identities + synthetic marker, isolated SQLite. Run from Memora/.
"""
import os, sys, tempfile, time
os.environ.setdefault("MEMORA_ALLOW_ANONYMOUS_DEV", "1")
os.environ.setdefault("MEMORA_EMBEDDING_MODE", "hashing")
os.environ["MEMORA_ENV"] = "testing"; os.environ["ENVIRONMENT"] = "testing"
_d = tempfile.mkdtemp(prefix="utp038_")
os.environ["DATABASE_URL"] = "sqlite:///" + _d + "/probe.db"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from storage.relational.base import Base
from storage.relational.session import get_db
from apps.api.main import app
from core.identity.service import IdentityService
from core.memory.promotion import (
    ACTION_PROMOTED, MemoryPromotionService, PromotionPermissionError)
from storage.relational.access_scope import shared_membership
from storage.relational.models import AuditLog, MemoryRecord

engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                       poolclass=StaticPool)
Base.metadata.create_all(bind=engine)
db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()
for name in ("stratex", "forge", "cortex", "memora", "sentinel"):
    IdentityService.register_agent(db, name)
db.commit()
app.dependency_overrides[get_db] = lambda: db
client = TestClient(app, raise_server_exceptions=False)

MARKER = "UTP038-SYNTHETIC-MARKER-9c1e"
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name +
          (f" :: {detail}" if detail else ""))
def call(method, path, actor=None, **kw):
    headers = {"X-Agent-Name": actor} if actor else {}
    t0 = time.perf_counter()
    r = getattr(client, method)(path, headers=headers, **kw)
    ms = (time.perf_counter() - t0) * 1000
    print(f"  {method.upper()} {path} as {actor or 'unauthenticated'}"
          f" -> {r.status_code} ({ms:.1f} ms)")
    return r
_counter=[0]
def make(marker=None):
    _counter[0]+=1
    marker=marker or f"{MARKER}-{_counter[0]}"
    r = call("post", "/v1/memories", "stratex", json={
        "agent_id": "stratex", "content_text": marker,
        "target_namespace_path": "memora://stratex/private",
        "scope": "PRIVATE"})
    assert r.status_code == 201, r.text
    return r.json()["id"]
def read(mid, actor):
    return call("get", f"/v1/memories/{mid}", actor)
def scope_of(mid):
    db.expire_all()
    return db.query(MemoryRecord).filter(
        MemoryRecord.id == mid).first().scope.value
def promote(mid, target, actor="stratex", shared_with=None):
    body = {"memory_id": mid, "target_scope": target}
    if shared_with is not None:
        body["shared_with"] = shared_with
    return call("post", "/v1/promotion/promote", actor, json=body)

# --- three-scope matrix on one record ---
mid = make()
check("write PRIVATE", scope_of(mid) == "PRIVATE")
r = read(mid, "stratex")
check("PRIVATE owner reads same id/marker/scope",
      r.status_code == 200 and r.json()["id"] == mid
      and MARKER in r.json()["content_text"]
      and r.json()["scope"] == "PRIVATE")
for actor in ("forge", "cortex", None):
    r = read(mid, actor)
    check(f"PRIVATE {actor or 'unauthenticated'} denied, no marker",
          r.status_code != 200 and MARKER not in r.text, str(r.status_code))
r = promote(mid, "UNIVERSAL", actor="forge")
check("non-owner promotion denied, scope/receipts unchanged",
      r.status_code == 403 and scope_of(mid) == "PRIVATE"
      and db.query(AuditLog).filter(
          AuditLog.memory_id == mid,
          AuditLog.action == ACTION_PROMOTED).count() == 0)
r = promote(mid, "SHARED", shared_with=["forge"])
check("promote SHARED 200", r.status_code == 200, r.text[:160])
for actor, allowed in [("stratex", True), ("forge", True),
                       ("cortex", False), (None, False)]:
    r = read(mid, actor)
    if allowed:
        check(f"SHARED {actor} reads same id/marker/scope",
              r.status_code == 200 and r.json()["id"] == mid
              and MARKER in r.json()["content_text"]
              and r.json()["scope"] == "SHARED")
    else:
        check(f"SHARED {actor or 'unauthenticated'} denied, no marker",
              r.status_code != 200 and MARKER not in r.text,
              str(r.status_code))
r = promote(mid, "UNIVERSAL")
check("promote UNIVERSAL 200", r.status_code == 200, r.text[:160])
for actor in ("stratex", "forge", "cortex"):
    r = read(mid, actor)
    check(f"UNIVERSAL {actor} reads same id/marker/scope",
          r.status_code == 200 and r.json()["id"] == mid
          and MARKER in r.json()["content_text"]
          and r.json()["scope"] == "UNIVERSAL")
r = read(mid, None)
check("UNIVERSAL unauthenticated denied, no marker",
      r.status_code != 200 and MARKER not in r.text, str(r.status_code))
audits = db.query(AuditLog).filter(
    AuditLog.memory_id == mid, AuditLog.action == ACTION_PROMOTED).all()
check("exactly two promotion receipts (SHARED, UNIVERSAL)",
      [a.details.get("to_scope") for a in audits] == ["SHARED", "UNIVERSAL"],
      str([a.details.get("to_scope") for a in audits]))

# --- shared_with validation ---
m2 = make()
try:
    MemoryPromotionService.promote_scope(
        db, owner_name="stratex", memory_id=m2, target_scope="SHARED",
        shared_with="forge")
    check("bare-string shared_with refused (service)", False, "accepted")
except PromotionPermissionError:
    check("bare-string shared_with refused (service)",
          scope_of(m2) == "PRIVATE" and shared_membership(db, m2) == [])
r = promote(m2, "SHARED", shared_with="forge")
check("bare-string shared_with refused (API 422)",
      r.status_code == 422 and scope_of(m2) == "PRIVATE")
r = promote(m2, "SHARED", shared_with=["foreg"])
check("unknown recipient refused, no silent share",
      r.status_code == 403 and scope_of(m2) == "PRIVATE"
      and shared_membership(db, m2) == [])
r = promote(m2, "SHARED",
            shared_with=["forge", " Forge ", "stratex", "sentinel"])
check("duplicate/self/case recipients filtered",
      r.status_code == 200
      and sorted(shared_membership(db, m2)) == ["forge", "sentinel"],
      str(shared_membership(db, m2)))

# --- actor variants + demotion/revert ---
for actor in ("FORGE", " forge "):
    r = read(m2, actor)
    check(f"actor variant {actor!r} reads SHARED", r.status_code == 200)
r = read(m2, "unknownagent")
check("unknown actor denied, no marker",
      r.status_code != 200 and MARKER not in r.text, str(r.status_code))
r = promote(m2, "PRIVATE")
check("demotion via promote refused (monotonic)",
      r.status_code == 403 and scope_of(m2) == "SHARED")
r = call("post", "/v1/promotion/revert", "stratex", json={"memory_id": m2})
check("revert SHARED -> PRIVATE, membership revoked",
      r.status_code == 200 and scope_of(m2) == "PRIVATE"
      and shared_membership(db, m2) == [])
r = read(m2, "forge")
check("forge denied after revert, no marker",
      r.status_code != 200 and MARKER not in r.text, str(r.status_code))

# --- query + hybrid search visibility per scope ---
qmarker = "UTP038QUERYVISIBILITY7f3a"
m3 = make(qmarker)
def query_hit(actor):
    r = call("post", "/v1/memories/query", actor,
             json={"query_text": qmarker, "limit": 50})
    return r.status_code == 200 and m3 in {row["id"] for row in r.json()}
def search_hit(actor):
    r = call("get", "/v1/memories/search", actor,
             params={"q": qmarker, "limit": 50})
    return r.status_code == 200 and m3 in r.text
for stage, allowed in [("PRIVATE", {"stratex"}),
                       ("SHARED", {"stratex", "forge"}),
                       ("UNIVERSAL", {"stratex", "forge", "cortex"})]:
    if stage == "SHARED":
        promote(m3, "SHARED", shared_with=["forge"])
    if stage == "UNIVERSAL":
        promote(m3, "UNIVERSAL")
    for actor in ("stratex", "forge", "cortex"):
        check(f"{stage} query visibility {actor}",
              query_hit(actor) is (actor in allowed))
        check(f"{stage} search visibility {actor}",
              search_hit(actor) is (actor in allowed))

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
