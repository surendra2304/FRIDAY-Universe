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


@pytest.mark.parametrize("transcript,intent",[
    ("Please open KCalc", {"action":"open_app","arguments":{"app_id":"kcalc"}}),
    ("launch firefox!", {"action":"open_app","arguments":{"app_id":"firefox"}}),
    ("Open https://example.org/docs", {"action":"open_url","arguments":{"url":"https://example.org/docs"}}),
    ("Please visit https://example.org/Docs please", {"action":"open_url","arguments":{"url":"https://example.org/Docs"}}),
    ("Search the web for Linux documentation", {"action":"search_web","arguments":{"query":"Linux documentation"}}),
    ("Search for తెలుగు భాష", {"action":"search_web","arguments":{"query":"తెలుగు భాష"}}),
])
def test_literal_spoken_binding_accepts_exact_targets(transcript,intent):
    from friday.remote.voice_device_actions import verify_literal_spoken_action
    verify_literal_spoken_action(transcript,intent)
    assert exact_voice_action_message(transcript,DEV,intent)


@pytest.mark.parametrize("transcript,intent",[
    ("Don't open KCalc", {"action":"open_app","arguments":{"app_id":"kcalc"}}),
    ("If I say open KCalc", {"action":"open_app","arguments":{"app_id":"kcalc"}}),
    ("Can you tell me how to open KCalc?", {"action":"open_app","arguments":{"app_id":"kcalc"}}),
    ("Please open Kate", {"action":"open_app","arguments":{"app_id":"kcalc"}}),
    ("Open KCalc and launch Firefox", {"action":"open_app","arguments":{"app_id":"kcalc"}}),
    ("Open the app you mentioned", {"action":"open_app","arguments":{"app_id":"kcalc"}}),
    ("Open https://example.org", {"action":"open_url","arguments":{"url":"https://example.com"}}),
    ("Open https://example.org/Docs", {"action":"open_url","arguments":{"url":"https://example.org/docs"}}),
    ("Open site", {"action":"open_url","arguments":{"url":"https://example.org"}}),
    ("Open https://example.org/?auth=a", {"action":"open_url","arguments":{"url":"https://example.org/"}}),
    ("Search for Linux documentation", {"action":"search_web","arguments":{"query":"Linux"}}),
    ("Search for Linux and open Firefox", {"action":"search_web","arguments":{"query":"Linux and open Firefox"}}),
    ("Don't search for Linux", {"action":"search_web","arguments":{"query":"Linux"}}),
    ("Explain how to search for Linux", {"action":"search_web","arguments":{"query":"Linux"}}),
    ("Search for passwords", {"action":"search_web","arguments":{"query":"passwords"}}),
    ("Run shell", {"action":"shell","arguments":{"command":"id"}}),
    ("Open file", {"action":"read_file","arguments":{"path":"/tmp/a"}}),
])
def test_mismatched_negated_composite_or_unavailable_target_denied(transcript,intent):
    with pytest.raises(DevicePairingDenied):
        exact_voice_action_message(transcript,DEV,intent)


def test_real_route_rejects_signed_wrong_target_then_accepts_fresh_valid_target():
    # Even a trusted signer's inadvertent raw signing cannot elevate a
    # model-selected target into an action absent in the utterance.
    c,actions=setup()
    with c:
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
        with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello());assert policy.accept_welcome(ws.receive_json())
            e=c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV}).json()
            wrong=body(transcript="Please launch Firefox")
            assert wrong["intent"]["arguments"]=={"app_id":"kcalc"}
            raw=json.dumps(wrong,sort_keys=True,separators=(",",":"),ensure_ascii=False)
            assertion=make_voice_bridge_assertion(KEY,e["metadata"],room=e["room"],identity=e["identity"],
                participant_sid="participant-fixture",message=raw,operation="device_action")
            with pytest.raises(DevicePairingDenied):
                proof(e,wrong)
            assert post(c,wrong,assertion).status_code==403
            valid=body()
            results={}
            def work():results["r"]=post(c,valid,proof(e,valid))
            t=threading.Thread(target=work,daemon=True);t.start()
            cmd=ws.receive_json()
            assert cmd["command"]=="open_app" and cmd["args"]=={"app_id":"kcalc"}
            with patch.object(lc,"_scoped_app_path",return_value="/fixture/kcalc"),patch.object(lc.subprocess,"Popen") as spawn:
                receipt=frame(policy,cmd)
                spawn.assert_called_once()
            ws.send_json(receipt);t.join(3);assert not t.is_alive()
            assert results["r"].status_code==200
            assert results["r"].json()["effect_verified"] is False
            assert results["r"].json()["automatic_retry"] is False


