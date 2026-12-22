"""Actual auth/ASGI and SQLAlchemy aggregate tests; no provider or worker calls."""
import json
import threading
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import security
from app.api import work_receipt as receipt
from app.database import Base
from app.models import AgentTask, PublishJob, RenderJob, VideoProject


@pytest.fixture
def harness(tmp_path, monkeypatch):
    engine = create_engine("sqlite://", poolclass=StaticPool,
                           connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine, tables=[
        AgentTask.__table__, PublishJob.__table__, RenderJob.__table__, VideoProject.__table__,
    ])
    sessions = sessionmaker(bind=engine)
    settings = SimpleNamespace(app_env="production", api_key="fixture-only",
                               data_dir=tmp_path, worker_required=True,
                               worker_heartbeat_timeout_seconds=30)
    monkeypatch.setattr(receipt, "SessionLocal", sessions)
    monkeypatch.setattr(receipt, "get_settings", lambda: settings)
    monkeypatch.setattr(security, "get_settings", lambda: settings)
    monkeypatch.setattr(receipt, "_inflight", None)
    app = FastAPI()
    app.include_router(receipt.router)
    with TestClient(app) as client:
        client.headers["X-API-Key"] = "fixture-only"
        yield client, sessions, settings, engine
    engine.dispose()


def _heartbeat(settings, state="idle", age=0, **extra):
    updated = datetime.now(timezone.utc) - timedelta(seconds=age)
    path = settings.data_dir / "worker-heartbeat.json"
    path.write_text(json.dumps({"service":"vyralx-worker","state":state,
                               "updated_at":updated.isoformat(),
                               "job":"private-job-label","pid":123456, **extra}))
    return path


def test_idle_snapshot_never_claims_restart_safe(harness):
    client, sessions, settings, engine = harness
    _heartbeat(settings)
    data = client.get("/api/operations/work-receipt").json()
    assert data["status"] == "observed"
    assert data["outstanding_observed_count"] == 0 and data["idle_snapshot_observed"]
    assert data["lease_state"] == "unverified"
    assert data["restart_safe"] is False and data["restart_gate_verified"] is False
    assert set(data["queue_snapshot"]["lanes"]) == {"renders","publishes","agent_tasks","projects"}
    assert "private-job-label" not in str(data) and "123456" not in str(data)


def test_actual_db_counts_are_one_read_only_statement(harness):
    client, sessions, settings, engine = harness
    _heartbeat(settings, state="busy")
    with sessions() as db:
        db.add(RenderJob(asset_id=1,preset="shorts",status="queued"))
        db.add(RenderJob(asset_id=1,preset="shorts",status="running"))
        for status in ("resumable","uploading","pending_approval","unknown-private-status","uncertain","uploaded"):
            db.add(PublishJob(asset_id=1,render_job_id=1,title="private-title",status=status))
        db.add(AgentTask(task_id="private-task",task_type="private-type",status="running"))
        db.add(VideoProject(project_key="private-project",topic="private-topic",status="queued"))
        db.commit()
    statements=[]
    @event.listens_for(engine, "before_cursor_execute")
    def record(conn,cursor,statement,parameters,context,executemany):
        statements.append(statement)
    data=client.get("/api/operations/work-receipt").json()
    lanes=data["queue_snapshot"]["lanes"]
    assert lanes["renders"]["queued"]==1 and lanes["renders"]["running"]==1
    assert [lanes["publishes"][b] for b in ("resumable","uploading","pending_review","unknown","uncertain","terminal")]==[1]*6
    assert lanes["agent_tasks"]["running"]==1 and lanes["projects"]["queued"]==1
    assert data["outstanding_observed_count"]==9 and not data["idle_snapshot_observed"]
    assert len(statements)==1 and statements[0].lstrip().upper().startswith("SELECT")
    for private in ("private-title","private-task","private-type","private-project","private-topic","unknown-private-status","private-job-label"):
        assert private not in str(data)
    assert data["restart_safe"] is False


@pytest.mark.parametrize("case", ["missing","stale","future","malformed","oversize","symlink","stopped"])
def test_worker_heartbeat_cannot_fake_idle(harness, case):
    client, sessions, settings, engine = harness
    path=settings.data_dir/"worker-heartbeat.json"
    if case=="stale": _heartbeat(settings,age=31)
    elif case=="future": _heartbeat(settings,age=-60)
    elif case=="malformed": path.write_text("{bad")
    elif case=="oversize": path.write_text("x"*5000)
    elif case=="symlink":
        source=_heartbeat(settings)
        target=source.with_name("other.json")
        source.rename(target)
        source.symlink_to(target)
    elif case=="stopped": _heartbeat(settings,state="stopped")
    data=client.get("/api/operations/work-receipt").json()
    assert data["outstanding_observed_count"]==0
    assert not data["idle_snapshot_observed"] and not data["restart_safe"]
    assert data["worker"]["fresh"] is (case=="stopped")


def test_auth_and_scope(harness):
    client, sessions, settings, engine = harness
    assert client.get("/api/operations/work-receipt",headers={"X-API-Key":"wrong"}).status_code==401
    assert client.get("/api/operations/work-receipt?project_id=1").status_code==400


def test_db_unavailable_never_zero_fills(harness,monkeypatch):
    client, sessions, settings, engine = harness
    _heartbeat(settings)
    def fail():
        raise RuntimeError("private-database-error")
    monkeypatch.setattr(receipt,"_read_aggregate",fail)
    response=client.get("/api/operations/work-receipt")
    assert response.status_code==503
    data=response.json()
    assert data["reason"]=="aggregate_unavailable"
    assert data["queue_snapshot"] is None and data["outstanding_observed_count"] is None
    assert not data["idle_snapshot_observed"] and not data["restart_safe"]
    assert "private-database-error" not in response.text


def test_pending_read_coalesces_without_cancelling(harness,monkeypatch):
    client, sessions, settings, engine = harness
    started=threading.Event()
    release=threading.Event()
    finished=threading.Event()
    calls=0
    original=receipt._read_aggregate
    def delayed():
        nonlocal calls
        calls+=1
        started.set()
        try:
            assert release.wait(3)
            return original()
        finally:
            finished.set()
    monkeypatch.setattr(receipt,"_read_aggregate",delayed)
    monkeypatch.setattr(receipt,"_READ_BUDGET_SECONDS",0.03)
    try:
        first=client.get("/api/operations/work-receipt")
        assert started.is_set()
        second=client.get("/api/operations/work-receipt")
        assert calls==1 and not finished.is_set()
        for response in (first,second):
            assert response.status_code==503
            assert response.json()["reason"]=="aggregate_read_pending"
            assert response.json()["queue_snapshot"] is None
    finally:
        release.set()
        assert finished.wait(3)


def test_aggregate_compiles_for_oracle_without_row_projection():
    from sqlalchemy.dialects import oracle
    sql = str(receipt._aggregate_statement().compile(dialect=oracle.dialect())).upper()
    assert sql.count("UNION ALL") == 3
    for table in ("RENDER_JOBS", "PUBLISH_JOBS", "AGENT_TASKS", "VIDEO_PROJECTS"):
        assert table in sql
    for private_column in ("TITLE", "INPUT_JSON", "RESULT_JSON", "OUTPUT_PATH"):
        assert private_column not in sql
