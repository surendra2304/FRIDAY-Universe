"""Execute the real worker entrypoint through first RoomIO start and final events.

Only external boundaries (credential/model resolution, RTC room/session and
status writes) are synthetic. Guarded tools, callback closures, turn state,
transcript data publication, and current-room deletion controller run from the
mounted production code. No provider, private records, network or real room.
"""
import asyncio
import json
import threading
from types import SimpleNamespace

import pytest
from livekit import api
from friday.voice import livekit_worker as worker


class Emitter:
    def __init__(self):
        self.handlers = {}

    def on(self, event, callback=None):
        def register(fn):
            self.handlers.setdefault(event, []).append(fn)
            return fn
        return register(callback) if callback is not None else register

    def emit(self, event, *args):
        for fn in self.handlers.get(event, []):
            fn(*args)


class Room(Emitter):
    def __init__(self):
        super().__init__()
        self.name = "friday-fixture-123"
        self.remote_participants = {"owner-fixture-123": SimpleNamespace(
            identity="owner-fixture-123", sid="PA_synthetic", metadata="",
        )}
        self.payloads = []
        self.local_participant = SimpleNamespace(publish_data=self.publish_data)

    async def publish_data(self, payload, *, reliable, topic):
        assert reliable is True
        assert topic == "friday.user_transcript"
        self.payloads.append(json.loads(payload))

    async def disconnect(self):
        raise AssertionError("public fixture must not trigger private disconnect")


class Context:
    def __init__(self):
        self.room = Room()
        self.job = SimpleNamespace(id="synthetic-job")
        self.connected = False
        self.deleted = 0
        self.shutdown_callbacks = []
        self.api = SimpleNamespace(room=SimpleNamespace(delete_room=self.delete_room))

    def add_shutdown_callback(self, callback):
        self.shutdown_callbacks.append(callback)

    async def connect(self, *, auto_subscribe):
        assert auto_subscribe == worker.AutoSubscribe.AUDIO_ONLY
        self.connected = True

    async def delete_room(self, request):
        assert isinstance(request, api.DeleteRoomRequest)
        assert request.room == self.room.name
        self.deleted += 1
        return api.DeleteRoomResponse()


class Session(Emitter):
    def __init__(self, status, *, start_failure=False, close_failure=False):
        super().__init__()
        self.status = status
        self.start_failure = start_failure
        self.close_failure = close_failure
        self.started = False
        self.closed = False
        self.agent = None

    async def start(self, agent, *, room, record, room_input_options, room_output_options):
        # The mounted worker must not claim readiness from a model object.
        assert not any(x[0] == "ready" for x in self.status)
        assert record is False
        assert room_output_options.transcription_enabled is True
        assert room_input_options.audio_sample_rate == 24000
        self.agent = agent
        if self.start_failure:
            raise RuntimeError("fixture RoomIO start failure")
        self.started = True
        self.emit("agent_state_changed", SimpleNamespace(old_state="initializing",new_state="listening"))

    async def aclose(self):
        if self.close_failure:
            raise RuntimeError("fixture close failure")
        self.closed = True


