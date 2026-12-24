import asyncio
import json
import os
import threading
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from friday.remote.device_pairing import DevicePairingAuthority, DevicePairingDenied
from friday.remote.scoped_device_transport import build_scoped_router
from scripts import laptop_bridge_client as lc

async def owner(x_test_owner: str = Header(default="")):
    if x_test_owner != "fixture-owner":
        raise HTTPException(401)

async def auth(proof, device_id, command, args):
    return proof is marker

marker = object()
H = {"x-test-owner":"fixture-owner"}
DEVICE = "fixture-laptop"

@pytest.fixture
def setup():
    authority = DevicePairingAuthority(resolve_addresses=lambda host:["93.184.216.34"])
    router, transport = build_scoped_router(authority, owner, auth)
    app = FastAPI()
    app.include_router(router)
    with TestClient(app) as c:
        yield c, transport

def pair(c, scopes=["freefall_status","open_app"], apps=["kcalc"]):
    req = {"device_id":DEVICE,"capabilities":scopes,"app_ids":apps}
    assert c.post("/api/laptop/scoped/pairing-code",json=req).status_code == 401
    r=c.post("/api/laptop/scoped/pairing-code",json=req,headers=H)
    assert r.status_code==200, r.text
    code=r.json()["pairing_code"]
    req={"device_id":DEVICE,"pairing_code":code}
    r=c.post("/api/laptop/scoped/pair",json=req)
    assert r.status_code==200
    assert c.post("/api/laptop/scoped/pair",json=req).status_code==401
    return r.json()["device_token"]

def path():
    return "/api/laptop/scoped/connect/"+DEVICE

def frame_from_real_client(lc_policy, command):
    class CapturingSocket:
        async def send(self, raw):
            self.response = json.loads(raw)
    s=CapturingSocket()
    async def run():
        await lc._handle_command(s, asyncio.Lock(), DEVICE, command, lc_policy)
        return s.response
    return asyncio.run(run())

def dispatch_in_thread(c, tr, proof, command, args):
    box={}
    def work():
        try:
            box["value"]=c.portal.call(tr.dispatch,proof,DEVICE,command,args)
        except BaseException as e:
            box["error"]=e
    t=threading.Thread(target=work,daemon=True);t.start()
    return t,box

def test_actual_ws_authority_and_real_client_receipt(setup):
    c,tr=setup
    token=pair(c)
    policy=lc.ScopedLaptopPolicy(DEVICE,app_ids=("kcalc","kate"))
    with c.websocket_connect(path(),headers={"x-friday-device-token":token}) as ws:
        ws.send_json(policy.hello())
        welcome=ws.receive_json()
        assert policy.accept_welcome(welcome)
        assert policy.server_app_ids=={"kcalc"}
        a,b=dispatch_in_thread(c,tr,object(),"open_app",{"app_id":"kcalc"}); a.join(3)
        assert isinstance(b["error"],DevicePairingDenied)
        with patch.object(lc,"_scoped_app_path",return_value="/fixture/kcalc"), patch.object(lc.subprocess,"Popen") as spawn:
            a,b=dispatch_in_thread(c,tr,marker,"open_app",{"app_id":"kcalc"})
            cmd=ws.receive_json()
            assert cmd["command"]=="open_app"
            with patch.dict(os.environ, {"FRIDAY_DEVICE_TOKEN":"fixture-device-secret", "GEMINI_API_KEY":"fixture-api-secret","BROWSER":"unexpected"},clear=False):
                receipt=frame_from_real_client(policy,cmd)
            assert receipt["ok"]
            env=spawn.call_args.kwargs["env"]
            assert not ({"FRIDAY_DEVICE_TOKEN","GEMINI_API_KEY","BROWSER"} & set(env))
            assert spawn.call_args.args[0]==["/fixture/kcalc"]
            ws.send_json(receipt)
            a.join(3)
            assert b["value"]["evidence_class"]=="laptop_client_ack"
            assert b["value"]["effect_verified"] is False
            assert b["value"]["client_reported_ok"] is True
            ws.send_json(receipt)
            with pytest.raises(WebSocketDisconnect):
                ws.receive_json()
    with c.websocket_connect(path(),headers={"x-friday-device-token":token}) as ws:
        ws.send_json(policy.hello())
        with pytest.raises(WebSocketDisconnect):ws.receive_json()

def test_scope_and_revoke(setup):
    c,tr=setup
    token=pair(c)
    policy=lc.ScopedLaptopPolicy(DEVICE,app_ids=("kate",))
    with c.websocket_connect(path(),headers={"x-friday-device-token":token}) as ws:
        ws.send_json(policy.hello()); assert policy.accept_welcome(ws.receive_json())
        assert policy.server_capabilities=={"freefall_status"}
        for command,args in [("open_app",{"app_id":"kate"}),("read_file",{"path":"x"}),("run_shell",{"command":"x"}),("open_url",{"url":"http://127.0.0.1/"})]:
            a,b=dispatch_in_thread(c,tr,marker,command,args); a.join(3)
            assert isinstance(b["error"],DevicePairingDenied)
        assert c.delete("/api/laptop/scoped/devices/"+DEVICE,headers=H).json()["revoked"]
        with pytest.raises(WebSocketDisconnect):ws.receive_json()

def test_broad_credentials_never_fallback(setup):
    c,tr=setup
    token=pair(c)
    with pytest.raises(WebSocketDisconnect):
        with c.websocket_connect(path()+"?token=fixture",headers={"x-friday-device-token":token}): pass
    with pytest.raises(WebSocketDisconnect):
        with c.websocket_connect(path(),headers={"x-friday-api-key":"fixture"}): pass
    with c.websocket_connect(path(),headers={"x-friday-device-token":token}) as ws:
        ws.send_json({"type":"hello"})
        with pytest.raises(WebSocketDisconnect):ws.receive_json()

def test_denied_dns_never_emits_command(setup):
    c,tr=setup
    token=pair(c, ["open_url","freefall_status"], [])
    policy=lc.ScopedLaptopPolicy(DEVICE, allow_browser=True)
    with c.websocket_connect(path(),headers={"x-friday-device-token":token}) as ws:
        ws.send_json(policy.hello()); assert policy.accept_welcome(ws.receive_json())
        tr.authority._resolve_addresses=lambda host:["93.184.216.34","127.0.0.1"]
        a,b=dispatch_in_thread(c,tr,marker,"open_url",{"url":"https://example.com"})
        a.join(3)
        assert isinstance(b["error"],DevicePairingDenied)
        assert not tr.authority._pending
        tr.authority._resolve_addresses=lambda host:["93.184.216.34"]
        with patch.object(lc,"_scoped_public_dns") as dns:
            # The real client gate must repeat DNS; no browser launched.
            args,error=policy.authorize({"type":"command","protocol":"friday-device-v1","device_id":DEVICE,"request_id":"a"*32,"command":"open_url","args":{"url":"https://example.com"}})
            assert error is None and args=={"url":"https://example.com"}
            dns.assert_called_once()


def test_scoped_connect_never_inherits_proxy():
    def fake_connect(uri, additional_headers=None, proxy=True, **kwargs):
        return uri, additional_headers, proxy, kwargs
    token="fdt1."+"a"*43
    with patch.object(lc.websockets,"connect", fake_connect):
        uri,headers,proxy,kwargs=lc._connect(lc._scoped_bridge_url(DEVICE,None),"",device_token=token)
    assert headers=={"X-Friday-Device-Token":token}
    assert proxy is None and kwargs["max_size"]==2**15
    assert "?" not in uri
