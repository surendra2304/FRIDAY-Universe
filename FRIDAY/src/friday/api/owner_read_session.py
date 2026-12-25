"""Short-lived browser evidence capability; not a general owner credential."""
from __future__ import annotations

import hashlib
import hmac
import re
import time
import uuid
from contextvars import ContextVar

OWNER_READ_HEADER = "x-friday-owner-read-token"
# Bound by chat ingress only after the explicit for1/control pair is verified.
# Not interchangeable with full owner keys or signed voice assertion context.
owner_text_read_authorized = ContextVar("owner_text_read_authorized", default=False)
OWNER_READ_TTL_SECONDS = 300
_TOKEN = re.compile(r"for1\.([0-9]{1,12})\.([0-9a-f]{32})\.([0-9a-f]{64})", re.ASCII)


def _mac(secret: str, control_token: str, expires: int, nonce: str) -> str:
    # Domain-separated signature, tied to the exact independent control token.
    # Not accepted by general control, private history, device or voice gates.
    payload = f"friday-owner-evidence-v1\n{control_token}\n{expires}\n{nonce}"
    return hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()


def mint_owner_read_token(secret: str, control_token: str, control_expires: int) -> tuple[str, int]:
    expires = min(control_expires, int(time.time()) + OWNER_READ_TTL_SECONDS)
    nonce = uuid.uuid4().hex
    return f"for1.{expires}.{nonce}.{_mac(secret, control_token, expires, nonce)}", expires


def owner_read_token_valid(token: str, secret: str, control_token: str) -> bool:
    # HTTP ingress separately verifies the current control token, explicit
    # owner mint, origin and usable key. This function cannot create authority.
    if not isinstance(token, str) or not isinstance(control_token, str) or not control_token:
        return False
    if len(token) > 128 or len(control_token) > 256:
        return False
    match = _TOKEN.fullmatch(token)
    if not match:
        return False
    expires, nonce, supplied = int(match[1]), match[2], match[3]
    now = int(time.time())
    if not now < expires <= now + OWNER_READ_TTL_SECONDS:
        return False
    return hmac.compare_digest(supplied, _mac(secret, control_token, expires, nonce))
