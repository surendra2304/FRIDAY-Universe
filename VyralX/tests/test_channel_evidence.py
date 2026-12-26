"""Isolated ASGI and SQLite receipts, with every YouTube request mocked."""
from datetime import datetime, timezone
from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import security
from app.api import channel_evidence
from app.database import Base
from app.models import PublishJob, VideoMetric
from app.main import app as mounted_app

C = "UC" + "a" * 22
D = "UC" + "b" * 22
A = "a" * 11
B = "b" * 11


@pytest.fixture
def harness(monkeypatch):
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine, tables=[VideoMetric.__table__, PublishJob.__table__])
    settings = SimpleNamespace(app_env="production", api_key="fixture-auth", youtube_data_api_key="fixture-data", youtube_channel_id=C)
    monkeypatch.setattr(security, "get_settings", lambda: settings)
    monkeypatch.setattr(channel_evidence, "get_settings", lambda: settings)
    application = FastAPI()
    application.include_router(channel_evidence.router)
    def db():
        with Session(engine) as session:
            yield session
    application.dependency_overrides[channel_evidence.get_db] = db
    calls = []
    responders = []
    original = httpx.Client
    def fake(req):
        assert req.method == "GET"
        assert req.url.host == "www.googleapis.com"
        assert req.headers["x-goog-api-key"] == "fixture-data"
        assert "key" not in req.url.params
        calls.append(req)
        item = responders.pop(0)
        if isinstance(item, Exception):
            raise item
        status, payload = item
        return httpx.Response(status, json=payload)
    monkeypatch.setattr(channel_evidence.httpx, "Client", lambda **kw: original(transport=httpx.MockTransport(fake), **kw))
    # TestClient subclasses original httpx.Client, not the replaced factory.
    with TestClient(application) as client:
        client.headers["X-API-Key"] = "fixture-auth"
        yield client, settings, engine, calls, responders
    engine.dispose()


def _stats(channel=C, hidden=False):
    return (200, {"items": [{"id":channel,"statistics":{"videoCount":"9","viewCount":"64","subscriberCount":"1","hiddenSubscriberCount":hidden}}]})


def _videos(*pairs):
    return (200, {"items":[{"id":v,"snippet":{"channelId":c}} for v,c in pairs]})


def _add_metrics(engine, *ids):
    with Session(engine) as db:
        for vid in ids:
            db.add(VideoMetric(publish_job_id=0,youtube_video_id=vid,view_count=2,like_count=1,comment_count=0))
        db.commit()


def _channel(client):
    response = client.get("/api/analytics/channel-current")
    assert response.status_code == 200
    return response.json()


def test_configured_scope_and_public_counts(harness):
    client,s,engine,calls,responses=harness
    responses.append(_stats())
    result=_channel(client)
    assert result["status"]=="ok"
    assert result["channel_basis"]=="configured_channel"
    assert result["owner_identity_verified"] is False
    assert (result["public_video_count"],result["channel_view_count"],result["subscriber_count"])==(9,64,1)
    assert datetime.fromisoformat(result["checked_at"]).tzinfo
    assert len(calls)==1 and calls[0].url.params["id"]==C
    assert "fixture-data" not in str(result)


def test_auth_and_no_caller_scope(harness):
    client,s,engine,calls,r=harness
    assert client.get("/api/analytics/channel-current",headers={"X-API-Key":"wrong"}).status_code==401
    assert client.get("/api/analytics/publish-ledger",headers={"X-API-Key":"wrong"}).status_code==401
    assert client.get("/api/analytics/channel-current?id=abc").status_code==400
    assert not calls


def test_tracked_scope_requires_complete_same_channel(harness):
    client,s,e,calls,r=harness
    s.youtube_channel_id=""
    _add_metrics(e,A,B)
    r.extend([_videos((A,C),(B,C)),_stats()])
    result=_channel(client)
    assert result["status"]=="ok" and result["channel_basis"]=="tracked_video_channel"
    assert result["owner_identity_verified"] is False
    assert len(calls)==2


