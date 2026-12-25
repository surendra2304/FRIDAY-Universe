"""Native JWT, actual mounted auth routes and mocked RTC event lifecycle."""
import asyncio
import json
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import jwt
import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

from friday.remote.device_pairing import DevicePairingAuthority
from friday.remote.voice_device_actions import build_voice_device_candidate, verify_worker_device_metadata
from friday.remote.device_action_admission import ActionRoomTokenIssuer, make_device_worker_dependency
from friday.voice.device_action_worker import WorkerDeviceActionSession, LoopbackDeviceActionTransport
from scripts import laptop_bridge_client as lc

KEY = "fixture-dedicated-device-action-signing-key-123456"
WORKER = "fixture-dedicated-worker-transport-0123456789"
API_KEY, API_SECRET = "fixture-livekit-key", "fixture-livekit-signing-secret-123456"
DEV = "fixture-laptop"
P = "/api/laptop/scoped"
ORIGIN = "http://127.0.0.1:10000"
H = {"x-test-owner": "owner-fixture"}


async def owner(x_test_owner: str = Header(default="")):
    if x_test_owner != "owner-fixture":
        raise HTTPException(401)


def setup(enabled=True, issuer_enabled=True):
    authority = DevicePairingAuthority(resolve_addresses=lambda host: ["93.184.216.34"])
    issuer = ActionRoomTokenIssuer(enabled=issuer_enabled, signing_key=KEY,
                                   api_key=API_KEY, api_secret=API_SECRET,
                                   server_url="wss://fixture.invalid")
    worker = make_device_worker_dependency(enabled=enabled, signing_key=KEY, worker_token=WORKER)
    router, _, actions = build_voice_device_candidate(authority, owner, worker, KEY,
                                                      enabled=enabled, rtc_token_issuer=issuer)
    app = FastAPI()
    app.include_router(router)
    return app, actions


def pairing(c):
    response = c.post(P+"/pairing-code", headers=H, json={"device_id": DEV,
        "capabilities": ["open_app", "open_url"], "app_ids": ["kcalc"]})
    assert response.status_code == 200,response.text
    response = c.post(P+"/pair", json={"device_id": DEV, "pairing_code":response.json()["pairing_code"]})
    assert response.status_code == 200,response.text
    return response.json()["device_token"]


def test_actual_action_room_jwt_scope_and_owner_auth():
    app, actions = setup()
    with TestClient(app, client=("127.0.0.1",50000)) as c:
        assert c.post(P+"/voice/token",json={"device_id":DEV}).status_code==401
        assert c.post(P+"/voice/token",headers=H,json={"device_id":DEV}).status_code==403
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
        with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello());assert policy.accept_welcome(ws.receive_json())
            assert c.post(P+"/voice/token",headers=H,json={"device_id":DEV,"room":"forged"}).status_code==422
            response=c.post(P+"/voice/token",headers=H,json={"device_id":DEV})
            assert response.status_code==200,response.text
            assert "no-store" in response.headers["cache-control"]
            admission=response.json()
            claims=jwt.decode(admission["token"],API_SECRET,algorithms=["HS256"],issuer=API_KEY,
                              options={"verify_aud":False})
            assert claims["sub"]==admission["identity"]
            assert claims["video"]["room"]==admission["room"]
            assert claims["video"]["roomJoin"] is True
            assert claims["video"].get("canUpdateOwnMetadata") is False
            assert claims["exp"] <= admission["expires_at"]+1
            legacy, scope=verify_worker_device_metadata(KEY,claims["metadata"],
                  room=admission["room"],identity=admission["identity"])
            assert scope["device_id"]==DEV and scope["app_ids"]==["kcalc"]
            assert scope["capabilities"]==["open_app","open_url"]
            assert "worker_metadata" not in admission and "metadata" not in admission


def test_default_off_or_token_issuer_failure_revokes_enrollment():
    for enabled,issuer_enabled in ((False,True),(True,False)):
        app,actions=setup(enabled,issuer_enabled)
        with TestClient(app,client=("127.0.0.1",50000)) as c:
            token=pairing(c)
            policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
            with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
                ws.send_json(policy.hello());assert policy.accept_welcome(ws.receive_json())
                assert c.post(P+"/voice/token",headers=H,json={"device_id":DEV}).status_code==403
                assert not actions._enrolled and not actions.registry._sessions


