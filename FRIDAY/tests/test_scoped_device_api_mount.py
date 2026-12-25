"""Actual default-off API mount, local signed device admission and worker-to-paired-socket fixture."""
import asyncio
import importlib.util
import json
import os
import subprocess
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from friday.api import server
from friday.remote import device_pairing
from friday.remote.device_api_mount import mount_scoped_device_api
from friday.remote.voice_device_actions import verify_worker_device_metadata

BASE="/api/laptop/scoped"
DEVICE="fixture-laptop"
CONTROL="fixture-explicit-owner-key-123456789"
KEY="fixture-distinct-scoped-device-action-signing-123456"
WORKER="fixture-distinct-local-device-transport-key-123456"
LK="fixture-livekit-key"
LK_SECRET="fixture-livekit-secret-123456789"
H={"x-friday-api-key":CONTROL,"Origin":"https://fixture.invalid"}
W={"x-friday-device-worker-token":WORKER,"Origin":"http://127.0.0.1:10000"}
ENV={"FRIDAY_SCOPED_DEVICE_API_ENABLED":"1","FRIDAY_VOICE_DEVICE_ACTION_ENABLED":"1",
     "FRIDAY_VOICE_DEVICE_SIGNING_KEY":KEY,"FRIDAY_VOICE_DEVICE_WORKER_TOKEN":WORKER,
     "FRIDAY_VOICE_BRIDGE_SIGNING_KEY":"fixture-other-private-read-signing-key-123456",
     "LIVEKIT_API_KEY":LK,"LIVEKIT_API_SECRET":LK_SECRET,"LIVEKIT_URL":"https://fixture.invalid"}
CODE={"device_id":DEVICE,"capabilities":["open_app"],"app_ids":["kcalc"]}

@pytest.fixture
def mounted(monkeypatch):
    monkeypatch.setattr(server,"_control_secret",lambda:CONTROL)
    monkeypatch.setattr(server,"_origin_allowed",lambda origin,request:origin=="https://fixture.invalid")
    app=FastAPI()
    result=mount_scoped_device_api(app,env=ENV,owner_secret=CONTROL,
        owner_dependency=server._require_private_history_access,resolve_addresses=lambda host:["93.184.216.34"])
    assert result is not None
    return app,result


@pytest.mark.parametrize("change",[
    {"FRIDAY_SCOPED_DEVICE_API_ENABLED":"0"},
    {"FRIDAY_VOICE_DEVICE_ACTION_ENABLED":"0"},
    {"FRIDAY_VOICE_DEVICE_SIGNING_KEY":CONTROL},
    {"FRIDAY_VOICE_DEVICE_WORKER_TOKEN":CONTROL},
    {"FRIDAY_VOICE_DEVICE_WORKER_TOKEN":KEY},
    {"FRIDAY_VOICE_DEVICE_SIGNING_KEY":"fixture-other-private-read-signing-key-123456"},
    {"FRIDAY_VOICE_DEVICE_WORKER_TOKEN":LK_SECRET},
    {"LIVEKIT_URL":"wss://fixture.invalid?key=bad"},
    {"LIVEKIT_URL":"wss://user:password@fixture.invalid"},
    {"LIVEKIT_URL":"ws://fixture.invalid"},
    {"LIVEKIT_URL":"wss://fixture.invalid/other"},
])
def test_actual_defaultoff_config_denies_without_mount(change):
    app=FastAPI()
    assert mount_scoped_device_api(app,env={**ENV,**change},owner_secret=CONTROL,
        owner_dependency=server._require_private_history_access) is None
    assert not any(path.startswith(BASE) for path in app.openapi()["paths"])
    assert TestClient(app).get(BASE+"/devices").status_code==404


def test_normal_api_import_disabled_and_duplicate_mount_denied(mounted):
    assert not any(path.startswith(BASE) for path in server.app.openapi()["paths"])
    app,_=mounted
    with pytest.raises(RuntimeError,match="already mounted"):
        mount_scoped_device_api(app,env=ENV,owner_secret=CONTROL,
            owner_dependency=server._require_private_history_access)


def pairing(c):
    req=c.post(BASE+"/pairing-code",headers=H,json=CODE)
    assert req.status_code==200,req.text
    code=req.json()["pairing_code"]
    resp=c.post(BASE+"/pair",json={"device_id":DEVICE,"pairing_code":code})
    assert resp.status_code==200,resp.text
    assert c.post(BASE+"/pair",json={"device_id":DEVICE,"pairing_code":code}).status_code==401
    return resp.json()["device_token"]


def test_expired_pairing_code_and_unauthorized_owner(mounted,monkeypatch):
    app,_=mounted
    now=[1000]
    monkeypatch.setattr(device_pairing,"_now",lambda supplied=None:now[0] if supplied is None else supplied)
    with TestClient(app,client=("127.0.0.1",50000)) as c:
        for headers in ({}, {"x-friday-control-token":"synthetic", "Origin":H["Origin"]},
             {**H,"x-friday-owner-read-token":"synthetic"},
             {**H,"Authorization":"Bearer "+CONTROL},
             {**H,"Origin":"https://other.invalid"}):
            assert c.post(BASE+"/pairing-code",headers=headers,json=CODE).status_code in (401,403)
        assert c.post(BASE+"/voice/token",headers=H,json={"device_id":DEVICE}).status_code==403
        request=c.post(BASE+"/pairing-code",headers=H,json=CODE)
        assert request.status_code==200
        now[0]+=3600
        assert c.post(BASE+"/pair",json={"device_id":DEVICE,"pairing_code":request.json()["pairing_code"]}).status_code==401


