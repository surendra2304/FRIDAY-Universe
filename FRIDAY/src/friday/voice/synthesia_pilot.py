"""Opt-in, single-room Synthesia pilot; isolated from ordinary FRIDAY calls.

Uses the existing Gemini Live/LiveKit voice stack, without owner memories,
specialist tools, device actions or production service changes. This is a
separately started operator demo and a reusable pre-session-start seam.
"""
from __future__ import annotations

import asyncio
import base64
from dataclasses import dataclass, field
from datetime import timedelta
import hashlib
import hmac
import json
import logging
import os
from pathlib import Path
import re
import secrets
import sys
import threading
import time
from typing import Mapping
from urllib.parse import urlsplit

LOG = logging.getLogger(__name__)
PILOT_AGENT_NAME = "friday-synthesia-pilot"
AVATAR_IDENTITY = "friday-pilot-avatar"
ADMISSION_TTL = 120
SESSION_LIMIT_SECONDS = 90
_ID = re.compile(r"^[a-zA-Z0-9_-]{1,100}$")
_ROOM = re.compile(r"^friday-avatar-pilot-[0-9a-f]{32}$")
_USER = re.compile(r"^pilot-owner-[0-9a-f]{32}$")
_PROMPT = (
    "You are FRIDAY, a friendly AI companion in a limited interactive avatar "
    "pilot. Speak naturally and briefly; answer the user in English by default "
    "and in Telugu if addressed in Telugu. Respond to the actual conversation; "
    "never pretend to have personal memory, device access, or specialist results. "
    "This pilot has no tools or private memory. Clearly disclose that you are "
    "an AI avatar if asked and never impersonate a human."
)
_ACTIVE_LOCK = threading.Lock()
_CLEANUP_UNVERIFIED = threading.Event()
_STATE_LOCK = threading.Lock()


def _state_path():
    configured = os.environ.get("FRIDAY_SYNTHESIA_PILOT_STATE_FILE", "").strip()
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".cache" / "friday-synthesia-pilot-state.json"


def _load_state(path):
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"used": {}, "cleanup_unverified": False}
    except OSError:
        raise PilotDenied("Pilot room admission denied") from None
    try:
        state = json.loads(raw)
        if (not isinstance(state, dict) or set(state) != {"used", "cleanup_unverified"}
                or not isinstance(state["used"], dict)
                or type(state["cleanup_unverified"]) is not bool
                or len(state["used"]) > 512
                or any(not re.fullmatch(r"[0-9a-f]{32}", k) or type(v) is not int
                       for k, v in state["used"].items())):
            raise ValueError
    except (ValueError, TypeError):
        raise PilotDenied("Pilot room admission denied") from None
    return state


def _save_state(path, state):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except OSError:
        raise PilotDenied("Pilot room admission denied") from None


def _cleanup_unverified():
    if _CLEANUP_UNVERIFIED.is_set():
        return True
    with _STATE_LOCK:
        return _load_state(_state_path())["cleanup_unverified"]


def _mark_cleanup_unverified():
    _CLEANUP_UNVERIFIED.set()
    with _STATE_LOCK:
        path = _state_path()
        try:
            state = _load_state(path)
        except PilotDenied:
            state = {"used": {}, "cleanup_unverified": True}
        state["cleanup_unverified"] = True
        _save_state(path, state)


class PilotDenied(RuntimeError):
    """A pilot was not authorized or its bounded lifecycle could not finish."""


@dataclass(frozen=True)
class PilotConfig:
    avatar_id: str
    synthesia_key: str = field(repr=False)
    signing_key: str = field(repr=False)
    livekit_url: str
    livekit_key: str = field(repr=False)
    livekit_secret: str = field(repr=False)
    gemini_key: str = field(repr=False)
    model: str
    voice: str

    @classmethod
    def from_env(cls, env: Mapping[str, str]):
        if env.get("FRIDAY_SYNTHESIA_PILOT_ENABLED") != "1":
            return None
        names = (
            "FRIDAY_SYNTHESIA_PILOT_AVATAR_ID", "SYNTHESIA_API_KEY",
            "FRIDAY_SYNTHESIA_PILOT_SIGNING_KEY", "LIVEKIT_URL",
            "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET",
            "FRIDAY_SYNTHESIA_PILOT_GEMINI_KEY", "FRIDAY_VOICE_LIVE_MODEL",
        )
        values = [env.get(name, "").strip() for name in names]
        if not all(values):
            raise PilotDenied("Required pilot-only server configuration is missing")
        avatar, synthesia, signing, url, lk_key, lk_secret, gemini, model = values
        if (not _ID.fullmatch(avatar) or len(signing) < 32 or len(set(signing)) < 12
                or signing in (synthesia, lk_key, lk_secret, gemini)
                or len({synthesia, lk_key, lk_secret, gemini}) != 4):
            raise PilotDenied("Invalid avatar identifier or non-distinct pilot credentials")
        try:
            p = urlsplit(url)
            if (p.scheme not in ("https", "wss") or not p.hostname
                    or p.username or p.password or p.query or p.fragment):
                raise ValueError
        except ValueError:
            raise PilotDenied("Invalid secure LiveKit endpoint") from None
        # Never send room tokens to a configured arbitrary Synthesia endpoint.
        if env.get("SYNTHESIA_API_URL", "").strip() not in (
                "", "https://developers.synthesia.io"):
            raise PilotDenied("Unexpected Synthesia API endpoint")
        return cls(avatar, synthesia, signing, p._replace(scheme="wss").geturl(), lk_key, lk_secret, gemini,
                   model, env.get("FRIDAY_VOICE_NAME", "Aoede").strip() or "Aoede")


