import asyncio
import base64
from dataclasses import replace
import inspect
import json
import time
from types import SimpleNamespace as NS

import pytest
# The pilot's operator CLI intentionally runs as a standalone script so
# existing production voice package initialization is not imported.
from pathlib import Path
import importlib.util
import sys
spec = importlib.util.spec_from_file_location("synthesia_pilot",
    Path(__file__).parents[1] / "src/friday/voice/synthesia_pilot.py")
p = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = p
spec.loader.exec_module(p)


@pytest.fixture(autouse=True)
def isolated_process_guard(monkeypatch):
    import threading
    monkeypatch.setattr(p, "_CLEANUP_UNVERIFIED", threading.Event())


@pytest.fixture
def config():
    return p.PilotConfig("av_fixture", "dummy_synthesia", "abcdefghijklmnopqrstuvwxyz0123456789",
        "wss://example.invalid", "dummy_lk_key", "dummy_lk_secret_fixture_only_0123456789", "dummy_gemini",
        "gemini-2.5-flash-native-audio-preview-12-2025", "Aoede")


def test_default_off_and_no_missing_credentials():
    assert p.PilotConfig.from_env({}) is None
    with pytest.raises(p.PilotDenied):
        p.PilotConfig.from_env({"FRIDAY_SYNTHESIA_PILOT_ENABLED": "1"})


def test_actual_local_livekit_token(config):
    assert "dummy_synthesia" not in repr(config)
    with pytest.raises(p.PilotDenied):
        p.issue_local_join(config, explicit_operator_consent=False)
    join = p.issue_local_join(config, explicit_operator_consent=True)
    b = join["token"].split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)))
    video = claims["video"]
    assert video["roomJoin"] and video["room"].startswith("friday-avatar-pilot-")
    assert video["canPublishSources"] == ["microphone"]
    assert video["canPublishData"] is False
    assert claims["exp"] - claims["nbf"] <= 120
    room_config = claims["roomConfig"]
    assert room_config["syncStreams"] is True
    dispatch = room_config["agents"][0]
    assert dispatch["agentName"] == p.PILOT_AGENT_NAME
    assert p.AdmissionRegistry().consume(config, dispatch["metadata"], video["room"]) == claims["sub"]


def test_real_sdk_contract(config):
    from livekit.agents import JobContext, JobExecutorType, WorkerOptions
    from livekit.plugins import synthesia
    assert "identity" in inspect.signature(JobContext.wait_for_participant).parameters
    assert "reason" in inspect.signature(JobContext.shutdown).parameters
    assert "job_executor_type" in inspect.signature(WorkerOptions).parameters
    assert JobExecutorType.THREAD
    assert "room" in inspect.signature(synthesia.AvatarSession.start).parameters
    assert "livekit_api_secret" in inspect.signature(synthesia.AvatarSession.start).parameters
    assert callable(synthesia.AvatarSession.aclose)
    assert synthesia.AvatarConfig(avatar_ids=[config.avatar_id])
    async def instantiate():
        avatar = p._avatar_factory(config)
        assert avatar.avatar_identity == p.AVATAR_IDENTITY
        assert callable(avatar.on)
        avatar.on("error", lambda *_: None)
        avatar.on("session_ended", lambda *_: None)
        await avatar.aclose()
    asyncio.run(instantiate())


def tickets(config, now):
    room = "friday-avatar-pilot-" + "a"*32
    identity = "pilot-owner-" + "b"*32
    return room, identity, p._ticket(config, room, identity, now)


@pytest.mark.parametrize("case", ["wrong_room", "wrong_avatar", "tamper", "expired", "future", "replay"])
def test_admission_fail_closed(config, case):
    room, identity, ticket = tickets(config, 1000)
    r = p.AdmissionRegistry()
    if case == "wrong_room":
        room = room[:-1] + "c"
    if case == "wrong_avatar":
        config = replace(config, avatar_id="different")
    if case == "tamper":
        ticket = ticket[:-1] + ("a" if ticket[-1] != "a" else "b")
    if case == "expired":
        now = 1120
    elif case == "future":
        now = 999
    else:
        now = 1000
    if case == "replay":
        assert r.consume(config, ticket, room, now=now) == identity
    with pytest.raises(p.PilotDenied):
        r.consume(config, ticket, room, now=now)


