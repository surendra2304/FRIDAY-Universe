"""Short-lived one-use browser voice-room issuance, separate from text/control.

The caller must first pass explicit owner key authentication. Store only
opaque-token and control-session hashes; no owner key or bearer values.
Registry is process-local, intentionally failing closed on non-affine routing.
"""
from __future__ import annotations
import hashlib
import hmac
import secrets
import threading
import time

VOICE_ISSUE_AUDIENCE = "/api/livekit/owner-token"
VOICE_ISSUE_HEADER = "x-friday-voice-issuance"
VOICE_CONTROL_HEADER = "x-friday-voice-control-session"
_TTL = 30
_MAX = 128


class VoiceIssuanceDenied(ValueError):
    pass


def _digest(value: str) -> str:
    if not isinstance(value, str) or not value or len(value) > 4096:
        raise VoiceIssuanceDenied("invalid voice issuance credential")
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class VoiceIssuanceRegistry:
    def __init__(self):
        self._lock = threading.Lock()
        self._tickets = {}

    def _prune(self, now: int):
        for ticket, record in list(self._tickets.items()):
            if record[2] <= now:
                del self._tickets[ticket]

    def issue(self, *, explicit_owner_verified: bool, now: int | None = None):
        current = int(time.time()) if now is None else now
        if explicit_owner_verified is not True:
            raise VoiceIssuanceDenied("explicit owner verification required")
        expires = current + _TTL
        # Unlike the generic control token, this is random per browser exchange
        # and is not accepted by any other route.
        control = "fvc1." + secrets.token_urlsafe(32)
        control_digest = _digest(control)
        with self._lock:
            self._prune(current)
            if len(self._tickets) >= _MAX:
                raise VoiceIssuanceDenied("voice issuance capacity reached")
            ticket = "fvi1." + secrets.token_urlsafe(32)
            self._tickets[_digest(ticket)] = (control_digest, VOICE_ISSUE_AUDIENCE, expires)
        return {"token": ticket, "voice_control_session": control,
                "expires_at": expires, "audience": VOICE_ISSUE_AUDIENCE}

    def consume(self, ticket: str, control: str, *, audience: str,
                now: int | None = None):
        current = int(time.time()) if now is None else now
        digest, control_digest = _digest(ticket), _digest(control)
        with self._lock:
            self._prune(current)
            record = self._tickets.get(digest)
            if record is None or audience != VOICE_ISSUE_AUDIENCE or record[1] != audience:
                raise VoiceIssuanceDenied("voice issuance expired, revoked or wrong scope")
            if not hmac.compare_digest(record[0], control_digest):
                raise VoiceIssuanceDenied("voice issuance session mismatch")
            del self._tickets[digest]

    def revoke(self, ticket: str, control: str, *, now: int | None = None):
        self.consume(ticket, control, audience=VOICE_ISSUE_AUDIENCE, now=now)


voice_issuance = VoiceIssuanceRegistry()
