"""Review-only authenticated scoped-action RTC admission and transport guard."""
from __future__ import annotations

import hmac
import ipaddress
import time
from datetime import timedelta

from fastapi import HTTPException, Request

from friday.remote.device_pairing import DevicePairingDenied
from friday.remote.voice_device_actions import verify_worker_device_metadata
from friday.voice.owner_session import usable_voice_signing_key

_ACTION_ORIGIN = "http://127.0.0.1:10000"
_WORKER_HEADER = "x-friday-device-worker-token"
_FORBIDDEN = ("authorization", "x-friday-api-key", "x-friday-control-token",
              "x-friday-owner-read-token", "x-friday-voice-proof")


class ActionRoomTokenIssuer:
    """Mint only from server-issued scoped enrollment; never caller room fields."""
    def __init__(self, *, enabled=False, signing_key="", api_key="", api_secret="",
                 server_url="", agent_name="friday"):
        self.enabled = enabled is True and usable_voice_signing_key(signing_key)
        self.key = signing_key if self.enabled else ""
        self.api_key, self.api_secret = api_key, api_secret
        self.url, self.agent_name = server_url, agent_name

    def __call__(self, enrollment):
        if not self.enabled or not all((self.api_key, self.api_secret, self.url, self.agent_name)):
            raise DevicePairingDenied("action room issuance disabled")
        room, identity = enrollment["room"], enrollment["identity"]
        metadata = enrollment["worker_metadata"]
        _, scope = verify_worker_device_metadata(self.key, metadata, room=room, identity=identity)
        if (scope["device_id"] != enrollment["device_id"]
                or scope["capabilities"] != enrollment["capabilities"]
                or scope["app_ids"] != enrollment["app_ids"]):
            raise DevicePairingDenied("action enrollment mismatch")
        lifetime = min(enrollment["expires_at"], scope["expires_at"]) - int(time.time())
        if not 0 < lifetime <= 300:
            raise DevicePairingDenied("action enrollment expired")
        # Offline JWT construction. No network call or fallback dispatch.
        from livekit import api
        grants = api.VideoGrants(room_join=True, room=room,
                                 can_update_own_metadata=False,
                                 can_publish=True, can_subscribe=True, can_publish_data=False,
                                 can_publish_sources=['microphone'])
        token = (api.AccessToken(self.api_key, self.api_secret)
                 .with_identity(identity).with_name(identity)
                 .with_metadata(metadata).with_ttl(timedelta(seconds=lifetime))
                 .with_grants(grants)
                 .with_room_config(api.RoomConfiguration(
                     agents=[api.RoomAgentDispatch(agent_name=self.agent_name)]))
                 .to_jwt())
        return {"server_url": self.url, "token": token, "room": room,
                "identity": identity, "agent_dispatch": "token-room-config",
                "scope": "voice_device_action_only", "device_id": scope["device_id"],
                "session_id": enrollment["session_id"], "expires_at": scope["expires_at"]}


def make_device_worker_dependency(*, enabled=False, worker_token="", signing_key="", forbidden_tokens=()):
    """Dedicated secret plus local transport; signed one-shot proof still required."""
    available = (enabled is True and usable_voice_signing_key(worker_token)
                 and usable_voice_signing_key(signing_key) and worker_token != signing_key
                 and not any(worker_token == item for item in forbidden_tokens if item))

    async def require_device_worker(request: Request):
        try:
            local = request.client is not None and ipaddress.ip_address(request.client.host).is_loopback
        except ValueError:
            local = False
        supplied = request.headers.getlist(_WORKER_HEADER)
        if (not available or not local or request.headers.getlist("origin") != [_ACTION_ORIGIN]
                or request.url.query or len(supplied) != 1
                or len(supplied[0]) > 4096 or not hmac.compare_digest(supplied[0].encode(), worker_token.encode())
                or any(name in request.headers for name in _FORBIDDEN)):
            raise HTTPException(403, "Dedicated local device worker transport required",
                                headers={"Cache-Control": "no-store"})
    return require_device_worker
