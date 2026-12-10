"""Authenticate scope changes, revoke a warmed read, and restart the HTTP process."""

from contextlib import contextmanager
import os
from pathlib import Path
import socket
import subprocess
import sys
from time import monotonic, sleep

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from core.identity.service import IdentityService
from core.memory.promotion import ACTION_DEMOTED, ACTION_PROMOTED
from storage.relational.base import Base
from storage.relational.models import (
    AuditLog, LifecycleState, MemoryRecord, MemoryScopeType, MemoryType, NamespaceType,
)

WORKER = """
import os, socket, sys
from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import uvicorn
from apps.api.routers.v1_memories import router as memories
from apps.api.routers.v1_promotion import router as promotion
from storage.relational.session import get_db

app = FastAPI()
app.include_router(memories)
app.include_router(promotion)
engine = create_engine(os.environ["SCOPE_FIXTURE_DB"])

def session():
    with Session(engine) as db:
        yield db

app.dependency_overrides[get_db] = session
listener = socket.socket(fileno=int(sys.argv[1]))
uvicorn.Server(uvicorn.Config(app, log_level="error", lifespan="off", ws="none")).run(sockets=[listener])
"""


@contextmanager
def local_http_process(tmp_path, uri, stage):
    env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONPATH": os.pathsep.join(path for path in sys.path if path),
        "APP_ENV": "development",
        "HOME": str(tmp_path),
        "MEMORA_ALLOW_ANONYMOUS_DEV": "0",
        "STRATEX_API_KEY": "owned-stratex-scope-fixture",
        "FORGE_API_KEY": "owned-forge-scope-fixture",
        "INTELX_API_KEY": "owned-intelx-scope-fixture",
        "DATABASE_URL": "oracle+oracledb://fixture:fixture@127.0.0.1:1/test",
        "SCOPE_FIXTURE_DB": uri,
    }
    with socket.socket() as listener, (tmp_path / f"{stage}.log").open("wb") as log:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        process = subprocess.Popen(
            [sys.executable, "-c", WORKER, str(listener.fileno())],
            cwd=tmp_path, env=env, pass_fds=(listener.fileno(),),
            stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=1) as client:
                deadline = monotonic() + 8
                while monotonic() < deadline and process.poll() is None:
                    try:
                        if client.get("/openapi.json").status_code == 200:
                            yield process.pid, client
                            return
                    except (httpx.ConnectError, httpx.ReadTimeout):
                        pass
                    sleep(0.025)
                raise AssertionError((tmp_path / f"{stage}.log").read_text())
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)


def test_revoked_peer_cannot_read_warmed_memory_after_http_process_restart(tmp_path: Path):
    uri = f"sqlite:///{tmp_path / 'scope.sqlite'}"
    engine = create_engine(uri)
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as db:
            owner = IdentityService.register_agent(db, "stratex")
            IdentityService.register_agent(db, "forge")
            IdentityService.register_agent(db, "intelx")
            ns = IdentityService.resolve_namespace(
                db, "memora://stratex/private", owner_agent_id=owner.id,
                default_type=NamespaceType.AGENT_PRIVATE, tenant_id="default",
            )
            memory = MemoryRecord(
                tenant_id="default", namespace_id=ns.id, owner_id=owner.id,
                owner_agent="stratex", scope=MemoryScopeType.PRIVATE, memory_type=MemoryType.EPISODIC,
                lifecycle_state=LifecycleState.ACTIVE, content_text="owned scope marker", provenance={},
            )
            db.add(memory)
            db.commit()
            memory_id = memory.id
        def headers(agent):
            return {"X-Agent-Name": agent, "X-API-Key": f"owned-{agent}-scope-fixture"}

        read_path = f"/v1/memories/{memory_id}"
        with local_http_process(tmp_path, uri, "first") as (before, client):
            assert client.get(read_path, headers=headers("forge")).status_code in {403, 404}
            assert client.post("/v1/promotion/promote", headers=headers("stratex"), json={
                "memory_id": memory_id, "target_scope": "SHARED", "shared_with": ["forge"],
            }).status_code == 200
            for _ in range(3):
                response = client.get(read_path, headers=headers("forge"))
                assert response.status_code == 200 and "owned scope marker" in response.text
            assert client.get(read_path, headers=headers("intelx")).status_code in {403, 404}
            assert client.post("/v1/promotion/revert", headers=headers("stratex"), json={
                "memory_id": memory_id, "reason": "fixture access revoked",
            }).status_code == 200
            denied = client.get(read_path, headers=headers("forge"))
            assert denied.status_code in {403, 404} and "owned scope marker" not in denied.text

        with local_http_process(tmp_path, uri, "reopened") as (after, client):
            assert after != before
            assert client.get(read_path, headers=headers("stratex")).status_code == 200
            denied = client.get(read_path, headers=headers("forge"))
            assert denied.status_code in {403, 404} and "owned scope marker" not in denied.text

        with Session(engine) as db:
            actions = [r.action for r in db.query(AuditLog).filter_by(memory_id=memory_id).all()]
            assert actions.count(ACTION_PROMOTED) == 1
            assert actions.count(ACTION_DEMOTED) == 1
            assert db.get(MemoryRecord, memory_id).scope == MemoryScopeType.PRIVATE
    finally:
        engine.dispose()


def test_owned_working_note_is_not_recalled_after_verified_forget_and_restart(tmp_path):
    uri = f"sqlite:///{tmp_path / 'forget.sqlite'}"
    engine = create_engine(uri)
    Base.metadata.create_all(engine)
    username = {"X-Agent-Name": "stratex", "X-API-Key": "owned-stratex-scope-fixture"}
    marker = "owned synthetic recall marker green triangle"
    try:
        with Session(engine) as db:
            IdentityService.register_agent(db, "stratex")
            db.commit()
        with local_http_process(tmp_path, uri, "before-erase") as (before, client):
            created = client.post("/v1/memories", headers=username, json={
                "content_text": marker, "memory_type": "working", "source": "owned disposable fixture",
            })
            assert created.status_code == 201, created.text
            memory_id = created.json()["id"]
            route = f"/v1/memories/{memory_id}"
            for _ in range(3):
                recalled = client.post("/v1/memories/query", headers=username, json={"query_text": marker})
                assert recalled.status_code == 200 and marker in recalled.text, recalled.text
            erased = client.post(f"{route}/forget", headers=username)
            assert erased.status_code == 200, erased.text
            body = erased.json()
            assert body["erasure_verified"] is True and body["status"] == "hard_deleted", body
            assert client.get(route, headers=username).status_code == 404
        with local_http_process(tmp_path, uri, "after-erase") as (after, client):
            assert after != before
            assert client.get(route, headers=username).status_code == 404
            recalled = client.post("/v1/memories/query", headers=username, json={"query_text": marker})
            assert recalled.status_code == 200 and marker not in recalled.text, recalled.text
        with Session(engine) as db:
            assert db.get(MemoryRecord, memory_id) is None
    finally:
        engine.dispose()