def _encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _canonical(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def _mac(key: str, body: str) -> str:
    return hmac.new(key.encode(), ("friday-avatar-pilot-v1." + body).encode(),
                    hashlib.sha256).hexdigest()


def _ticket(config: PilotConfig, room: str, identity: str, now: int) -> str:
    body = _encode(_canonical({"room": room, "identity": identity,
        "avatar": config.avatar_id, "iat": now, "exp": now + ADMISSION_TTL,
        "nonce": secrets.token_hex(16), "purpose": "synthesia_pilot_consent"}))
    return body + "." + _mac(config.signing_key, body)


class AdmissionRegistry:
    """Durable replay fence: consumed nonces survive worker restart.

    With state_path set (the default worker registry), nonces and the
    cleanup-unverified marker persist in a 0600 state file and any
    unreadable/corrupt state fails closed. Tests may pass state_path=None
    for an isolated in-memory registry.
    """
    def __init__(self, state_path=None):
        self._used = {}
        self._lock = threading.Lock()
        self._state_path = state_path

    def consume(self, config: PilotConfig, ticket: str, room: str, *,
                now: int | None = None) -> str:
        now = int(time.time()) if now is None else now
        if not isinstance(ticket, str) or len(ticket) > 1600 or not _ROOM.fullmatch(room):
            raise PilotDenied("Pilot room admission denied")
        try:
            body, signature = ticket.split(".")
            if not hmac.compare_digest(signature, _mac(config.signing_key, body)):
                raise ValueError
            raw = base64.b64decode(body + "=" * (-len(body) % 4),
                                   altchars=b"-_", validate=True)
            if _encode(raw) != body:
                raise ValueError
            claims = json.loads(raw)
            if set(claims) != {"room","identity","avatar","iat","exp","nonce","purpose"}:
                raise ValueError
            if (_canonical(claims) != raw or claims["room"] != room
                    or not _USER.fullmatch(claims["identity"])
                    or claims["avatar"] != config.avatar_id
                    or claims["purpose"] != "synthesia_pilot_consent"
                    or not re.fullmatch(r"[0-9a-f]{32}", claims["nonce"])
                    or type(claims["iat"]) is not int or type(claims["exp"]) is not int
                    or claims["exp"] - claims["iat"] != ADMISSION_TTL
                    or not claims["iat"] <= now < claims["exp"]):
                raise ValueError
        except (ValueError, TypeError, AttributeError, UnicodeError):
            raise PilotDenied("Pilot room admission denied") from None
        with self._lock:
            if self._state_path is None:
                self._used = {k:v for k,v in self._used.items() if v > now}
                if claims["nonce"] in self._used or len(self._used) >= 128:
                    raise PilotDenied("Pilot room admission denied")
                self._used[claims["nonce"]] = claims["exp"]
            else:
                with _STATE_LOCK:
                    state = _load_state(self._state_path)
                    state["used"] = {k:v for k,v in state["used"].items() if v > now}
                    if (state["cleanup_unverified"]
                            or claims["nonce"] in state["used"]
                            or len(state["used"]) >= 128):
                        raise PilotDenied("Pilot room admission denied")
                    state["used"][claims["nonce"]] = claims["exp"]
                    _save_state(self._state_path, state)
        return claims["identity"]


_ADMISSIONS = AdmissionRegistry(state_path=_state_path())


def issue_local_join(config: PilotConfig, *, explicit_operator_consent: bool,
                     now: int | None = None) -> dict:
    """Mint locally only with explicit consent. No network or provider call."""
    if explicit_operator_consent is not True:
        raise PilotDenied("Explicit avatar pilot consent is required")
    from livekit import api
    current = int(time.time()) if now is None else now
    room = "friday-avatar-pilot-" + secrets.token_hex(16)
    identity = "pilot-owner-" + secrets.token_hex(16)
    ticket = _ticket(config, room, identity, current)
    token = (api.AccessToken(config.livekit_key, config.livekit_secret)
        .with_identity(identity)
        .with_grants(api.VideoGrants(room_join=True, room=room,
            can_publish=True, can_subscribe=True, can_publish_data=False,
            can_publish_sources=["microphone"]))
        .with_ttl(timedelta(seconds=ADMISSION_TTL))
        .with_room_config(api.RoomConfiguration(sync_streams=True,
            max_participants=3, empty_timeout=60,
            agents=[api.RoomAgentDispatch(agent_name=PILOT_AGENT_NAME, metadata=ticket)]))
        .to_jwt())
    return {"url": config.livekit_url, "token": token,
            "avatar_identity": AVATAR_IDENTITY, "expires_at": current + ADMISSION_TTL}


def _avatar_factory(config: PilotConfig):
    from livekit.plugins import synthesia
    return synthesia.AvatarSession(
        synthesia.AvatarConfig(avatar_ids=[config.avatar_id]),
        api_key=config.synthesia_key,
        api_url="https://developers.synthesia.io",
        join_timeout=60.0,
        avatar_participant_identity=AVATAR_IDENTITY,
        avatar_participant_name="FRIDAY interactive AI avatar",
    )


def _session_factory(config: PilotConfig):
    # Same LiveKit AgentSession / Gemini Live path used by ordinary FRIDAY.
    # Dedicated pilot model/key: no private memory, no specialist tool registry.
    from livekit.agents import AgentSession, Agent
    from livekit.plugins import google
    model = google.realtime.RealtimeModel(api_key=config.gemini_key,
        model=config.model, voice=config.voice, instructions=_PROMPT)
    return AgentSession(llm=model), Agent(instructions=_PROMPT)


async def _close(resource, name):
    if resource is None:
        return True
    try:
        await asyncio.wait_for(resource.aclose(), timeout=5)
        return True
    except Exception:
        LOG.warning("Avatar pilot cleanup unavailable: %s", name)
        return False


async def start_avatar_then_session(avatar, session, agent, room, config, *, owner_identity, may_start=lambda: True, stop_event=None):
    """Reviewed seam for FRIDAY _start: attach before AgentSession.start.

    Never skip waiting for the avatar to join, since async init failure on
    new plugin versions can leave audio silent. No automatic paid retries.
    """
    startup = asyncio.create_task(asyncio.wait_for(avatar.start(session, room=room,
        livekit_url=config.livekit_url, livekit_api_key=config.livekit_key,
        livekit_api_secret=config.livekit_secret), timeout=65))
    watcher = asyncio.create_task(stop_event.wait()) if stop_event is not None else None
    try:
        if watcher is not None:
            await asyncio.wait({startup, watcher}, return_when=asyncio.FIRST_COMPLETED)
            if watcher.done() and not startup.done():
                # Owner left during chargeable startup. Close the local room
                # promptly; do not cancel/retry the remote request blindly.
                # The SDK may still be resolving a session creation. Await its
                # existing bound before cleanup; the caller fences new work.
                try:
                    await asyncio.wait_for(room.disconnect(), timeout=5)
                except Exception:
                    LOG.warning("Avatar pilot room close unverified during startup")
                await startup
                raise PilotDenied("Pilot stopped during avatar startup")
        await startup
    finally:
        if watcher is not None:
            watcher.cancel()
            await asyncio.gather(watcher, return_exceptions=True)
        if not startup.done():
            startup.cancel()
            await asyncio.gather(startup, return_exceptions=True)
    if not may_start():
        raise PilotDenied("Pilot admission changed during avatar startup")
    from livekit.agents.voice.room_io import RoomInputOptions
    await asyncio.wait_for(session.start(agent=agent, room=room, record=False,
        room_input_options=RoomInputOptions(participant_identity=owner_identity,
            video_enabled=False, text_enabled=False)),
                           timeout=20)


async def run_admitted_pilot(ctx, config, *, registry=_ADMISSIONS,
                             session_factory=_session_factory,
                             avatar_factory=_avatar_factory):
    """Real worker entrypoint; injectable constructors are only for tests."""
    if config is None:
        raise PilotDenied("Avatar pilot disabled")
    if not _ACTIVE_LOCK.acquire(blocking=False):
        raise PilotDenied("Pilot already active")
    try:
        cleanup_unverified = _cleanup_unverified()
    except PilotDenied:
        _ACTIVE_LOCK.release()
        raise PilotDenied("Prior pilot completion unverified; reconcile before restart") from None
    if cleanup_unverified:
        _ACTIVE_LOCK.release()
        raise PilotDenied("Prior pilot completion unverified; reconcile before restart")
    avatar = session = None
    attempted_connect = False
    startup_attempted = False
    startup_completed = False
    cleanup_ok = True
    resources_closed = False
    room_closed = False
    stop = asyncio.Event()
    try:
        room_name = ctx.job.room.name
        identity = registry.consume(config, ctx.job.metadata, room_name)
        from livekit.agents import AutoSubscribe
        attempted_connect = True
        await asyncio.wait_for(ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY), 15)
        if ctx.room.name != room_name:
            raise PilotDenied("Pilot room mismatch")
        participant = await asyncio.wait_for(ctx.wait_for_participant(identity=identity), 15)
        if participant.identity != identity or not participant.sid:
            raise PilotDenied("Pilot participant mismatch")
        if set(ctx.room.remote_participants) != {identity}:
            raise PilotDenied("Unexpected participant in pilot room")

        @ctx.room.on("participant_disconnected")
        def _participant_left(p):
            if p.identity in (identity, AVATAR_IDENTITY):
                stop.set()

        @ctx.room.on("participant_connected")
        def _participant_joined(p):
            if p.identity != AVATAR_IDENTITY:
                stop.set()

        @ctx.room.on("disconnected")
        def _room_disconnected(*_):
            stop.set()

        if stop.is_set() or set(ctx.room.remote_participants) != {identity}:
            raise PilotDenied("Pilot admission changed before startup")
        session, agent = session_factory(config)
        avatar = avatar_factory(config)
        @avatar.on("error")
        def _avatar_error(*_):
            LOG.warning("Avatar pilot stopped: rendering transport unavailable")
            stop.set()

        @avatar.on("session_ended")
        def _avatar_end(*_):
            stop.set()

        startup_attempted = True
        await start_avatar_then_session(avatar, session, agent, ctx.room, config,
            owner_identity=identity, stop_event=stop,
            may_start=lambda: not stop.is_set() and set(ctx.room.remote_participants) == {identity, AVATAR_IDENTITY})
        startup_completed = True
        if stop.is_set():
            return "ended"
        # User speaks first; this avoids imposing bilingual canned greetings.
        # No private recording or auto-retry; Stop/disconnect ends the call.
        try:
            await asyncio.wait_for(stop.wait(), timeout=SESSION_LIMIT_SECONDS)
        except TimeoutError:
            LOG.info("Avatar pilot reached controlled duration limit")
        return "ended"

    finally:
        # Release output routing before closing session and then room.
        try:
            try:
                cleanup_ok = await _close(avatar, "avatar") and cleanup_ok
            finally:
                cleanup_ok = await _close(session, "agent session") and cleanup_ok
            resources_closed = True
        finally:
            try:
                if attempted_connect:
                    await asyncio.wait_for(ctx.room.disconnect(), timeout=5)
                room_closed = True
            except Exception:
                cleanup_ok = False
                LOG.warning("Avatar pilot room close unverified")
            finally:
                if not (cleanup_ok and resources_closed and room_closed) or (startup_attempted and not startup_completed):
                    try:
                        _mark_cleanup_unverified()
                    except PilotDenied:
                        _CLEANUP_UNVERIFIED.set()
                    LOG.warning("Avatar pilot admission closed: prior completion unverified")
                _ACTIVE_LOCK.release()
        if not cleanup_ok:
            raise PilotDenied("Pilot cleanup unverified; reconcile before restart")


