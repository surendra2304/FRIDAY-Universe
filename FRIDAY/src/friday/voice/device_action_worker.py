"""Offline-review adapter from observed finalized RTC utterance to scoped action.

No real RTC admission, transport mount, device action or recording is enabled
here. The host must supply an authenticated loopback action transport and an
owner-approved action-room metadata envelope; never use a general chat key.
"""
from __future__ import annotations

import time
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