@pytest.mark.parametrize("host,headers",[
    ("198.51.100.1",{"origin":ORIGIN,"x-friday-device-worker-token":WORKER}),
    ("127.0.0.1",{"origin":"https://fixture.invalid","x-friday-device-worker-token":WORKER}),
    ("127.0.0.1",{"origin":ORIGIN,"x-friday-device-worker-token":"bad"}),
    ("127.0.0.1",{"origin":ORIGIN,"x-friday-device-worker-token":WORKER,"x-friday-api-key":"owner"}),
])
def test_dedicated_worker_transport_denies_before_action(host,headers):
    app,actions=setup()
    action=Mock(side_effect=AssertionError("unverified transport reached action"))
    actions.dispatch=action
    with TestClient(app,client=(host,50000)) as c:
        response=c.post(P+"/voice/action",headers={**headers,"x-friday-device-voice-proof":"fixture"},
          json={"device_id":DEV,"transcript":"open kcalc","intent":{"action":"open_app","arguments":{"app_id":"kcalc"}}})
        assert response.status_code==403
        action.assert_not_called()


class Events:
    def __init__(self, **values):
        self.__dict__.update(values)
        self.callbacks={}
    def on(self,name,handler=None):
        def register(callback):
            self.callbacks[name]=callback
            return callback
        return register(handler) if handler is not None else register
    def emit(self,name,*args):
        self.callbacks[name](*args)


def test_real_final_callback_pairing_scope_and_fixed_loopback_transport():
    app,actions=setup()
    with TestClient(app,client=("127.0.0.1",50000)) as c:
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
        with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello());assert policy.accept_welcome(ws.receive_json())
            enrollment=c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV}).json()
            peer=SimpleNamespace(identity=enrollment["identity"],sid="PA_fixture",
                                 metadata=enrollment["worker_metadata"])
            room=Events(name=enrollment["room"],remote_participants={peer.identity:peer})
            old,current=Events(),Events()
            state={"session":old}
            calls=[]
            async def handler(request):
                calls.append(request)
                assert str(request.url)==LoopbackDeviceActionTransport.URL
                assert request.headers["x-friday-device-worker-token"]==WORKER
                return httpx.Response(200,json={"device_id":DEV,"command":"open_app","request_id":"fixture",
                    "acknowledged":True,"client_reported_ok":True,"effect_verified":False,"automatic_retry":False})
            async def go():
                async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                    send=LoopbackDeviceActionTransport(enabled=True,worker_token=WORKER,client=client)
                    ctl=WorkerDeviceActionSession(room,lambda:state["session"],send,enabled=True,key=KEY)
                    ctl.attach_room();ctl.attach_session(old)
                    req="open kcalc";intent={"action":"open_app","arguments":{"app_id":"kcalc"}}
                    old.emit("user_input_transcribed",SimpleNamespace(transcript=req,is_final=True))
                    state["session"]=current;ctl.attach_session(current)
                    old.emit("user_input_transcribed",SimpleNamespace(transcript=req,is_final=True))
                    assert (await ctl.execute(req,intent,current))["status"]=="denied"
                    current.emit("user_input_transcribed",SimpleNamespace(transcript=req,is_final=True))
                    current.emit("user_input_transcribed",SimpleNamespace(transcript="don't",is_final=False))
                    assert (await ctl.execute(req,intent,current))["status"]=="denied"
                    current.emit("user_input_transcribed",SimpleNamespace(transcript=req,is_final=True))
                    assert (await ctl.execute(req,intent,current))["status"]=="client_acknowledged"
                    assert (await ctl.execute(req,intent,current))["status"]=="denied"
                    current.emit("user_input_transcribed",SimpleNamespace(transcript=req,is_final=True))
                    room.emit("participant_metadata_changed",peer)
                    assert (await ctl.execute(req,intent,current))["status"]=="denied"
                    assert len(calls)==1
            asyncio.run(go())
