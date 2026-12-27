"""Per-job signed voice reader; no legacy chat, private preload or result cache."""
import asyncio
import hashlib
import json
import logging
import os
import time
from typing import Any

import httpx

from friday.voice.owner_session import (
    VoiceOwnerDenied, make_voice_bridge_assertion,
    usable_voice_signing_key, verify_owner_session_metadata,
)

_log = logging.getLogger(__name__)
_URL = "http://127.0.0.1:10000/api/voice/chat"
_ORIGIN = "http://127.0.0.1:10000"
_DENIED = ("Private voice access is not verified for this current request. "
           "We can still chat here. On the FRIDAY website, choose Start private line "
           "and authenticate in its owner-key field. Never say your key aloud or send it in chat.")
_UNCERTAIN = "The private request was not confirmed. I will not automatically retry."
_MAX_REPLY = 65536


class OwnerVoiceReader:
    """Bind only a sole actual remote RTC participant; no model-supplied identity."""

    def __init__(self, room, get_session, disconnect, *, key=None, client=None,
                 wall_clock=time.time, monotonic=time.monotonic):
        self.room = room
        self.room_name = getattr(room, "name", None)
        self.get_session = get_session
        self.disconnect = disconnect
        self.key = os.getenv("FRIDAY_VOICE_BRIDGE_SIGNING_KEY", "") if key is None else key
        self.client = client
        self.wall = wall_clock
        self.mono = monotonic
        self.bound = None
        self.final = None
        self.used_seq = 0
        # Per-job, not per AgentSession: a reconnect cannot replay old item IDs.
        self._sdk_finals = {}
        self._sdk_finals_exhausted = False
        self.invalidated = False
        self.inflight = None
        self.monitor = None
        self.exposed = False

    def _observed(self):
        if self.invalidated or not usable_voice_signing_key(self.key):
            raise VoiceOwnerDenied("unverified")
        if getattr(self.room, "name", None) != self.room_name:
            raise VoiceOwnerDenied("room changed")
        peers = list(self.room.remote_participants.values())
        if len(peers) != 1:
            raise VoiceOwnerDenied("not a sole remote participant")
        p = peers[0]
        identity, sid, metadata = p.identity, p.sid, p.metadata
        if not isinstance(sid, str) or not sid:
            raise VoiceOwnerDenied("missing SID")
        verify_owner_session_metadata(self.key, metadata, room=self.room_name,
                                      identity=identity, now=int(self.wall()))
        return identity, sid, metadata

    def capture_final(self, text, seq, session):
        # Every later final invalidates the prior request, including partial
        # recognitions that cannot be associated with a verified participant.
        self.final = None
        if self.inflight and not self.inflight.done():
            self.inflight.cancel()
        if not isinstance(text, str) or not text.strip() or len(text) > 6000:
            return
        if type(seq) is not int or seq <= self.used_seq or session is not self.get_session():
            return
        try:
            observed = self._observed()
            if self.bound is not None and observed != self.bound:
                self.invalidate()
                return
        except (VoiceOwnerDenied, AttributeError, TypeError):
            if self.bound is not None:
                self.invalidate()
            return
        self.bound = observed
        self.final = (text, seq, self.mono(), session, observed)
        if self.monitor is None:
            self.monitor = asyncio.create_task(self._watch_binding())

    def capture_sdk_final(self, text, seq, session, item_id):
        """Authorize only the first bounded, identifiable SDK final per job.

        Retain only a digest and sequence, never extra transcript copies. Do
        not evict IDs and later accidentally trust a replay; once the bounded
        ledger fills, signed reads fail closed for this job. Conversation and
        native transcript display are independent of this authority.
        """
        if session is None or session is not self.get_session():
            return
        if not isinstance(item_id, str) or not item_id.strip() or len(item_id) > 256:
            self.retire_final(session)
            return
        # A known stable item must be checked before rejecting malformed text.
        # Otherwise a stale empty/oversized replay can clear a newer final.
        prior = self._sdk_finals.get(item_id)
        valid_text = isinstance(text, str) and bool(text.strip()) and len(text) <= 6000
        digest = (hashlib.sha256(text.encode("utf-8", errors="surrogatepass")).digest()
                  if valid_text else None)
        if prior is not None:
            if prior[0] != digest:
                self.retire_final(session, expected_seq=prior[1])
            return
        if self._sdk_finals_exhausted or len(self._sdk_finals) >= 128:
            self._sdk_finals_exhausted = True
            self.retire_final(session)
            return
        # Even a first malformed final is a seen item. Tombstone it before
        # returning, so a later replay with valid text cannot grant authority.
        valid_seq = type(seq) is int and seq > self.used_seq
        self._sdk_finals[item_id] = (digest if valid_seq else None, seq if valid_seq else -1)
        if not valid_text or not valid_seq:
            self.retire_final(session)
            return
        self.capture_final(text, seq, session)

    def retire_final(self, session, *, expected_seq=None):
        """Retire prior speech authority on a genuine new current-session interim.

        Do not invalidate the RTC membership or disconnect: the next verified
        final can still be captured. A late response must not survive the turn.
        """
        if session is None or session is not self.get_session():
            return
        if expected_seq is not None and (self.final is None or self.final[1] != expected_seq):
            return
        self.final = None
        if self.inflight and not self.inflight.done():
            self.inflight.cancel()

    def membership_changed(self):
        # Once bound, never authorize a replacement participant, even if the
        # identity string reappears. Close the entire private realtime session
        # so already-returned sensitive text cannot be replayed to a new peer.
        self.final = None
        if self.bound is not None:
            self.invalidate()

    def invalidate(self):
        if self.invalidated:
            return
        self.invalidated = True
        self.final = None
        if self.inflight and not self.inflight.done():
            self.inflight.cancel()
        if self.bound is not None:
            self.disconnect()

    async def _watch_binding(self):
        try:
            while not self.invalidated:
                await asyncio.sleep(0.2)
                try:
                    if self._observed() != self.bound:
                        self.invalidate()
                except (VoiceOwnerDenied, AttributeError, TypeError):
                    self.invalidate()
        except asyncio.CancelledError:
            return

    def close(self):
        self.invalidated = True
        self.final = None
        if self.inflight and not self.inflight.done():
            self.inflight.cancel()
        if self.monitor and not self.monitor.done():
            self.monitor.cancel()

    def _valid_final(self, record, session):
        if self.invalidated or self.final != record or session is not self.get_session():
            return False
        text, seq, timestamp, captured_session, observed = record
        if session is None or captured_session is not session or not 0 <= self.mono() - timestamp <= 60:
            return False
        try:
            return self._observed() == observed == self.bound
        except (VoiceOwnerDenied, AttributeError, TypeError):
            return False

    async def execute(self, request: str, session: Any) -> str:
        record = self.final
        if record is None or not self._valid_final(record, session):
            return _DENIED
        # Exact observed final, not a model-reconstructed or merged instruction.
        text, seq, _, _, observed = record
        if request != text or seq <= self.used_seq or self.inflight is not None:
            return _DENIED
        self.used_seq = seq
        try:
            identity, sid, metadata = observed
            proof = make_voice_bridge_assertion(
                self.key, metadata, room=self.room_name, identity=identity,
                participant_sid=sid, message=text, now=int(self.wall()),
            )
        except VoiceOwnerDenied:
            return _DENIED
        self.inflight = asyncio.create_task(self._post(text, proof))
        try:
            result = await asyncio.wait_for(self.inflight, timeout=45)
            if not self._valid_final(record, session):
                return _DENIED
            # Do not accept action-shaped or malformed responses, even from
            # the correct route. Only the typed semantic reader may speak.
            if result is None:
                return _UNCERTAIN
            self.exposed = True
            if isinstance(result, tuple) and len(result) == 2:
                reply, receipt_kind = result
                # Only log after exact current participant/final still valid.
                if receipt_kind in {"stratex_stored_aggregate_confirmed", "inference_catalogue_confirmed", "memora_owner_search_confirmed", "read_not_confirmed"}:
                    _log.info("VOICE_ACCEPTANCE_WORKER signed_result_delivered_to_current_session=%s", receipt_kind)
                return reply
            return result
        except asyncio.CancelledError:
            # External cancellation propagates; stale response is never reused.
            if not self._valid_final(record, session):
                return _DENIED
            raise
        except (httpx.HTTPError, TimeoutError, ValueError):
            return _UNCERTAIN
        finally:
            if self.inflight and not self.inflight.done():
                self.inflight.cancel()
            self.inflight = None

    async def revoke_current_end(self, session):
        """Best-effort one-use revoke of this actual private voice binding only.

        Public rooms have no issuer session. This is not a generic action
        token, and an uncertain revocation never prevents an explicit hangup.
        """
        if not isinstance(self.room_name, str) or not self.room_name.startswith("friday-owner-"):
            return None
        if session is not self.get_session() or self.invalidated:
            return False
        try:
            observed = self._observed()
            if self.bound != observed:
                return False
            identity, sid, metadata = observed
            proof = make_voice_bridge_assertion(
                self.key, metadata, room=self.room_name, identity=identity,
                participant_sid=sid, message="revoke voice owner session",
                operation="revoke", now=int(self.wall()),
            )
            if self.client is None:
                async with httpx.AsyncClient(trust_env=False, follow_redirects=False) as client:
                    return await self._revoke(client, proof)
            return await self._revoke(self.client, proof)
        except (VoiceOwnerDenied, AttributeError, TypeError, ValueError, httpx.HTTPError):
            return False

    async def _revoke(self, client, proof):
        async with client.stream("POST", "http://127.0.0.1:10000/api/voice/session/revoke",
                                 headers={"Origin": _ORIGIN, "x-friday-voice-proof": proof},
                                 timeout=2, follow_redirects=False) as response:
            if response.status_code != 200:
                return False
            content = bytearray()
            async for chunk in response.aiter_bytes():
                content.extend(chunk)
                if len(content) > 1024:
                    return False
            data = json.loads(content)
            return isinstance(data, dict) and set(data) == {"revoked"} and data["revoked"] is True

    async def _post(self, text, proof):
        if self.client is None:
            async with httpx.AsyncClient(trust_env=False, follow_redirects=False) as client:
                return await self._send(client, text, proof)
        return await self._send(self.client, text, proof)

    async def _send(self, client, text, proof):
        async with client.stream("POST", _URL, json={"message": text}, headers={
            "Origin": _ORIGIN, "x-friday-voice-proof": proof,
        }, timeout=45, follow_redirects=False) as response:
            if response.status_code != 200:
                return _DENIED if response.status_code in (401, 403) else None
            content = bytearray()
            async for chunk in response.aiter_bytes():
                content.extend(chunk)
                if len(content) > _MAX_REPLY:
                    return None
            data = json.loads(content)
        if not isinstance(data, dict) or not isinstance(data.get("metadata"), dict):
            return None
        meta = data["metadata"]
        disposition = meta.get("semantic_disposition")
        if (meta.get("action_authorized") is not False
                or meta.get("read_only") is not True):
            return _DENIED
        if disposition != "read":
            # Bounded, truthful no-result response from the signed read route.
            # Never relay action-shaped or success-claiming non-read content.
            if (disposition not in {"clarify", "conversation", "action", "denied", "unavailable"}
                    or meta.get("success") is not False
                    or meta.get("agent_results") != {}):
                return _DENIED
        reply = data.get("reply")
        if not isinstance(reply, str) or not reply.strip() or len(reply) > 6000:
            return None
        from friday.voice.acceptance_metadata import signed_read_receipt_kind
        return reply, signed_read_receipt_kind(meta)


def make_owner_read_tool(reader: OwnerVoiceReader):
    from livekit.agents import RunContext, function_tool

    @function_tool(name="read_verified_owner_data")
    async def read_verified_owner_data(context: RunContext, request: str) -> str:
        """Request a current specialist read only when the user asks for one.
        Pass their latest finalized spoken request verbatim. Never infer an
        identity, reconstruct wording, retry a denial, or request a change.
        The tool verifies the actual RTC participant and returns scoped evidence;
        relay the qualifications faithfully, never invent a result.
        """
        return await reader.execute(request, context.session)

    return read_verified_owner_data
