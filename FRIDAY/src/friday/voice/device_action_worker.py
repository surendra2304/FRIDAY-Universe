"""Offline-review adapter from observed finalized RTC utterance to scoped action.

No real RTC admission, transport mount, device action or recording is enabled
here. The host must supply an authenticated loopback action transport and an
owner-approved action-room metadata envelope; never use a general chat key.
"""
from __future__ import annotations

import time
import json
import httpx
from copy import deepcopy
from typing import Any

from friday.remote.device_pairing import DevicePairingDenied
from friday.remote.voice_device_actions import (
    exact_voice_action_message, make_worker_action_assertion,
    verify_worker_device_metadata, _typed_intent,
)
from friday.voice.owner_session import VoiceOwnerDenied, usable_voice_signing_key

_DENIED = {"status": "denied", "acknowledged": False, "effect_verified": False, "automatic_retry": False}
_UNKNOWN = {"status": "outcome_unknown", "acknowledged": False, "effect_verified": False, "automatic_retry": False}


class WorkerDeviceActionSession:
    """One job's admission, current session turn and scoped dispatch authority."""

    def __init__(self, room, current_session, post_action, *, enabled=False, key="", monotonic=time.monotonic):
        self.room = room
        self.room_name = getattr(room, "name", None)
        self.current_session = current_session
        self.post_action = post_action
        self.enabled = enabled is True and usable_voice_signing_key(key)
        self.key = key if self.enabled else ""
        self.mono = monotonic
        self.bound = None
        self.final = None
        self.used_seq = 0
        self.pending = False
        self.invalidated = False
        self.sequence = 0
        self._attached_sessions = set()
        self._room_attached = False

    def _observed(self):
        if not self.enabled or self.invalidated or getattr(self.room, "name", None) != self.room_name:
            raise DevicePairingDenied("voice action admission unavailable")
        peers = list(self.room.remote_participants.values())
        if len(peers) != 1:
            raise DevicePairingDenied("sole participant required")
        peer = peers[0]
        if not isinstance(getattr(peer, "sid", None), str) or not peer.sid:
            raise DevicePairingDenied("participant SID unavailable")
        original, scope = verify_worker_device_metadata(
            self.key, peer.metadata, room=self.room_name, identity=peer.identity)
        return (peer.identity, peer.sid, peer.metadata, original, scope)

    def admit(self):
        """Authorize tool registration only from the observed signed peer."""
        try:
            observed = self._observed()
            if self.bound is not None and observed != self.bound:
                self.membership_changed()
                return False
            self.bound = observed
            return True
        except (DevicePairingDenied, VoiceOwnerDenied, AttributeError, TypeError):
            return False

    def capture_final(self, text, seq, session):
        self.final = None
        if (not isinstance(text, str) or not text.strip() or len(text) > 1000
                or type(seq) is not int or seq <= self.used_seq or session is None
                or session is not self.current_session()):
            return
        try:
            observed = self._observed()
            if self.bound is not None and observed != self.bound:
                self.membership_changed()
                return
        except (DevicePairingDenied, VoiceOwnerDenied, AttributeError, TypeError):
            if self.bound is not None:
                self.membership_changed()
            return
        self.bound = observed
        self.final = (text, seq, self.mono(), session, observed)

    def membership_changed(self):
        # Any change after binding invalidates this entire action session.
        self.final = None
        if self.bound is not None:
            self.invalidated = True

    def close(self):
        self.final = None
        self.invalidated = True

    def attach_room(self):
        """Use the SDK's actual membership/metadata events; no audio recording."""
        if not self.enabled or self._room_attached:
            return
        self._room_attached = True
        for name in ("participant_connected", "participant_disconnected",
                     "participant_metadata_changed"):
            self.room.on(name, lambda *args: self.membership_changed())

    def attach_session(self, session):
        """Bind only finalized events on the current SDK session."""
        if not self.enabled or session in self._attached_sessions:
            return
        self._attached_sessions.add(session)
        self.final = None

        @session.on("user_input_transcribed")
        def on_transcript(event):
            if session is not self.current_session():
                return
            text = getattr(event, "transcript", "") or ""
            if getattr(event, "is_final", False) is not True:
                # An emerging new utterance may cancel the old request. Never
                # dispatch using a previous final while it is being replaced.
                if text.strip():
                    self.final = None
                return
            self.sequence += 1
            self.capture_final(text, self.sequence, session)

    def _valid(self, record, session):
        if (record is None or self.final is not record or session is None
                or record[3] is not session or session is not self.current_session()
                or not 0 <= self.mono() - record[2] <= 30):
            return False
        try:
            return self._observed() == record[4] == self.bound
        except (DevicePairingDenied, VoiceOwnerDenied, AttributeError, TypeError):
            return False

    async def execute(self, request: str, intent: dict, session: Any) -> dict:
        record = self.final
        if self.pending or not self._valid(record, session):
            return dict(_DENIED)
        transcript, seq, _, _, observed = record
        if request != transcript or seq <= self.used_seq:
            return dict(_DENIED)
        identity, sid, metadata, original, scope = observed
        try:
            # Copy once so a mutable proposal cannot change after proof creation.
            proposed = deepcopy(intent)
            command, args = _typed_intent(proposed)
            if (command not in scope["capabilities"]
                    or (command == "open_app" and args["app_id"] not in scope["app_ids"])):
                return dict(_DENIED)
            exact_voice_action_message(transcript, scope["device_id"], proposed)
            assertion = make_worker_action_assertion(
                self.key, original, room=self.room_name, identity=identity, participant_sid=sid,
                transcript=transcript, device_id=scope["device_id"], intent=proposed,
                explicit_spoken_action_verified=True)
        except (DevicePairingDenied, VoiceOwnerDenied, ValueError, TypeError):
            return dict(_DENIED)
        # No await before this gate: atomic on the job event loop. Once dispatched
        # this utterance is consumed even after timeout, cancellation or malformed
        # acknowledgment. Never retry and do not claim proof of an effect.
        self.used_seq = seq
        self.pending = True
        try:
            receipt = await self.post_action(
                {"transcript": transcript, "device_id": scope["device_id"], "intent": proposed},
                assertion)
            if not self._valid(record, session):
                return dict(_UNKNOWN)
            if (not isinstance(receipt, dict) or receipt.get("device_id") != scope["device_id"]
                    or receipt.get("command") != command or receipt.get("acknowledged") is not True
                    or receipt.get("effect_verified") is not False
                    or receipt.get("automatic_retry") is not False
                    or type(receipt.get("client_reported_ok")) is not bool
                    or not isinstance(receipt.get("request_id"), str) or not receipt["request_id"]):
                return dict(_UNKNOWN)
            return {"status": "client_acknowledged", "acknowledged": True,
                    "client_reported_ok": receipt["client_reported_ok"],
                    "effect_verified": False, "automatic_retry": False}
        except Exception:
            return dict(_UNKNOWN)
        finally:
            self.pending = False


