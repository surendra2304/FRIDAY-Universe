"""Actual LiveKit greeting entrypoint and shared reply-language prompt regression."""
import ast
import asyncio
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from friday.voice import language_profiles


def _functions():
    source = Path(__file__).resolve().parents[1] / "src/friday/voice/livekit_worker.py"
    nodes = ast.parse(source.read_text(encoding="utf-8"))
    return [node for node in ast.walk(nodes)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name in {"_greet_when_ready", "_initial_greeting_prompt", "_instructions",
                              "_greeting_delivered", "_wire_session"}]


def _context():
    ctx = {
        "asyncio": asyncio, "time": time,
        "logger": SimpleNamespace(info=lambda *a: None, error=lambda *a: None),
        "greeting_enabled": True, "live": {"closing": False}, "greet_timing": {},
        "ctx": SimpleNamespace(room=SimpleNamespace(remote_participants=[1])),
        "turn": {}, "_t_connected": time.time(), "_GREETING_MODEL_WAIT_S": 1,
        "_format_greeting_onset": lambda _: "fixture",
        "BASE_INSTRUCTIONS": "Fixture",
        "_extra_instruction_sections": language_profiles.instruction_section,
    }
    exec(compile(ast.Module(body=_functions(), type_ignores=[]), "actual-worker", "exec"), ctx)
    return ctx


@pytest.mark.asyncio
@pytest.mark.parametrize("profile", ["", "bilingual", "en-IN"])
async def test_unsolicited_greeting_is_casual_english_only(monkeypatch, profile):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", profile)
    ctx = _context()
    ctx["greeting_state"] = {"attempted": False, "user_spoke": False}
    spoken = []
    session = SimpleNamespace(generate_reply=lambda *, user_input: spoken.append(user_input))
    ctx["live"]["session"] = session
    ctx["_greeting_delivered"] = lambda *args: True
    await ctx["_greet_when_ready"](session)
    await ctx["_greet_when_ready"](session)
    assert len(spoken) == 1
    assert spoken[0].startswith("Greet the user warmly as FRIDAY")
    assert "English (India) ONLY" in spoken[0]
    assert "close friend" in spoken[0]
    assert "Telugu line" not in spoken[0]
    assert not any("\u0c00" <= c <= "\u0c7f" for c in spoken[0])


@pytest.mark.asyncio
async def test_user_first_turn_does_not_trigger_second_greeting(monkeypatch):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "bilingual")
    ctx = _context()
    ctx["greeting_state"] = {"attempted": False, "user_spoke": True}
    spoken = []
    await ctx["_greet_when_ready"](SimpleNamespace(generate_reply=lambda *, user_input: spoken.append(user_input)))
    assert spoken == []
    assert not ctx["greeting_state"]["attempted"]


def test_explicit_language_profile_and_natural_turn_switch(monkeypatch):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "te-IN")
    ctx = _context()
    assert "Telugu ONLY" in ctx["_initial_greeting_prompt"]()
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "bilingual")
    prompt = ctx["_instructions"](with_memory=False)
    assert "English only" in prompt
    assert "Romanized Telugu" in prompt
    assert "switch to English" in prompt
    assert "one primary reply language" in prompt
    assert "unless explicitly requested" in prompt
    assert "mirroring a mix" not in prompt


class SyntheticSession:
    def __init__(self, *, reject=False):
        self.callbacks = {}
        self.prompts = []
        self.reject = reject

    def on(self, name):
        def register(callback):
            self.callbacks[name] = callback
            return callback
        return register

    def generate_reply(self, *, user_input):
        self.prompts.append(user_input)
        if self.reject:
            raise RuntimeError("synchronous fixture rejection")

    def emit(self, name, **event):
        self.callbacks[name](SimpleNamespace(**event))