def _fixture_module(name,env):
    path=Path(os.environ[env])
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    spec.loader.exec_module(module)
    return module


class Events:
    def __init__(self,**kw):
        self.__dict__.update(kw)
        self.callbacks={}
    def on(self,name,handler=None):
        def register(fn):
            self.callbacks[name]=fn
            return fn
        return register(handler) if handler is not None else register
    def emit(self,name,*args):
        self.callbacks[name](*args)


def test_actual_worker_to_mounted_api_and_mock_client_receipt(mounted):
    app,(_,_,actions)=mounted
    # Native CI pins the actual deployed worker adapter and prior reviewed
    # scoped desktop client, not a rewritten protocol or real desktop action.
    worker=_fixture_module("_actual_device_worker","FRIDAY_DEVICE_WORKER_FIXTURE")
    lc=_fixture_module("_actual_device_client","FRIDAY_DEVICE_CLIENT_FIXTURE")
    with TestClient(app,client=("127.0.0.1",50000)) as c:
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEVICE,app_ids=("kcalc",),allow_browser=False)
        with c.websocket_connect(BASE+"/connect/"+DEVICE,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello())
            assert policy.accept_welcome(ws.receive_json())
            with c.websocket_connect(BASE+"/connect/"+DEVICE,headers={"x-friday-device-token":token}) as duplicate:
                duplicate.send_json(policy.hello())
                with pytest.raises(WebSocketDisconnect):
                    duplicate.receive_json()
            response=c.post(BASE+"/voice/token",headers=H,json={"device_id":DEVICE})
            assert response.status_code==200,response.text
            issued=response.json()
            claims=jwt.decode(issued["token"],LK_SECRET,algorithms=["HS256"],issuer=LK,options={"verify_aud":False})
            grant=claims["video"]
            assert grant["canPublishSources"]==["microphone"] and grant["canPublishData"] is False
            assert grant["canUpdateOwnMetadata"] is False and grant["room"]==issued["room"]
            _,scope=verify_worker_device_metadata(KEY,claims["metadata"],room=issued["room"],identity=issued["identity"])
            assert scope["app_ids"]==["kcalc"] and scope["capabilities"]==["open_app"]
            peer=SimpleNamespace(identity=issued["identity"],sid="PA_fixture",metadata=claims["metadata"])
            room=Events(name=issued["room"],remote_participants={peer.identity:peer})
            session=Events()
            results={}
            calls=[]
            async def handler(req):
                calls.append(req)
                assert str(req.url)==worker.LoopbackDeviceActionTransport.URL
                r=await asyncio.to_thread(c.post,BASE+"/voice/action",json=json.loads(req.content),headers=dict(req.headers))
                return httpx.Response(r.status_code,content=r.content)
            async def run():
                async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
                    send=worker.LoopbackDeviceActionTransport(enabled=True,worker_token=WORKER,client=http)
                    ctl=worker.WorkerDeviceActionSession(room,lambda:session,send,enabled=True,key=KEY)
                    ctl.attach_room();ctl.attach_session(session)
                    text="Open KCalc"
                    intent={"action":"open_app","arguments":{"app_id":"kcalc"}}
                    assert (await ctl.execute(text,intent,session))["status"]=="denied"
                    session.emit("user_input_transcribed",SimpleNamespace(transcript=text,is_final=True))
                    results["ack"]=await ctl.execute(text,intent,session)
                    assert (await ctl.execute(text,intent,session))["status"]=="denied"
            thread=threading.Thread(target=lambda:asyncio.run(run()),daemon=True)
            thread.start()
            cmd=ws.receive_json()
            assert cmd["command"]=="open_app" and cmd["args"]=={"app_id":"kcalc"}
            class Capture:
                async def send(self,raw):self.result=json.loads(raw)
            socket=Capture()
            async def acknowledge():
                await lc._handle_command(socket,asyncio.Lock(),DEVICE,cmd,policy)
            with patch.object(lc,"_scoped_app_path",return_value="/fixture/kcalc"),patch.object(lc.subprocess,"Popen") as launch:
                asyncio.run(acknowledge())
                assert launch.call_args.args[0]==["/fixture/kcalc"]
            ws.send_json(socket.result)
            thread.join(5)
            assert not thread.is_alive() and len(calls)==1
            assert results["ack"]["status"]=="client_acknowledged"
            assert results["ack"]["client_reported_ok"] is True
            assert results["ack"]["effect_verified"] is False
            proof=calls[0].headers["x-friday-device-voice-proof"]
            action=json.loads(calls[0].content)
            assert c.post(BASE+"/voice/action",headers={**W,"x-friday-device-voice-proof":proof},json=action).status_code==403
            assert c.post(BASE+"/voice/action",headers={"Origin":W["Origin"],"x-friday-device-voice-proof":proof},json=action).status_code==403
            assert c.delete(BASE+"/voice/enroll/"+issued["session_id"],headers=H).json()["revoked"]
