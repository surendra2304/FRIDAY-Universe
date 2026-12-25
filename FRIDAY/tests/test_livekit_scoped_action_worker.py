"""Actual sealed worker registration and session lifecycle, no RTC/provider/audio."""
import ast
import asyncio
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from friday.remote.device_pairing import DevicePairingAuthority
from friday.remote.voice_device_actions import VoiceDeviceActions
from friday.voice.device_action_worker import WorkerDeviceActionSession, build_scoped_voice_tools

KEY="fixture-dedicated-action-signing-key-0123456789"
DEV="fixture-laptop"
REQ="Please open KCalc"
INTENT={"action":"open_app","arguments":{"app_id":"kcalc"}}
SOURCE=Path(__file__).resolve().parents[1]/"src/friday/voice/livekit_worker.py"


def _job():
    return next(node for node in ast.parse(SOURCE.read_text()).body
                if isinstance(node, ast.AsyncFunctionDef) and node.name=="entrypoint")


def _assignment(name):
    return next(node.value for node in ast.walk(_job()) if isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id==name for t in node.targets))


class Session:
    def __init__(self):
        self.callbacks={}
    def on(self,name,handler=None):
        def register(callback):
            self.callbacks[name]=callback
            return callback
        return register(handler) if handler is not None else register
    def emit(self,name,*args):
        self.callbacks[name](*args)
    async def start(self,*args,**kwargs):
        assert kwargs["record"] is False


def _scope():
    authority=DevicePairingAuthority(resolve_addresses=lambda host:["93.184.216.34"])
    challenge=authority.issue(DEV,["open_app"],["kcalc"],owner_authenticated=True)
    token=authority.redeem(DEV,challenge["pairing_code"])
    authority.connect(DEV,token["device_token"],{"type":"hello","protocol":"friday-device-v1",
                      "device_id":DEV,"capabilities":["open_app"],"app_ids":["kcalc"]})
    actions=VoiceDeviceActions(authority,KEY,enabled=True)
    entry=actions.enroll(DEV,explicit_owner_verified=True)
    peer=SimpleNamespace(identity=entry["identity"],sid="PA_fixture",metadata=entry["worker_metadata"])
    room=Session()
    room.name=entry["room"];room.remote_participants={peer.identity:peer}
    return room,peer


def test_actual_worker_env_gate_default_off_and_distinct_credentials(monkeypatch):
    exp=compile(ast.Expression(body=_assignment("action_enabled")),"<actual worker enable gate>","eval")
    ns={"os":os,"action_key":"key-a","action_transport_key":"key-b","reader_key":"key-c"}
    monkeypatch.delenv("FRIDAY_VOICE_DEVICE_ACTION_ENABLED",raising=False)
    assert eval(exp,ns) is False
    monkeypatch.setenv("FRIDAY_VOICE_DEVICE_ACTION_ENABLED","1")
    assert eval(exp,ns) is True
    for field in ("action_transport_key","reader_key"):
        conflict=dict(ns); conflict[field]=ns["action_key"]
        assert eval(exp,conflict) is False
    conflict=dict(ns);conflict["reader_key"]=ns["action_transport_key"]
    assert eval(exp,conflict) is False


def test_actual_worker_tool_registration_only_exact_signed_room():
    def base_end(_):return "end"
    def base_read(_):return "read"
    expr=compile(ast.Expression(body=_assignment("tools")),"<actual worker tool expression>","eval")
    room,peer=_scope()
    state={"session":None}
    async def transport(*args):raise AssertionError("no action dispatched by admission")
    def tools(ctl):
        return eval(expr,{"build_scoped_voice_tools":build_scoped_voice_tools,
                          "make_end_current_call_tool":base_end,"call_end":None,
                          "make_owner_read_tool":base_read,"owner_reader":None,
                          "device_action":ctl})
    disabled=WorkerDeviceActionSession(room,lambda:state["session"],transport,key=KEY)
    assert tools(disabled)==["end","read"]
    room.remote_participants["extra"]=object()
    ambiguous=WorkerDeviceActionSession(room,lambda:state["session"],transport,enabled=True,key=KEY)
    assert tools(ambiguous)==["end","read"]
    room.remote_participants.pop("extra")
    corrupt=peer.metadata;peer.metadata="{}"
    assert tools(ambiguous)==["end","read"]
    peer.metadata=corrupt
    valid=WorkerDeviceActionSession(room,lambda:state["session"],transport,enabled=True,key=KEY)
    registered=tools(valid)
    assert registered[:2]==["end","read"] and len(registered)==3
    assert valid.bound is not None and registered[2] is not None


def test_actual_start_prefix_hooks_current_session_before_recordless_sdk_start():
    """Compile the real start prefix, with a synthetic SDK session and no media."""
    room,peer=_scope()
    live={"session":None}
    turn={"last_control_turn":("old",1,1.0,object())}
    calls=[]
    async def transport(body,proof):
        calls.append(body)
        return {"device_id":DEV,"command":"open_app","request_id":"fixture","acknowledged":True,
                "client_reported_ok":True,"effect_verified":False,"automatic_retry":False}
    controller=WorkerDeviceActionSession(room,lambda:live["session"],transport,enabled=True,key=KEY)
    assert controller.admit()
    controller.attach_room()
    start=next(node for node in ast.walk(_job()) if isinstance(node,ast.AsyncFunctionDef) and node.name=="_start")
    prefix=[]
    for item in start.body:
        prefix.append(item)
        if isinstance(item,ast.Expr) and isinstance(item.value,ast.Await):
            break
    start.body=prefix
    ns={"_wire_session":lambda session: None,"turn":turn,"live":live,
        "device_action":controller,"ctx":SimpleNamespace(room=room),
        "RoomInputOptions":lambda **kw:kw,"RoomOutputOptions":lambda **kw:kw}
    exec(compile(ast.Module(body=[start],type_ignores=[]),"<actual _start prefix>","exec"),ns)
    old,current=Session(),Session()
    async def go():
        await ns["_start"](old,object())
        old.emit("user_input_transcribed",SimpleNamespace(transcript=REQ,is_final=True))
        await ns["_start"](current,object())
        assert "last_control_turn" not in turn
        old.emit("user_input_transcribed",SimpleNamespace(transcript=REQ,is_final=True))
        assert (await controller.execute(REQ,INTENT,current))["status"]=="denied"
        current.emit("user_input_transcribed",SimpleNamespace(transcript=REQ,is_final=True))
        current.emit("user_input_transcribed",SimpleNamespace(transcript="wait",is_final=False))
        assert (await controller.execute(REQ,INTENT,current))["status"]=="denied"
        current.emit("user_input_transcribed",SimpleNamespace(transcript=REQ,is_final=True))
        assert (await controller.execute(REQ,INTENT,current))["status"]=="client_acknowledged"
        assert (await controller.execute(REQ,INTENT,current))["status"]=="denied"
        current.emit("user_input_transcribed",SimpleNamespace(transcript=REQ,is_final=True))
        room.emit("participant_metadata_changed",peer)
        assert (await controller.execute(REQ,INTENT,current))["status"]=="denied"
        assert len(calls)==1
    asyncio.run(go())