class LoopbackDeviceActionTransport:
    """Dedicated action-only transport; no redirects, proxy or generic credentials."""
    URL = "http://127.0.0.1:10000/api/laptop/scoped/voice/action"

    def __init__(self, *, enabled=False, worker_token="", client=None):
        self.enabled = enabled is True and usable_voice_signing_key(worker_token)
        self.token = worker_token if self.enabled else ""
        self.client = client

    async def __call__(self, body, proof):
        if not self.enabled:
            return None
        if self.client is not None:
            return await self._send(self.client, body, proof)
        async with httpx.AsyncClient(trust_env=False, follow_redirects=False) as client:
            return await self._send(client, body, proof)

    async def _send(self, client, body, proof):
        async with client.stream("POST", self.URL, json=body, headers={
            "Origin": "http://127.0.0.1:10000",
            "x-friday-device-worker-token": self.token,
            "x-friday-device-voice-proof": proof,
        }, timeout=15, follow_redirects=False) as response:
            if response.status_code != 200:
                return None
            raw = bytearray()
            async for chunk in response.aiter_bytes():
                raw.extend(chunk)
                if len(raw) > 8192:
                    return None
            return json.loads(raw)


def make_scoped_device_action_tool(controller: WorkerDeviceActionSession):
    from livekit.agents import RunContext, function_tool

    @function_tool(name="perform_scoped_device_action")
    async def perform_scoped_device_action(context: RunContext, request: str,
                                           action: str, target: str) -> str:
        """For a clearly explicit single current spoken app/open URL/web search.
        Supply the latest COMPLETE finalized utterance verbatim, and one
        literal target from that utterance. No inferred targets, other apps,
        typing, clicking, filesystem, shell or chained steps. Never retry.
        Say whether the paired client acknowledged; do not claim effect proof.
        """
        argument = {"open_app": "app_id", "open_url": "url", "search_web": "query"}.get(action)
        if argument is None:
            return "Scoped device action denied."
        result = await controller.execute(request, {"action": action, "arguments": {argument: target}},
                                          context.session)
        if result["status"] == "client_acknowledged":
            if result["client_reported_ok"]:
                return "The paired laptop reported success; the effect is not independently verified."
            return "The paired laptop reported failure; I will not retry automatically."
        if result["status"] == "outcome_unknown":
            return "The device effect was not confirmed; I will not retry automatically."
        return "Scoped device action denied."

    return perform_scoped_device_action


def build_scoped_voice_tools(base_tools, controller):
    """No model-facing action tool for anonymous, partial or unadmitted calls."""
    tools = list(base_tools)
    if controller is not None and controller.admit():
        tools.append(make_scoped_device_action_tool(controller))
    return tools