class Events:
    def __init__(self):
        self.events = {}
    def on(self, name):
        def register(f):
            self.events[name] = f
            return f
        return register
    def emit(self, name, *args):
        self.events[name](*args)


class Fixture:
    def __init__(self, config, case):
        self.order = []
        self.case = case
        self.disconnect_signal = asyncio.Event()
        room, identity, ticket = tickets(config, int(time.time()))
        self.identity = identity
        self.owner = NS(identity=identity, sid="owner_sid")
        self.avatar_p = NS(identity=p.AVATAR_IDENTITY, sid="avatar_sid")
        self.room = Events()
        self.room.name = room
        self.room.remote_participants = {identity:self.owner}
        self.room.disconnect = self.disconnect
        self.ctx = NS(job=NS(room=NS(name=room), metadata=ticket),
            room=self.room, connect=self.connect, wait_for_participant=self.wait_owner)
        self.avatar = Events()
        self.avatar.start = self.start_avatar
        self.avatar.aclose = self.close_avatar
        self.session = NS(start=self.start_session, aclose=self.close_session)

    async def connect(self, **kwargs):
        self.order.append("connect")
    async def wait_owner(self, *, identity):
        assert identity == self.identity
        return self.owner
    def factory(self, config):
        self.order.append("new_session")
        return self.session, "test_agent"
    def avatar_factory(self, config):
        self.order.append("new_avatar")
        return self.avatar
    async def start_avatar(self, session, **kwargs):
        assert session is self.session
        self.order.append("avatar_start")
        if self.case == "stop_during_start":
            self.room.emit("participant_disconnected", self.owner)
            await self.disconnect_signal.wait()
        if self.case == "failed_start":
            raise RuntimeError("fake provider failure")
        if self.case == "unexpected_join":
            self.room.emit("participant_connected", NS(identity="intruder"))
            self.room.remote_participants["intruder"] = NS(identity="intruder")
        self.room.remote_participants[p.AVATAR_IDENTITY] = self.avatar_p
        self.room.emit("participant_connected", self.avatar_p)
    async def start_session(self, **kwargs):
        assert kwargs["record"] is False
        assert kwargs["room_input_options"].participant_identity == self.identity
        assert kwargs["room_input_options"].video_enabled is False
        assert kwargs["room_input_options"].text_enabled is False
        self.order.append("session_start")
        self.room.emit("participant_disconnected", self.owner)
    async def close_avatar(self):
        self.order.append("avatar_close")
        if self.case == "cleanup_failed":
            raise RuntimeError("synthetic close uncertainty")
    async def close_session(self):
        self.order.append("session_close")
    async def disconnect(self):
        self.order.append("disconnect")
        self.disconnect_signal.set()


@pytest.mark.parametrize("case", ["normal", "failed_start", "unexpected_join", "bad_ticket", "unexpected_initial"])
def test_actual_worker_entrypoint(config, case):
    f = Fixture(config, case)
    if case == "bad_ticket":
        f.ctx.job.metadata = "wrong"
    elif case == "unexpected_initial":
        f.room.remote_participants["intruder"] = NS(identity="intruder")
    invoke = lambda: asyncio.run(p.run_admitted_pilot(f.ctx, config,
        registry=p.AdmissionRegistry(), session_factory=f.factory, avatar_factory=f.avatar_factory))
    if case == "normal":
        assert invoke() == "ended"
        assert f.order == ["connect","new_session","new_avatar","avatar_start",
            "session_start","avatar_close","session_close","disconnect"]
    else:
        with pytest.raises((p.PilotDenied, RuntimeError)):
            invoke()
        assert "session_start" not in f.order
        if case == "bad_ticket":
            assert not f.order
        elif case == "unexpected_initial":
            assert f.order == ["connect","disconnect"]
        else:
            assert f.order[-3:] == ["avatar_close","session_close","disconnect"]
    assert not p._ACTIVE_LOCK.locked()

@pytest.mark.parametrize("url", ["https://example.invalid", "wss://example.invalid"])
def test_configured_livekit_secure_url_normalized_to_browser_contract(config, url):
    env = {
        "FRIDAY_SYNTHESIA_PILOT_ENABLED": "1",
        "FRIDAY_SYNTHESIA_PILOT_AVATAR_ID": config.avatar_id,
        "SYNTHESIA_API_KEY": config.synthesia_key,
        "FRIDAY_SYNTHESIA_PILOT_SIGNING_KEY": config.signing_key,
        "LIVEKIT_URL": url,
        "LIVEKIT_API_KEY": config.livekit_key,
        "LIVEKIT_API_SECRET": config.livekit_secret,
        "FRIDAY_SYNTHESIA_PILOT_GEMINI_KEY": config.gemini_key,
        "FRIDAY_VOICE_LIVE_MODEL": config.model,
    }
    loaded = p.PilotConfig.from_env(env)
    assert loaded.livekit_url == "wss://example.invalid"
    assert p.issue_local_join(loaded, explicit_operator_consent=True)["url"] == loaded.livekit_url


