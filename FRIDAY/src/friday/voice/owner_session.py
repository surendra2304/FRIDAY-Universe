"""Short-lived owner voice-room authority; separate from action permission.

A caller identity or LiveKit room name is never authority. Only the server's
explicit owner-authenticated issuance records an active session. The trusted
worker signs one exact request after validating signed participant metadata and
binding it to the participant it actually observed. The server consumes each
assertion once. No owner key or voice signing key enters model prompts.

The in-memory issuer record intentionally fails closed on process restart or
non-affine multi-process routing. Deployments requiring several API workers must
provide an atomic shared registry before enabling this feature.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import secrets
import threading
import time
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

_SESSION_TTL = 300
_ASSERTION_TTL = 15
_MAX_SESSIONS = 128
_MAX_ASSERTIONS = 512
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,119}$")


class VoiceOwnerDenied(ValueError):
    """No trusted owner voice binding; callers must not fall back to actions."""


@dataclass(frozen=True)
class VoiceOwnerBinding:
    session_id: str
    room: str
    identity: str
    participant_sid: str


owner_voice_binding: ContextVar[VoiceOwnerBinding | None] = ContextVar("owner_voice_binding", default=None)


def usable_voice_signing_key(key: Any) -> bool:
    # Dedicated random worker/server secret, not an owner password or API key.
    return isinstance(key, str) and len(key.encode("utf-8")) >= 32 and len(set(key)) >= 12


def _unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise VoiceOwnerDenied("duplicate assertion field")
        out[k] = v
    return out


def _json(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=False).encode("utf-8")


def _encode(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _sign(key: str, purpose: str, payload: dict) -> str:
    if not usable_voice_signing_key(key):
        raise VoiceOwnerDenied("voice signing unavailable")
    body = _encode(_json(payload))
    sig = hmac.new(key.encode("utf-8"), (purpose + "." + body).encode("ascii"), hashlib.sha256).hexdigest()
    return purpose + "." + body + "." + sig


def _verify(key: str, purpose: str, token: Any) -> dict:
    if not usable_voice_signing_key(key) or not isinstance(token, str) or len(token) > 4096:
        raise VoiceOwnerDenied("invalid assertion")
    parts = token.split(".")
    if len(parts) != 3 or parts[0] != purpose:
        raise VoiceOwnerDenied("invalid assertion purpose")
    try:
        raw = base64.b64decode(parts[1] + "=" * (-len(parts[1]) % 4), altchars=b"-_", validate=True)
        if _encode(raw) != parts[1]:
            raise VoiceOwnerDenied("noncanonical assertion")
        signed = (purpose + "." + parts[1]).encode("ascii")
        expected = hmac.new(key.encode("utf-8"), signed, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(parts[2], expected):
            raise VoiceOwnerDenied("invalid assertion signature")
        data = json.loads(raw, object_pairs_hook=_unique)
    except (ValueError, UnicodeError, TypeError):
        raise VoiceOwnerDenied("invalid assertion") from None
    if not isinstance(data, dict):
        raise VoiceOwnerDenied("invalid assertion shape")
    return data


def _checked_id(value):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise VoiceOwnerDenied("invalid identity binding")
    return value


def verify_owner_session_metadata(key: str, metadata: Any, *, room: str, identity: str, now: int | None = None) -> str:
    """Worker side: return verified token only for this observed participant.

    Metadata is a signed, non-secret room binding, not a bearer authorization.
    The server still requires a worker-signed assertion and active issuer state.
    """
    if not isinstance(metadata, str) or len(metadata) > 4096:
        raise VoiceOwnerDenied("missing owner metadata")
    try:
        obj = json.loads(metadata, object_pairs_hook=_unique)
    except (ValueError, TypeError):
        raise VoiceOwnerDenied("invalid owner metadata") from None
    if not isinstance(obj, dict) or set(obj) != {"friday_owner_session"}:
        raise VoiceOwnerDenied("missing owner metadata")
    token = obj["friday_owner_session"]
    claims = _verify(key, "friday-owner-room-v1", token)
    current = int(time.time()) if now is None else now
    if set(claims) != {"session_id", "room", "identity", "iat", "exp"}:
        raise VoiceOwnerDenied("invalid room claims")
    _checked_id(claims["session_id"])
    if claims["room"] != _checked_id(room) or claims["identity"] != _checked_id(identity):
        raise VoiceOwnerDenied("room/identity mismatch")
    if type(claims["iat"]) is not int or type(claims["exp"]) is not int or not (
        claims["iat"] <= current < claims["exp"] and claims["exp"] - claims["iat"] == _SESSION_TTL
    ):
        raise VoiceOwnerDenied("owner session expired")
    return token


def make_voice_bridge_assertion(
    key: str, metadata: str, *, room: str, identity: str, participant_sid: str,
    message: str, operation: str = "chat", now: int | None = None,
) -> str:
    """Trusted worker only. Exact live participant fields, never model inputs."""
    current = int(time.time()) if now is None else now
    token = verify_owner_session_metadata(key, metadata, room=room, identity=identity, now=current)
    if operation not in ("chat", "revoke", "device_action") or not isinstance(message, str) or not message or len(message) > 6000:
        raise VoiceOwnerDenied("invalid voice request")
    return _sign(key, "friday-owner-device-turn-v1" if operation == "device_action" else "friday-owner-turn-v1", {
        "session": token, "room": room, "identity": identity,
        "participant_sid": _checked_id(participant_sid), "iat": current,
        "nonce": secrets.token_hex(16), "operation": operation,
        "message_sha256": hashlib.sha256(message.encode("utf-8")).hexdigest(),
    })


@dataclass
class _Session:
    room: str
    identity: str
    expires: int
    participant_sid: str | None = None
    consumed: set[str] = field(default_factory=set)


class VoiceOwnerSessionRegistry:
    """Store only short-lived bindings; lock issuance and consume atomically."""

    def __init__(self, *, device_action_only: bool = False):
        self._device_action_only = device_action_only is True
        self._sessions: dict[str, _Session] = {}
        self._lock = threading.Lock()

    def _prune(self, now: int):
        for sid, sess in list(self._sessions.items()):
            if sess.expires <= now:
                del self._sessions[sid]

    def issue(self, key: str, *, owner_key_verified: bool, now: int | None = None) -> dict:
        if owner_key_verified is not True or not usable_voice_signing_key(key):
            raise VoiceOwnerDenied("explicit owner authentication required")
        current = int(time.time()) if now is None else now
        with self._lock:
            self._prune(current)
            if len(self._sessions) >= _MAX_SESSIONS:
                raise VoiceOwnerDenied("owner session capacity reached")
            # Server-generated unpredictable room; an anonymous caller could
            # not have obtained a duplicate room token before issuance.
            suffix = secrets.token_hex(13)
            sid = secrets.token_hex(16)
            room, identity = "friday-owner-" + suffix, "owner-owner-" + suffix
            exp = current + _SESSION_TTL
            token = _sign(key, "friday-owner-room-v1", {
                "session_id": sid, "room": room, "identity": identity, "iat": current, "exp": exp,
            })
            self._sessions[sid] = _Session(room, identity, exp)
        return {"session_id": sid, "room": room, "identity": identity,
                "expires_at": exp, "metadata": json.dumps({"friday_owner_session": token})}

    def is_private_room(self, room: str) -> bool:
        # Reserve the whole server-generated owner namespace even following
        # revoke/expiry. Do not permit anonymous minting into a known room.
        return isinstance(room, str) and room.startswith("friday-owner-")

    def revoke(self, session_id: str) -> bool:
        with self._lock:
            return self._sessions.pop(session_id, None) is not None

    def consume(self, key: str, assertion: Any, *, message: str, operation: str = "chat", now: int | None = None) -> VoiceOwnerBinding:
        current = int(time.time()) if now is None else now
        if self._device_action_only != (operation == "device_action"):
            raise VoiceOwnerDenied("separate device-action authority required")
        turn = _verify(key, "friday-owner-device-turn-v1" if self._device_action_only else "friday-owner-turn-v1", assertion)
        if set(turn) != {"session", "room", "identity", "participant_sid", "iat", "nonce", "operation", "message_sha256"}:
            raise VoiceOwnerDenied("invalid turn claims")
        if operation not in ("chat", "revoke", "device_action") or turn["operation"] != operation:
            raise VoiceOwnerDenied("voice operation mismatch")
        if type(turn["iat"]) is not int or not 0 <= current - turn["iat"] <= _ASSERTION_TTL:
            raise VoiceOwnerDenied("voice assertion expired")
        if not isinstance(message, str) or not message or len(message) > 6000:
            raise VoiceOwnerDenied("invalid voice request")
        if not isinstance(turn["message_sha256"], str) or not hmac.compare_digest(
            turn["message_sha256"], hashlib.sha256(message.encode("utf-8")).hexdigest()
        ):
            raise VoiceOwnerDenied("request mismatch")
        room, identity, participant = (_checked_id(turn[k]) for k in ("room", "identity", "participant_sid"))
        nonce = _checked_id(turn["nonce"])
        token = verify_owner_session_metadata(
            key, json.dumps({"friday_owner_session": turn["session"]}),
            room=room, identity=identity, now=current,
        )
        claims = _verify(key, "friday-owner-room-v1", token)
        sid = claims["session_id"]
        with self._lock:
            self._prune(current)
            session = self._sessions.get(sid)
            if session is None or session.room != room or session.identity != identity or session.expires != claims["exp"]:
                raise VoiceOwnerDenied("owner session not active")
            if session.participant_sid is not None and session.participant_sid != participant:
                raise VoiceOwnerDenied("participant changed; reauthenticate room")
            if nonce in session.consumed or len(session.consumed) >= _MAX_ASSERTIONS:
                raise VoiceOwnerDenied("voice assertion already consumed or session exhausted")
            session.participant_sid = participant
            session.consumed.add(nonce)
            return VoiceOwnerBinding(sid, room, identity, participant)


voice_owner_sessions = VoiceOwnerSessionRegistry()