@pytest.fixture
def harness(monkeypatch):
    # No actual daemon state or provider access, even if a runner has variables.
    monkeypatch.setattr(worker, "_VOICE_DRAIN", SimpleNamespace(entered=lambda _ctx: None))
    monkeypatch.setattr(worker, "_JOBS_ACTIVE", [0])
    monkeypatch.setattr(worker, "_WARMUP_STARTED", threading.Event())
    monkeypatch.setattr(worker, "_WARMUP_DONE", threading.Event())
    monkeypatch.setenv("FRIDAY_VOICE_GREETING", "0")
    monkeypatch.setenv("FRIDAY_VOICE_DEVICE_ACTION_ENABLED", "0")
    monkeypatch.setenv("FRIDAY_VOICE_BRIDGE_SIGNING_KEY", "synthetic-test-key-0123456789")
    state = SimpleNamespace(status=[], notices=[], mode="good", session=None, model=object())

    async def key():
        return "synthetic-model-key"

    async def proof(_instructions, *, verified_key):
        assert verified_key == "synthetic-model-key"
        if state.mode == "no_model":
            return None, None
        return state.model, verified_key

    def build_session(*, llm, **kwargs):
        assert llm is state.model
        if state.mode == "build_failure":
            raise RuntimeError("fixture initial construction failure")
        state.session = Session(state.status,
                                start_failure=state.mode in ("start_failure","close_failure"),
                                close_failure=state.mode == "close_failure")
        return state.session

    async def notice(room):
        state.notices.append(room.name)

    async def noop_async(*args, **kwargs):
        return None

    def forbidden(*args, **kwargs):
        raise AssertionError("fixture attempted an unsupported provider/legacy dispatch")

    monkeypatch.setattr(worker,"_gemini_best_key",key)
    monkeypatch.setattr(worker,"_try_gemini_realtime",proof)
    monkeypatch.setattr(worker,"_build_realtime_model",forbidden)
    monkeypatch.setattr(worker,"_build_session",build_session)
    monkeypatch.setattr(worker,"_wrap_model_frame_counters",lambda *_: None)
    monkeypatch.setattr(worker,"_register_frame_counters",lambda *_: None)
    monkeypatch.setattr(worker,"_frame_counters_for",lambda *_: None)
    monkeypatch.setattr(worker,"_journal_frame_counters",lambda *_,**__: None)
    monkeypatch.setattr(worker,"_journal_owner_audio_publications",lambda *_: None)
    monkeypatch.setattr(worker,"_check_input_forward",noop_async)
    monkeypatch.setattr(worker,"_write_status",lambda *a,**k: state.status.append(a))
    monkeypatch.setattr(worker,"_announce_unavailable",notice)
    monkeypatch.setattr(worker,"_owner_memory_lines_async",forbidden)
    monkeypatch.setattr(worker,"_gemini_pool_keys",lambda: ["fixture"])
    return state


async def cleanup(ctx, before):
    for callback in ctx.shutdown_callbacks:
        await callback()
    tasks = [t for t in asyncio.all_tasks() if t not in before and t is not asyncio.current_task()]
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)


@pytest.mark.asyncio
@pytest.mark.parametrize("signed_reader_enabled", ["0","1"])
async def test_initial_entrypoint_reaches_start_and_final(harness, monkeypatch, signed_reader_enabled):
    monkeypatch.setenv("FRIDAY_VOICE_SIGNED_READER_ENABLED",signed_reader_enabled)
    ctx=Context()
    before=set(asyncio.all_tasks())
    try:
        await asyncio.wait_for(worker.entrypoint(ctx), timeout=3)
        sess=harness.session
        assert ctx.connected and sess is not None and sess.started
        assert [x[0] for x in harness.status].count("ready")==1
        assert harness.notices==[]
        # A monitored first actual final must reach the native data event
        # and not terminate the call. Public reader remains unverified even
        # when the deployment flag itself is enabled.
        sess.emit("user_input_transcribed",SimpleNamespace(
            transcript="నువ్వు ఎలా ఉన్నావు?",is_final=True,item_id="telugu-fixture"))
        await asyncio.sleep(.02)
        assert ctx.deleted==0
        assert any(x["text"]=="నువ్వు ఎలా ఉన్నావు?" and x["final"] is True for x in ctx.room.payloads)
        # A genuine complete current-session final must retain the exact
        # call_end controller created during first build, not lose it through
        # a later live-dict reassignment. Real SDK delete response mocked.
        sess.emit("user_input_transcribed",SimpleNamespace(
            transcript="Bye.",is_final=True,item_id="bye-fixture"))
        sess.emit("user_input_transcribed",SimpleNamespace(
            transcript="Bye.",is_final=True,item_id="bye-fixture"))
        for _ in range(30):
            if ctx.deleted: break
            await asyncio.sleep(.02)
        assert ctx.deleted==1
        assert any(x["text"]=="Bye." and x["final"] is True for x in ctx.room.payloads)
    finally:
        await cleanup(ctx,before)


@pytest.mark.asyncio
@pytest.mark.parametrize("mode,notice",[("no_model",True),("build_failure",True),
                                       ("start_failure",True),("close_failure",False)])
async def test_initial_unavailable_never_advertised_ready(harness,monkeypatch,mode,notice):
    monkeypatch.setenv("FRIDAY_VOICE_SIGNED_READER_ENABLED","0")
    harness.mode=mode
    ctx=Context()
    before=set(asyncio.all_tasks())
    try:
        await asyncio.wait_for(worker.entrypoint(ctx),timeout=3)
        assert ctx.connected
        assert not any(x[0]=="ready" for x in harness.status)
        assert any(x[0]=="unavailable" for x in harness.status)
        assert len(harness.notices)==int(notice)
        assert ctx.deleted==0
        if mode=="start_failure":assert harness.session.closed
    finally:
        await cleanup(ctx,before)