@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["normal", "late", "sync_failure", "telugu_partial", "concurrent", "stale"])
async def test_single_greeting_owner_actual_worker_callbacks(monkeypatch, case):
    monkeypatch.setenv("FRIDAY_VOICE_LANGUAGE", "")
    ctx = _context()
    now = [1.0]
    played = []
    published = []
    captured = []
    retired = []
    session = SyntheticSession(reject=case == "sync_failure")
    old = SyntheticSession()
    state = {"attempted": False, "user_spoke": False}
    turn = {"spoke": False, "transcript": [], "assistant_items": [], "state": "listening"}

    async def publish(_previous, _room, seq, text, final):
        published.append((seq, text, final))

    async def play(_room, line):
        played.append(line)
        return True

    async def sleep(delay):
        now[0] += delay
        if delay == 0.3 and case == "telugu_partial":
            session.emit("user_input_transcribed", transcript="నమస్కారం", is_final=False)
        if delay == 0.1 and case == "normal":
            session.emit("agent_state_changed", new_state="speaking")
        await asyncio.sleep(0)

    ctx.update(
        asyncio=SimpleNamespace(sleep=sleep, ensure_future=asyncio.ensure_future),
        time=SimpleNamespace(time=lambda: now[0], monotonic=lambda: now[0]),
        live={"session": session, "closing": False},
        greeting_state=state, turn=turn, input_watch={}, fragment_watch={},
        _GREETING_MODEL_WAIT_S=0.25, _t_connected=1.0,
        _publish_user_transcript_in_order=publish, _play_fixed_line=play,
        _append_transcript=lambda history, role, text: history.append((role, text)),
        _correct_fleet_terms=lambda text: text, _fragment_user_final=lambda *args: [],
        owner_reader=SimpleNamespace(capture_sdk_final=lambda *args: captured.append(args),
                                     retire_final=lambda *args: retired.append(args)),
        session_listening=asyncio.Event(),
    )
    ctx["_wire_session"](old)
    ctx["_wire_session"](session)
    if case == "stale":
        old.emit("user_input_transcribed", transcript="end this call", is_final=True)
        old.emit("conversation_item_added", item=SimpleNamespace(role="user", text_content="stale"))
        old.emit("agent_state_changed", new_state="speaking")
        assert not state["user_spoke"]
        assert not turn.get("last_control_turn")
        assert not turn["spoke"]
        assert not captured and not retired

    if case == "concurrent":
        await asyncio.gather(ctx["_greet_when_ready"](session), ctx["_greet_when_ready"](session))
    else:
        await ctx["_greet_when_ready"](session)
    await asyncio.sleep(0)

    if case == "telugu_partial":
        assert not session.prompts and not played
        assert published == [(0, "నమస్కారం", False)]
        assert retired == [(session,)] and not captured
        return
    assert len(session.prompts) == 1
    assert "English (India) ONLY" in session.prompts[0]
    assert played == (["greeting"] if case == "sync_failure" else [])
    if case == "late":
        session.emit("conversation_item_added",
                     item=SimpleNamespace(role="assistant", text_content="Hey!"))
        assert turn["assistant_items"]
        assert len(session.prompts) == 1 and not played
    if case == "stale":
        assert not published and not captured and not retired
        session.emit("user_input_transcribed", transcript="end the call", is_final=True)
        evidence = turn["last_control_turn"]
        assert evidence[:2] == ("end the call", 1)
        assert evidence[3] is session
        assert captured == [("end the call", 1, session, None)] and not retired
        await asyncio.sleep(0)


def test_worker_final_authority_uses_atomic_session_tuple():
    source = Path(__file__).resolve().parents[1] / "src/friday/voice/livekit_worker.py"
    nodes = ast.parse(source.read_text(encoding="utf-8"))
    call = next(node for node in ast.walk(nodes) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name) and node.func.id == "CurrentCallEnd")
    callback = call.args[2]
    turn = {}
    get_final = eval(compile(ast.Expression(body=callback), "worker-final-authority", "eval"),
                     {"turn": turn})
    assert get_final() == ("", 0, 0.0, None)
    session = object()
    turn["last_control_turn"] = ("end the call", 1, 50.0, session)
    assert get_final()[3] is session


