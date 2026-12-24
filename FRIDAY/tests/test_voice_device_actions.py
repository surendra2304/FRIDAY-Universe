"""Actual isolated HTTP/WebSocket proof -> paired client -> receipt regression."""
import asyncio
import json
import threading
from unittest.mock import patch
import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient
from friday.remote.device_pairing import DevicePairingAuthority, DevicePairingDenied
from friday.remote.voice_device_actions import build_voice_device_candidate, make_worker_action_assertion, exact_voice_action_message
from friday.voice.owner_session import make_voice_bridge_assertion, VoiceOwnerSessionRegistry, VoiceOwnerDenied
from scripts import laptop_bridge_client as lc

KEY="fixture-dedicated-device-action-signing-key-123456"
DEV="fixture-laptop"
H={"x-test-owner":"fixture-owner"}
WORK={"x-test-worker":"fixture-worker"}
P="/api/laptop/scoped"
async def owner(x_test_owner:str=Header(default="")):
    if x_test_owner!="fixture-owner": raise HTTPException(401)
async def worker(x_test_worker:str=Header(default="")):
    if x_test_worker!="fixture-worker": raise HTTPException(401)

def setup(enabled=True):
    authority=DevicePairingAuthority(resolve_addresses=lambda host:["93.184.216.34"])
    router,transport,actions=build_voice_device_candidate(authority,owner,worker,KEY,enabled=enabled)
    app=FastAPI()
    app.include_router(router)
    return TestClient(app),actions

def pairing(client):
    r=client.post(P+"/pairing-code",headers=H,json={"device_id":DEV,"capabilities":["open_app","open_url"],"app_ids":["kcalc"]})
    assert r.status_code==200,r.text
    r=client.post(P+"/pair",json={"device_id":DEV,"pairing_code":r.json()["pairing_code"]})
    return r.json()["device_token"]

def body(action="open_app",arguments=None,transcript="Please open KCalc"):
    return {"device_id":DEV,"transcript":transcript,"intent":{"action":action,"arguments":arguments or {"app_id":"kcalc"}}}

def proof(enrollment,b,verified=True):
    return make_worker_action_assertion(KEY,enrollment["metadata"],room=enrollment["room"],
        identity=enrollment["identity"],participant_sid="participant-fixture",transcript=b["transcript"],
        device_id=b["device_id"],intent=b["intent"],explicit_spoken_action_verified=verified)

def post(c,b,assertion,extra=None):
    return c.post(P+"/voice/action",json=b,headers={**WORK,"x-friday-device-voice-proof":assertion,**(extra or {})})

def frame(policy,cmd):
    class Capture:
        async def send(self,raw):self.result=json.loads(raw)
    sock=Capture()
    async def run():
        await lc._handle_command(sock,asyncio.Lock(),DEV,cmd,policy)
        return sock.result
    return asyncio.run(run())

def test_voice_owner_scope_and_real_mock_client_ack():
    c,actions=setup()
    with c:
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
        with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello()); assert policy.accept_welcome(ws.receive_json())
            assert c.post(P+"/voice/enroll",json={"device_id":DEV}).status_code==401
            e=c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV}).json()
            assert e["scope"]=="voice_device_action_only"
            b=body(); signed=proof(e,b)
            assert c.post(P+"/voice/action",json=b,headers={"x-friday-device-voice-proof":signed}).status_code==401
            assert post(c,b,signed,{"x-friday-owner-read-token":"fixture-read"}).status_code==403
            assert post(c,{**b,"transcript":"Different utterance"},signed).status_code==403
            assert post(c,body(arguments={"app_id":"kate"}),signed).status_code==403
            assert post(c,b,"fixture-legacy-key").status_code==403
            old=make_voice_bridge_assertion(KEY,e["metadata"],room=e["room"],identity=e["identity"],participant_sid="participant-fixture",
                     message=exact_voice_action_message(b["transcript"],DEV,b["intent"]))
            assert post(c,b,old).status_code==403
            with pytest.raises(VoiceOwnerDenied):
                VoiceOwnerSessionRegistry().consume(KEY,signed,message=exact_voice_action_message(b["transcript"],DEV,b["intent"]),operation="device_action")
            results={}
            def work():results["r"]=post(c,b,signed)
            t=threading.Thread(target=work,daemon=True); t.start()
            cmd=ws.receive_json(); assert cmd["command"]=="open_app" and cmd["args"]=={"app_id":"kcalc"}
            with patch.object(lc,"_scoped_app_path",return_value="/fixture/kcalc"),patch.object(lc.subprocess,"Popen") as spawn:
                receipt=frame(policy,cmd)
                assert spawn.call_args.args[0]==["/fixture/kcalc"]
            ws.send_json(receipt); t.join(3); assert not t.is_alive()
            r=results["r"]; assert r.status_code==200,r.text
            assert r.json()=={"device_id":DEV,"command":"open_app","request_id":cmd["request_id"],"acknowledged":True,
                              "client_reported_ok":True,"effect_verified":False,"automatic_retry":False}
            assert post(c,b,signed).status_code==403
            # Typed public search -> fixed search URL, preserving spoken query.
            b=body("search_web",{"query":"Linux documentation"},"Search for Linux documentation")
            signed=proof(e,b); results.clear(); t=threading.Thread(target=work,daemon=True);t.start()
            cmd=ws.receive_json()
            assert cmd["command"]=="open_url" and cmd["args"]=={"url":"https://www.google.com/search?q=Linux+documentation"}
            with patch.object(lc,"_scoped_public_dns") as dns, patch.object(lc,"_scoped_launch",side_effect=lambda laptop,req,command,args: lc._evidence_record(laptop,req,command,ok=True,output="fixture launcher accepted",error=None)) as launch:
                receipt=frame(policy,cmd)
                assert receipt["ok"] and launch.call_args.args[-1]==cmd["args"]
                dns.assert_called_once()
            ws.send_json(receipt);t.join(3);assert results["r"].json()["effect_verified"] is False
            # Revocation and pairing remain independent and both mandatory.
            assert c.delete(P+"/voice/enroll/"+e["session_id"],headers=H).json()["revoked"]
            assert post(c,b,proof(e,b)).status_code==403

@pytest.mark.parametrize("action,args,transcript",[
    ("shell",{"command":"list"},"List files"),
    ("open_url",{"url":"https://127.0.0.1/"},"Open local service"),
    ("open_url",{"url":"https://example.org/private?token=a"},"Open site"),
    ("open_url",{"url":"https://example.org/#secret"},"Open site"),
    ("search_web",{"query":"another thing"},"Search Linux"),
    ("search_web",{"query":"api key"},"Search api key"),
    ("open_app",{"app_id":"../../bash"},"Open terminal"),
])
def test_untrusted_typed_proposals_rejected(action,args,transcript):
    with pytest.raises(DevicePairingDenied):
        exact_voice_action_message(transcript,DEV,{"action":action,"arguments":args})

def test_default_off_and_worker_explicit_intent_proof():
    c,actions=setup(False)
    with c:
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
        with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello());assert policy.accept_welcome(ws.receive_json())
            assert c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV}).status_code==403
    with pytest.raises(DevicePairingDenied):
        proof({"metadata":"unused","room":"unused","identity":"unused"},body(),verified=False)

def test_enrollment_requires_paired_device():
    c,actions=setup()
    with c:
        assert c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV}).status_code==403