async def entrypoint(ctx):
    try:
        config = PilotConfig.from_env(os.environ)
        await run_admitted_pilot(ctx, config)
    except PilotDenied:
        LOG.warning("Avatar pilot unavailable or not authorized")
    except Exception as exc:
        # Avoid provider error bodies, transcripts, URLs or keys in diagnostics.
        LOG.warning("Avatar pilot failed: %s", type(exc).__name__)
    finally:
        ctx.shutdown(reason="Pilot ended")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "issue":
        if len(sys.argv) != 3:
            raise SystemExit("Use: python src/friday/voice/synthesia_pilot.py issue PRIVATE_OUTPUT_FILE")
        config = PilotConfig.from_env(os.environ)
        if config is None:
            raise SystemExit("Avatar pilot is disabled")
        print("This opt-in pilot shares your speech with LiveKit and the Gemini voice provider; "
              "Synthesia renders the agent speech in the same private room. "
              "Do not speak private or sensitive information. Provider usage may consume credits.")
        answer = input("Type START PILOT to consent and mint one 120-second token: ")
        value = issue_local_join(config, explicit_operator_consent=answer == "START PILOT")
        path = Path(sys.argv[2]).expanduser()
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(value, f)
        print("Private token file created. Open it only in the local pilot page; expires in 120 seconds.")
        return
    if PilotConfig.from_env(os.environ) is None:
        raise SystemExit("Avatar pilot is disabled")
    from livekit.agents import WorkerOptions, JobExecutorType, cli
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, agent_name=PILOT_AGENT_NAME,
        job_executor_type=JobExecutorType.THREAD, num_idle_processes=0))


if __name__ == "__main__":
    main()
