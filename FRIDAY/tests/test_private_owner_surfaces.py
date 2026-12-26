"""Hermetic actual ASGI private surfaces; no live action or data."""
from types import SimpleNamespace
from unittest.mock import AsyncMock
import sys
import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect
from friday.api import server, activity_stream
from friday.workflows import rsvp

KEY = "synthetic-private-owner-key"
ORIGIN = "http://testserver"

@pytest.fixture
def scoped(monkeypatch, tmp_path):
    monkeypatch.setattr(server, "_control_secret", lambda: KEY)
    monkeypatch.setattr(rsvp, "SESSION_DIR", tmp_path / "rsvp")
    # Never invoke the actual fleet halt implementation.
    halt = AsyncMock(return_value=True)
    monkeypatch.setitem(sys.modules, "mesh.fleet_orchestrator",
                        SimpleNamespace(fleet_orchestrator=SimpleNamespace(emergency_halt=halt)))
    from friday.autonomous.controller import autonomous_controller
    monkeypatch.setattr(autonomous_controller, "action_history", [])
    return TestClient(server.app, raise_server_exceptions=False), halt

@pytest.mark.parametrize("method,path",[
    ("GET","/api/autonomous/history"),
    ("POST","/api/autonomous/emergency-halt?agent=synthetic"),
    ("GET","/api/tasks/timeline"),
    ("GET","/api/memory/browser"),
    ("GET","/api/owner/preferences"),
    ("POST","/api/owner/preferences"),
    ("POST","/api/rsvp/start"),
    ("POST","/api/rsvp/control"),
    ("GET","/api/rsvp/status/synthetic"),
    ("GET","/api/rsvp/session/synthetic"),
    ("GET","/api/private/activity-session"),
])
def test_no_unauth_private_surfaces(scoped, method, path):
    client, halt = scoped
    legacy, _ = server._mint_control_token(KEY)
    for headers in [{}, {"Origin":ORIGIN}, {"X-FRIDAY-API-Key":"bad"},
                    {"X-FRIDAY-Control-Token":legacy}, {"Authorization":"Bearer "+legacy}]:
        res=client.request(method,path,headers=headers)
        assert res.status_code==401, (path, res.status_code)
        assert "no-store" in res.headers.get("cache-control","")
    assert halt.await_count==0
    assert not rsvp.SESSION_DIR.exists()

def test_owner_halt_and_reading_session_synthetic_only(scoped):
    client, halt=scoped
    h={"X-FRIDAY-API-Key":KEY}
    assert client.post("/api/autonomous/emergency-halt?agent=synthetic",headers=h).json()["status"]=="HALTED"
    halt.assert_awaited_once_with("synthetic")
    start=client.post("/api/rsvp/start",headers=h,json={"text":"synthetic input for tests"})
    assert start.status_code==200 and start.json()["ok"]
    sid=start.json()["session_id"]
    assert client.get("/api/rsvp/session/"+sid,headers=h).json()["words"]
    assert client.get("/api/rsvp/session/"+sid).status_code==401
    assert client.post("/api/rsvp/control",headers=h,json={"session_id":sid,"action":"pause"}).json()["paused"]

def mint(client):
    res=client.get("/api/private/activity-session",headers={"X-FRIDAY-API-Key":KEY,
                         "X-FRIDAY-Activity-Origin":ORIGIN})
    assert res.status_code==200
    assert "no-store" in res.headers["cache-control"]
    return res.json()["token"]

def test_websocket_protocol_scope_expiry_legacy_and_rotation(scoped, monkeypatch):
    client,_=scoped
    token=mint(client)
    legacy,_=server._mint_control_token(KEY)
    def refused(protocols=None, origin=ORIGIN, path="/api/ws/activity"):
        with pytest.raises(WebSocketDisconnect):
            with client.websocket_connect(path,subprotocols=protocols,headers={"Origin":origin}):
                pytest.fail("untrusted activity connected")
        assert activity_stream.client_count()==0
    refused()
    refused(["friday-private-activity",legacy])
    refused(["friday-private-activity",token],origin="https://foreign.invalid")
    refused(path="/api/ws/activity?token="+token)
    refused(["friday-private-activity",f"fas1.1.{server._activity_signature(KEY,1,ORIGIN)}"])
    with client.websocket_connect("/api/ws/activity",subprotocols=["friday-private-activity",token],headers={"Origin":ORIGIN}) as ws:
        assert ws.accepted_subprotocol=="friday-private-activity"
        ws.send_json({"type":"ping"})
        assert ws.receive_json()["type"]=="pong"
    assert activity_stream.client_count()==0
    monkeypatch.setattr(server,"_control_secret",lambda:"rotated-private-owner-key")
    refused(["friday-private-activity",token])

@pytest.mark.asyncio
async def test_broadcast_rejects_expired_owner_session():
    ws=SimpleNamespace()
    # Hashable synthetic peer; no network, no real activity.
    class Sink:
        send_json=AsyncMock()
        close=AsyncMock()
    sink=Sink()
    activity_stream.register(sink,authorized=lambda:False)
    await activity_stream.broadcast({"directive":"synthetic private event"})
    sink.send_json.assert_not_awaited()
    sink.close.assert_awaited_once()
    assert activity_stream.client_count()==0