@pytest.mark.asyncio
async def test_actual_worker_final_hook_deduplicates_and_new_interim_invalidates():
    ctx=_context()
    session=SyntheticSession()
    observed=[]
    captured=[]; retired=[]
    turn={"transcript":[],"assistant_items":[]}
    async def publish(*args): pass
    ctx.update(
        live={"session":session,"call_end":SimpleNamespace(observe_final=lambda *args: observed.append(args))},
        greeting_state={"user_spoke":False},turn=turn,input_watch={},fragment_watch={},
        _publish_user_transcript_in_order=publish,
        _correct_fleet_terms=lambda text:text,_fragment_user_final=lambda *args:[],
        owner_reader=SimpleNamespace(capture_sdk_final=lambda *args:captured.append(args),
                                     retire_final=lambda *args:retired.append(args)),
        session_listening=asyncio.Event(),
    )
    ctx["_wire_session"](session)
    session.emit("user_input_transcribed",transcript="bye",is_final=False,item_id="one")
    assert not observed and not turn.get("last_control_turn")
    assert retired==[(session,)] and not captured
    session.emit("user_input_transcribed",transcript="bye",is_final=True,item_id="one")
    original=turn["last_control_turn"]
    assert observed==[(session,"bye")]
    assert captured==[("bye",1,session,"one")]
    session.emit("user_input_transcribed",transcript="bye",is_final=True,item_id="one")
    assert turn["last_control_turn"]==original and len(observed)==1
    assert captured[-1]==("bye",2,session,"one")
    session.emit("user_input_transcribed",transcript="b",is_final=False,item_id="one")
    assert turn["last_control_turn"]==original
    assert retired==[(session,)]
    session.emit("user_input_transcribed",transcript="wait",is_final=False,item_id="two")
    assert not turn.get("last_control_turn")
    assert retired==[(session,),(session,)]
    session.emit("user_input_transcribed",transcript="bye",is_final=True,item_id="three")
    assert len(observed)==2
    session.emit("user_input_transcribed",transcript="don't end",is_final=True,item_id="three")
    assert not turn.get("last_control_turn") and len(observed)==2
    assert captured==[("bye",1,session,"one"),("bye",2,session,"one"),
                      ("bye",3,session,"three"),("don't end",4,session,"three")]
    await asyncio.sleep(0)


@pytest.mark.asyncio
async def test_actual_worker_script_marker_uses_only_enum_and_final():
    ctx=_context();session=SyntheticSession();markers=[]
    captured=[];retired=[]
    turn={"transcript":[],"assistant_items":[]}
    def info(fmt,*args):
        if fmt.startswith("VOICE_ACCEPTANCE_WORKER"):
            markers.append(fmt%args)
    async def publish(*args):pass
    ctx.update(
        logger=SimpleNamespace(info=info,error=lambda *args:None),
        live={"session":session},greeting_state={"user_spoke":False},
        turn=turn,input_watch={},fragment_watch={},
        _publish_user_transcript_in_order=publish,
        _correct_fleet_terms=lambda text:text,_fragment_user_final=lambda *args:[],
        owner_reader=SimpleNamespace(capture_sdk_final=lambda *args:captured.append(args),
                                     retire_final=lambda *args:retired.append(args)),
        session_listening=asyncio.Event(),
        _append_transcript=lambda *args:None,
    )
    ctx["_wire_session"](session)
    session.emit("user_input_transcribed",transcript="తెలు",is_final=False,item_id="fixture")
    assert not markers
    session.emit("user_input_transcribed",transcript="తెలుగు",is_final=True,item_id="fixture")
    session.emit("user_input_transcribed",transcript="తెలుగు",is_final=True,item_id="fixture")
    session.emit("conversation_item_added",item=SimpleNamespace(role="assistant",text_content="FRIDAY, నమస్కారం"))
    assert markers==["VOICE_ACCEPTANCE_WORKER user_final_script=telugu_script",
                     "VOICE_ACCEPTANCE_WORKER assistant_item_script=telugu_and_latin"]
    assert all("తెలుగు" not in m and "fixture" not in m for m in markers)
    assert retired==[(session,)]
    assert captured==[("తెలుగు",1,session,"fixture"),("తెలుగు",2,session,"fixture")]
    await asyncio.sleep(0)
