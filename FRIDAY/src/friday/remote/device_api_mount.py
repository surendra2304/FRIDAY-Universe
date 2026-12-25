"""Explicit opt-in wiring for the scoped laptop voice transport.

No production enablement, pairing or device call occurs at import time.
The ordinary laptop bridge and chat/voice owner-read routes are untouched.
"""
from __future__ import annotations
from urllib.parse import urlsplit
from typing import Mapping

from fastapi import HTTPException, Request, Response

from friday.remote.device_action_admission import ActionRoomTokenIssuer, make_device_worker_dependency
from friday.remote.device_pairing import DevicePairingAuthority
from friday.remote.scoped_device_transport import BoundedPublicResolver
from friday.remote.voice_device_actions import build_voice_device_candidate
from friday.voice.owner_session import usable_voice_signing_key

PREFIX = "/api/laptop/scoped"

def mount_scoped_device_api(app, *, env: Mapping[str,str], owner_secret: str,
                            owner_dependency, resolve_addresses=None):
    """Mount only with separate API opt-in and valid non-reused worker credentials.

    No caller-provided room identity, generic control authorization, broad
    laptop commands, arbitrary input, files, shell or private owner-read grant.
    """
    if (env.get("FRIDAY_SCOPED_DEVICE_API_ENABLED") != "1"
            or env.get("FRIDAY_VOICE_DEVICE_ACTION_ENABLED") != "1"):
        return None
    key = env.get("FRIDAY_VOICE_DEVICE_SIGNING_KEY", "")
    worker = env.get("FRIDAY_VOICE_DEVICE_WORKER_TOKEN", "")
    reader = env.get("FRIDAY_VOICE_BRIDGE_SIGNING_KEY", "")
    lk_key = env.get("LIVEKIT_API_KEY", "")
    lk_secret = env.get("LIVEKIT_API_SECRET", "")
    url = env.get("LIVEKIT_URL", "")
    agent_name = env.get("FRIDAY_VOICE_AGENT_NAME", "friday")
    forbidden = (owner_secret, reader, lk_key, lk_secret)
    if (not owner_secret or not usable_voice_signing_key(key)
            or not usable_voice_signing_key(worker) or key == worker
            or key in forbidden or worker in forbidden or not all((lk_key,lk_secret,agent_name))):
        return None
    try:
        parsed = urlsplit(url)
        if (parsed.scheme not in {"wss","https"} or not parsed.hostname
                or parsed.username is not None or parsed.password is not None
                or parsed.query or parsed.fragment or parsed.path not in ("","/")
                or url != url.strip() or any(ord(ch)<=32 or ord(ch)==127 for ch in url)):
            return None
        _ = parsed.port
        normalized_url = parsed._replace(scheme="wss").geturl()
    except (TypeError,ValueError):
        return None
    # Reject mounting twice: separate route/authority instances would create
    # inconsistent one-shot pairing/enrollment state.
    # FastAPI versions may represent included routers as lazy wrappers, so
    # checking route.path alone is insufficient. State binds this factory
    # to exactly one authority instance in the actual app.
    if (getattr(app.state,"friday_scoped_device_api_mounted",False)
            or any(getattr(route,"path","").startswith(PREFIX+"/") for route in app.routes)):
        raise RuntimeError("scoped device API is already mounted")
    async def explicit_owner(request: Request, response: Response):
        # Require exactly one ordinary explicit owner credential. Never accept
        # browser control/read tokens, worker proof or ambiguous duplicate headers.
        api = request.headers.getlist("x-friday-api-key")
        bearer = request.headers.getlist("authorization")
        if (len(api)+len(bearer) != 1 or request.url.query
                or any(h in request.headers for h in (
                    "x-friday-control-token","x-friday-owner-read-token",
                    "x-friday-device-worker-token","x-friday-device-voice-proof",
                    "x-friday-voice-proof","x-friday-device-token"))):
            raise HTTPException(403,"Explicit unambiguous owner credential required",
                                headers={"Cache-Control":"no-store"})
        await owner_dependency(request,response)
    auth = DevicePairingAuthority(resolve_addresses=resolve_addresses or BoundedPublicResolver())
    issuer = ActionRoomTokenIssuer(enabled=True,signing_key=key,api_key=lk_key,
                                   api_secret=lk_secret,server_url=normalized_url,agent_name=agent_name)
    worker_dependency = make_device_worker_dependency(enabled=True,worker_token=worker,
                                    signing_key=key,forbidden_tokens=forbidden)
    router, transport, actions = build_voice_device_candidate(
        auth,explicit_owner,worker_dependency,key,enabled=True,rtc_token_issuer=issuer)
    app.include_router(router)
    app.state.friday_scoped_device_api_mounted = True
    return auth,transport,actions
