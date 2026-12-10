"""A test worker exits after real score commit and before sending an HTTP reply."""
from contextlib import contextmanager
import os
from pathlib import Path
import socket
import subprocess
import sys
from time import monotonic, sleep

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from cortex_api import db_models as models

WORKER = r"""
import importlib, os, socket, sys
from fastapi import FastAPI, Request
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
import uvicorn

crm = importlib.import_module("cortex_api.enhanced_crm")
engine = create_async_engine(os.environ["CORTEX_FIXTURE_DB"])
sessions = async_sessionmaker(engine, expire_on_commit=False)
app = FastAPI()
app.include_router(crm.router)

async def identity(request: Request):
    return {"tenant_id": request.headers["X-Fixture-Tenant"]}

async def session():
    async with sessions() as db:
        yield db

for route in crm.router.routes:
    for dep in getattr(getattr(route, "dependant", None), "dependencies", ()):
        if dep.name == "user":
            app.dependency_overrides[dep.call] = identity
app.dependency_overrides[crm.get_db_session] = session

if os.environ["CORTEX_FIXTURE_DROP"] == "1":
    @app.middleware("http")
    async def exit_before_reply(request, call_next):
        response = await call_next(request)
        if request.url.path == "/api/v1/leads/score" and response.status_code == 200:
            os._exit(23)
        return response

listener = socket.socket(fileno=int(sys.argv[1]))
uvicorn.Server(uvicorn.Config(app, log_level="error", lifespan="off", ws="none")).run(sockets=[listener])
"""


@contextmanager
def server(tmp_path, db, fault):
    env = {
        "PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path),
        "PYTHONPATH": os.pathsep.join(p for p in sys.path if p),
        "APP_ENV": "testing", "DATABASE_URL": db,
        "CORTEX_FIXTURE_DB": db, "CORTEX_FIXTURE_DROP": str(int(fault)),
    }
    with socket.socket() as listener, (tmp_path / f"cortex-{fault}.log").open("wb") as log:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        proc = subprocess.Popen(
            [sys.executable, "-c", WORKER, str(listener.fileno())], env=env, cwd=tmp_path,
            pass_fds=(listener.fileno(),), stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            # Drop our copy so requests to a dead worker cannot silently
            # connect to an inherited socket still owned by the parent.
            port = listener.getsockname()[1]
            listener.close()
            with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=2) as client:
                deadline = monotonic() + 10
                while monotonic() < deadline and proc.poll() is None:
                    try:
                        ready = client.get("/openapi.json").status_code == 200
                    except httpx.TransportError:
                        ready = False
                    if ready:
                        break
                    sleep(0.025)
                else:
                    raise AssertionError((tmp_path / f"cortex-{fault}.log").read_text())
                yield proc, client
                return
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=3)


@pytest.mark.asyncio
async def test_score_receipt_survives_worker_exit_before_http_reply(tmp_path: Path):
    db = f"sqlite+aiosqlite:///{tmp_path / 'owned-cortex.sqlite'}"
    engine = create_async_engine(db)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    route = "/api/v1/leads/score"
    payload = {"lead_id": "owned-lead", "demo_requests": 3}
    headers = {"X-Fixture-Tenant": "owned-tenant", "Idempotency-Key": "owned-key"}
    try:
        async with engine.begin() as conn:
            await conn.run_sync(models.LeadModel.metadata.create_all, tables=[
                models.ProfileModel.__table__, models.LeadModel.__table__, models.LeadScoreHistoryModel.__table__,
            ])
        async with sessions() as session:
            session.add(models.LeadModel(id="owned-lead", tenant_id="owned-tenant"))
            await session.commit()
        with server(tmp_path, db, True) as (first, client):
            with pytest.raises(httpx.RemoteProtocolError):
                client.post(route, json=payload, headers=headers)
            assert first.wait(timeout=3) == 23
        async with sessions() as session:
            rows = await session.execute(select(models.LeadScoreHistoryModel))
            original = rows.scalar_one()
            original_id = original.id
        with server(tmp_path, db, False) as (second, client):
            assert second.pid != first.pid
            replay = client.post(route, json=payload, headers=headers)
            assert replay.status_code == 200
            assert replay.json()["score_receipt_id"] == original_id
            result = client.get("/api/v1/leads/owned-lead/follow-up", headers=headers)
            assert result.status_code == 200 and result.json()["score_receipt_id"] == original_id
        async with sessions() as session:
            ids = (await session.execute(select(models.LeadScoreHistoryModel.id))).scalars().all()
            assert ids == [original_id]
    finally:
        await engine.dispose()