def test_owner_stop_during_paid_start_disconnects_before_waiting_on_remote(config):
    f = Fixture(config, "stop_during_start")
    async def exercise():
        with pytest.raises(p.PilotDenied, match="stopped during avatar startup"):
            await asyncio.wait_for(p.run_admitted_pilot(f.ctx,config,
                registry=p.AdmissionRegistry(), session_factory=f.factory,
                avatar_factory=f.avatar_factory), timeout=1)
    asyncio.run(exercise())
    assert f.order[:5] == ["connect","new_session","new_avatar","avatar_start","disconnect"]
    assert "session_start" not in f.order
    assert f.order[-3:] == ["avatar_close","session_close","disconnect"]
    assert p._CLEANUP_UNVERIFIED.is_set()


@pytest.mark.parametrize("case", ["cleanup_failed", "failed_start"])
def test_unverified_prior_completion_fences_fresh_pilot_admission(config, case):
    f = Fixture(config, case)
    with pytest.raises((p.PilotDenied,RuntimeError)):
        asyncio.run(p.run_admitted_pilot(f.ctx,config,registry=p.AdmissionRegistry(),
            session_factory=f.factory,avatar_factory=f.avatar_factory))
    assert p._CLEANUP_UNVERIFIED.is_set()
    assert f.order[-3:] == ["avatar_close","session_close","disconnect"]
    fresh = Fixture(config, "normal")
    with pytest.raises(p.PilotDenied, match="Prior pilot completion unverified"):
        asyncio.run(p.run_admitted_pilot(fresh.ctx,config,registry=p.AdmissionRegistry(),
            session_factory=fresh.factory,avatar_factory=fresh.avatar_factory))
    assert fresh.order == []
    assert not p._ACTIVE_LOCK.locked()


def test_confirmed_clean_completion_allows_fresh_pilot_admission(config):
    registry = p.AdmissionRegistry()
    for _ in range(2):
        f = Fixture(config,"normal")
        assert asyncio.run(p.run_admitted_pilot(f.ctx,config,registry=registry,
            session_factory=f.factory,avatar_factory=f.avatar_factory)) == "ended"
        assert not p._CLEANUP_UNVERIFIED.is_set()


def test_durable_replay_fence_survives_restart(config, tmp_path):
    state = tmp_path / "pilot-state.json"
    room = "friday-avatar-pilot-" + "a" * 32
    identity = "pilot-owner-" + "b" * 32
    now = 1_700_000_000
    ticket = p._ticket(config, room, identity, now)
    assert p.AdmissionRegistry(state_path=state).consume(
        config, ticket, room, now=now) == identity
    # A fresh registry (worker restart) still refuses the replayed ticket.
    with pytest.raises(p.PilotDenied):
        p.AdmissionRegistry(state_path=state).consume(config, ticket, room, now=now)


def test_durable_cleanup_marker_blocks_admission(config, tmp_path):
    state = tmp_path / "pilot-state.json"
    state.write_text(json.dumps({"used": {}, "cleanup_unverified": True}))
    room = "friday-avatar-pilot-" + "c" * 32
    identity = "pilot-owner-" + "d" * 32
    now = 1_700_000_000
    ticket = p._ticket(config, room, identity, now)
    with pytest.raises(p.PilotDenied):
        p.AdmissionRegistry(state_path=state).consume(config, ticket, room, now=now)


def test_corrupt_durable_state_fails_closed(config, tmp_path):
    state = tmp_path / "pilot-state.json"
    state.write_text("{not json")
    room = "friday-avatar-pilot-" + "e" * 32
    identity = "pilot-owner-" + "f" * 32
    now = 1_700_000_000
    ticket = p._ticket(config, room, identity, now)
    with pytest.raises(p.PilotDenied):
        p.AdmissionRegistry(state_path=state).consume(config, ticket, room, now=now)
