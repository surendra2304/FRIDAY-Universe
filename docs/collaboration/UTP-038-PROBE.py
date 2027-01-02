"""UTP-038 probe: same memory across PRIVATE -> SHARED -> UNIVERSAL via API.

Disposable identities + synthetic marker, isolated SQLite. Run from Memora/.
"""
import os, sys, tempfile, time
os.environ.setdefault("MEMORA_ALLOW_ANONYMOUS_DEV", "1")
os.environ.setdefault("MEMORA_EMBEDDING_MODE", "hashing")
os.environ["MEMORA_ENV"] = "testing"; os.environ["ENVIRONMENT"] = "testing"
_d = tempfile.mkdtemp(prefix="utp038_")
os.environ["DATABASE_URL"] = f"sqlite:///{_d}/utp038.db"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from storage.relational.base import Base
from storage.relational.session import get_db
from apps.api.main import app
from core.identity.service import IdentityService
from storage.relational.models import AuditLog
from core.memory.promotion import ACTION_PROMOTED

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(bind=engine)
db = sessionmaker(autocommit=False, autoflush=False, bind=engine)()
for name in ("stratex", "forge", "cortex", "memora"):
    IdentityService.register_agent(db, name)
db.commit()
app.dependency_overrides[get_db] = lambda: db
client = TestClient(app, raise_server_exceptions=False)

MARKER = "UTP038-SYNTHETIC-MARKER-9c1e"
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
def call(method, path, actor=None, **kw):
    headers = {"X-Agent-Name": actor} if actor else {}
    t0 = time.perf_counter()
    r = getattr(client, method)(path, headers=headers, **kw)
    ms = (time.perf_counter() - t0) * 1000
    print(f"  {method.upper()} {path} as {actor or 'unauthenticated'} -> {r.status_code} ({ms:.1f} ms)")
    return r

# Write PRIVATE as owner.
r = call("post", "/v1/memories", "stratex", json={
    "agent_id": "stratex", "content_text": MARKER,
    "target_namespace_path": "memora://stratex/private", "scope": "PRIVATE"})
check("write PRIVATE 201", r.status_code == 201, r.text[:160])
mid = r.json()["id"]
check("write scope PRIVATE", r.json().get("scope") == "PRIVATE", str(r.json().get("scope")))

def read(actor):
    return call("get", f"/v1/memories/{mid}", actor)
def scope_of(resp):
    return resp.json().get("scope") if resp.status_code == 200 else None

# PRIVATE matrix.
r = read("stratex"); check("PRIVATE owner reads same id/marker/scope",
    r.status_code == 200 and r.json()["id"] == mid and MARKER in r.json()["content_text"] and scope_of(r) == "PRIVATE")
for actor in ("forge", "cortex"):
    r = read(actor); check(f"PRIVATE {actor} denied, no marker", r.status_code != 200 and MARKER not in r.text, str(r.status_code))
r = read(None); check("PRIVATE unauthenticated denied, no marker", r.status_code != 200 and MARKER not in r.text, str(r.status_code))

# Non-owner promotion negative control (before sharing).
audits_before = db.query(AuditLog).filter(AuditLog.memory_id == mid, AuditLog.action == ACTION_PROMOTED).count()
r = call("post", "/v1/promotion/promote", "forge", json={"memory_id": mid, "target_scope": "UNIVERSAL"})
check("non-owner promotion denied", r.status_code in (403, 404), str(r.status_code))
r = read("stratex"); check("scope unchanged after non-owner attempt", scope_of(r) == "PRIVATE")
audits_after = db.query(AuditLog).filter(AuditLog.memory_id == mid, AuditLog.action == ACTION_PROMOTED).count()
check("no promotion receipt from denied attempt", audits_after == audits_before, f"{audits_before}->{audits_after}")

# Promote SHARED with collaborator forge.
r = call("post", "/v1/promotion/promote", "stratex",
         json={"memory_id": mid, "target_scope": "SHARED", "shared_with": ["forge"], "reason": "utp038"})
check("promote SHARED 200", r.status_code == 200, r.text[:160])
for actor, allowed in [("stratex", True), ("forge", True), ("cortex", False)]:
    r = read(actor)
    if allowed:
        check(f"SHARED {actor} reads same id/marker/scope",
              r.status_code == 200 and r.json()["id"] == mid and MARKER in r.json()["content_text"] and scope_of(r) == "SHARED")
    else:
        check(f"SHARED {actor} denied, no marker", r.status_code != 200 and MARKER not in r.text, str(r.status_code))
r = read(None); check("SHARED unauthenticated denied", r.status_code != 200 and MARKER not in r.text, str(r.status_code))

# Promote UNIVERSAL.
r = call("post", "/v1/promotion/promote", "stratex",
         json={"memory_id": mid, "target_scope": "UNIVERSAL", "reason": "utp038"})
check("promote UNIVERSAL 200", r.status_code == 200, r.text[:160])
for actor in ("stratex", "forge", "cortex"):
    r = read(actor)
    check(f"UNIVERSAL {actor} reads same id/marker/scope",
          r.status_code == 200 and r.json()["id"] == mid and MARKER in r.json()["content_text"] and scope_of(r) == "UNIVERSAL")
r = read(None); check("UNIVERSAL unauthenticated denied, no marker", r.status_code != 200 and MARKER not in r.text, str(r.status_code))

audits = db.query(AuditLog).filter(AuditLog.memory_id == mid, AuditLog.action == ACTION_PROMOTED).all()
check("exactly two promotion receipts (SHARED, UNIVERSAL)",
      len(audits) == 2 and [a.details.get("to_scope") for a in audits] == ["SHARED", "UNIVERSAL"],
      str([a.details.get("to_scope") for a in audits]))

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