def test_actual_worker_scoped_metadata_final_and_mounted_paired_receipt():
    from types import SimpleNamespace
    from friday.voice.device_action_worker import WorkerDeviceActionSession

    c,actions=setup()
    with c:
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
        with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello()); assert policy.accept_welcome(ws.receive_json())
            e=c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV}).json()
            peer=SimpleNamespace(identity=e["identity"],sid="participant-fixture",
                                 metadata=e["worker_metadata"])
            room=SimpleNamespace(name=e["room"],remote_participants={peer.identity:peer})
            old, current = object(), object()
            state={"session":old}
            requests=[]
            async def transport(body,proof):
                requests.append(body)
                reply=await asyncio.to_thread(post,c,body,proof)
                return reply.json()
            ctl=WorkerDeviceActionSession(room,lambda:state["session"],transport,enabled=True,key=KEY)
            request="Please open KCalc"
            intent={"action":"open_app","arguments":{"app_id":"kcalc"}}
            denied={"status":"denied","acknowledged":False,"effect_verified":False,"automatic_retry":False}
            ctl.capture_final(request,1,old)
            state["session"]=current
            assert asyncio.run(ctl.execute(request,intent,current))==denied
            ctl.capture_final(request,2,current)
            assert asyncio.run(ctl.execute("Please open Kate",intent,current))==denied
            assert asyncio.run(ctl.execute(request,{"action":"open_app","arguments":{"app_id":"kate"}},current))==denied
            assert not requests
            results={}
            def work():results["result"]=asyncio.run(ctl.execute(request,intent,current))
            thread=threading.Thread(target=work,daemon=True);thread.start()
            cmd=ws.receive_json()
            assert cmd["command"]=="open_app" and cmd["args"]=={"app_id":"kcalc"}
            with patch.object(lc,"_scoped_app_path",return_value="/fixture/kcalc"),patch.object(lc.subprocess,"Popen") as spawn:
                receipt=frame(policy,cmd)
                spawn.assert_called_once()
            ws.send_json(receipt);thread.join(3);assert not thread.is_alive()
            assert results["result"]=={"status":"client_acknowledged","acknowledged":True,
                "client_reported_ok":True,"effect_verified":False,"automatic_retry":False}
            assert asyncio.run(ctl.execute(request,intent,current))==denied
            assert len(requests)==1


@pytest.mark.parametrize("case",["disabled","legacy_metadata","forged_scope","mixed_enrollment","second_peer","changed_sid","new_session","expired_turn"])
def test_worker_never_dispatches_unverified_scope_or_stale_current_turn(case):
    from types import SimpleNamespace
    from friday.voice.device_action_worker import WorkerDeviceActionSession
    c,actions=setup()
    with c:
        token=pairing(c)
        policy=lc.ScopedLaptopPolicy(DEV,app_ids=("kcalc",),allow_browser=True)
        with c.websocket_connect(P+"/connect/"+DEV,headers={"x-friday-device-token":token}) as ws:
            ws.send_json(policy.hello()); assert policy.accept_welcome(ws.receive_json())
            response=c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV})
            assert response.status_code==200,response.text
            e=response.json()
            peer=SimpleNamespace(identity=e["identity"],sid="participant-fixture",metadata=e["worker_metadata"])
            room=SimpleNamespace(name=e["room"],remote_participants={peer.identity:peer})
            session=object();state={"session":session};clock=[1.0]
            async def transport(*args):
                raise AssertionError("unverified action reached transport")
            ctl=WorkerDeviceActionSession(room,lambda:state["session"],transport,enabled=case!="disabled",
                                          key=KEY,monotonic=lambda:clock[0])
            if case=="legacy_metadata":
                peer.metadata=e["metadata"]
            if case=="forged_scope":
                data=json.loads(peer.metadata)
                data["friday_device_scope"] += "bad"
                peer.metadata=json.dumps(data)
            if case=="mixed_enrollment":
                other_response=c.post(P+"/voice/enroll",headers=H,json={"device_id":DEV})
                assert other_response.status_code==200,other_response.text
                other=other_response.json()
                data=json.loads(peer.metadata)
                data["friday_device_scope"]=json.loads(other["worker_metadata"])["friday_device_scope"]
                peer.metadata=json.dumps(data)
            if case=="second_peer":
                room.remote_participants["extra"]=object()
            message="Please open KCalc"
            ctl.capture_final(message,1,session)
            if case=="changed_sid":
                peer.sid="replacement"
            if case=="new_session":
                state["session"]=object()
            if case=="expired_turn":
                clock[0]=32.0
            result=asyncio.run(ctl.execute(message,{"action":"open_app","arguments":{"app_id":"kcalc"}},state["session"]))
            assert result["status"]=="denied" and result["effect_verified"] is False