@pytest.mark.parametrize("pairs,reason",[
    (((A,C),(B,D)),"mixed_tracked_channels"),
    (((A,C),),"tracked_channel_evidence_incomplete"),
    (((A,C),(A,C)),"tracked_channel_evidence_incomplete"),
])
def test_no_guessing_channel(harness,pairs,reason):
    client,s,e,calls,r=harness
    s.youtube_channel_id=""
    _add_metrics(e,A,B)
    r.append(_videos(*pairs))
    result=_channel(client)
    assert result["reason"]==reason and result["channel_view_count"] is None
    assert len(calls)==1


def test_empty_without_config_does_not_contact_provider(harness):
    client,s,e,calls,r=harness
    s.youtube_channel_id=""
    assert _channel(client)["reason"]=="no_tracked_source_channel"
    assert not calls


@pytest.mark.parametrize("reply,reason",[
    ((404,{}),"provider_not_found"),
    ((200,{"items":[]}),"provider_not_found"),
    (httpx.ReadTimeout("sensitive fixture"),"provider_timeout"),
    (_stats(D),"invalid_provider_response"),
    ((401,{}),"provider_http_error"),
])
def test_unavailable_never_zero_fills(harness,reply,reason):
    client,s,e,calls,r=harness
    r.append(reply)
    result=_channel(client)
    assert result["reason"]==reason and result["status"]=="unavailable"
    assert result["public_video_count"] is None and result["checked_at"] is None
    assert "sensitive fixture" not in str(result)


def test_hidden_subscribers(harness):
    client,s,e,calls,r=harness
    r.append(_stats(hidden=True))
    result=_channel(client)
    assert result["status"]=="ok" and result["subscriber_count"] is None and result["subscriber_count_hidden"]


def test_unconfigured_key(harness):
    client,s,e,calls,r=harness
    s.youtube_data_api_key=""
    assert _channel(client)["reason"]=="data_api_key_unconfigured"
    assert not calls


def test_historical_ledger_is_not_channel_count(harness):
    client,s,e,calls,r=harness
    with Session(e) as db:
        for status,vid,privacy in [("uploaded",A,"private"),("uploaded",A,"public"),("uploaded",B,"public"),("pending_approval","","private")]:
            db.add(PublishJob(asset_id=1,render_job_id=1,title="fixture",status=status,youtube_video_id=vid,privacy_status=privacy,completed_at=datetime(2026,1,1,tzinfo=timezone.utc)))
        db.commit()
    result=client.get("/api/analytics/publish-ledger").json()
    assert result["source"]=="stored_publish_jobs"
    assert [result[k] for k in ("total_jobs","uploaded_jobs","distinct_uploaded_video_ids","uploaded_public_jobs")]==[4,3,2,2]
    assert result["current_channel_count_verified"] is False
    assert result["latest_upload_completed_at"].startswith("2026-01-01")
    assert not calls

def test_concurrent_read_busy(harness):
    client,s,e,calls,r=harness
    assert channel_evidence._CHANNEL_GATE.acquire(blocking=False)
    try:
        assert _channel(client)["reason"]=="channel_read_busy"
        assert not calls
    finally:
        channel_evidence._CHANNEL_GATE.release()



def test_mounted_entrypoint_friday_header_and_readonly_scope(harness, monkeypatch):
    _, s, engine, calls, responses = harness

    def fixture_db():
        with Session(engine) as session:
            yield session

    monkeypatch.setitem(mounted_app.dependency_overrides, channel_evidence.get_db, fixture_db)
    # No lifespan startup: only exercise the actual mounted HTTP routes.
    full = TestClient(mounted_app)
    try:
        assert full.get("/api/analytics/channel-current").status_code == 401
        assert full.get("/api/analytics/publish-ledger").status_code == 401
        assert not calls
        header = {"X-FRIDAY-API-Key": "fixture-auth"}
        responses.append(_stats())
        channel = full.get("/api/analytics/channel-current", headers=header)
        assert channel.status_code == 200
        assert channel.json()["channel_view_count"] == 64
        assert channel.json()["owner_identity_verified"] is False
        assert len(calls) == 1
        ledger = full.get("/api/analytics/publish-ledger", headers=header)
        assert ledger.status_code == 200
        assert ledger.json()["total_jobs"] == 0
        assert ledger.json()["current_channel_count_verified"] is False
        assert full.post("/api/analytics/channel-current", headers=header).status_code == 405
        assert full.post("/api/analytics/publish-ledger", headers=header).status_code == 405
        assert len(calls) == 1
    finally:
        full.close()
