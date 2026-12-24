"""Owner-paired device authority for a narrow, user-started laptop session.

This is not a generic remote shell or a permission grant from a model. A
trusted owner surface issues a challenge for an exact device and explicit
capabilities. The resulting device token authenticates one connection only;
each subsequent operation still requires a separate exact, short-lived owner
authorization. No device is online merely because it is paired.

Process-local records intentionally fail closed on restart/non-affine routing.
No device token, code, or operation grant is persisted or logged in this phase.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import hmac
import ipaddress
import json
import re
import secrets
import threading
import time
from typing import Any
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict

_PAIR_TTL = 300
_SESSION_TTL = 1800
_OPERATION_TTL = 30
_MAX_DEVICES = 64
_MAX_GRANTS = 256
_MAX_PENDING = 128
_COMMAND_TTL = 30
_DEVICE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}$")
_APP = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")
_SCOPE = frozenset({"freefall_status", "open_url", "open_app"})


class DevicePairingDenied(ValueError):
    pass


def _now(now):
    return int(time.time()) if now is None else now


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _opaque(prefix: str) -> str:
    return prefix + secrets.token_urlsafe(32)


def _valid_opaque(value, prefix):
    return isinstance(value, str) and bool(re.fullmatch(re.escape(prefix) + r"[A-Za-z0-9_-]{43}", value))


def _device(value):
    if not isinstance(value, str) or not _DEVICE.fullmatch(value):
        raise DevicePairingDenied("invalid device identity")
    return value


def _strings(values, *, allowed=None, app=False):
    if not isinstance(values, list) or len(values) > 32:
        raise DevicePairingDenied("invalid capability list")
    if any(not isinstance(v, str) or (app and not _APP.fullmatch(v)) or
           (allowed is not None and v not in allowed) for v in values):
        raise DevicePairingDenied("unsupported capability or app")
    if len(set(values)) != len(values):
        raise DevicePairingDenied("duplicate capability or app")
    return frozenset(values)


def _public_browser_url(value):
    # This is a syntactic public-destination gate, not a DNS/rebinding guarantee.
    # The client independently validates and navigates only an approved URL.
    if not isinstance(value, str) or not 1 <= len(value) <= 2048 or any(ord(c) < 33 or ord(c) == 127 for c in value):
        raise DevicePairingDenied("invalid browser destination")
    if "\\" in value:
        raise DevicePairingDenied("invalid browser destination")
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        if parsed.scheme not in ("http", "https") or not host or parsed.username is not None or parsed.password is not None:
            raise DevicePairingDenied("only public HTTP(S) destinations are accepted")
        if parsed.port not in (None, 80, 443):
            raise DevicePairingDenied("unsupported destination port")
        try:
            ip = ipaddress.ip_address(host)
        except ValueError:
            name = host.rstrip(".").lower()
            # Deny alternative numeric IPv4 forms used by browsers (e.g.
            # 127.1, hexadecimal component forms) instead of treating as DNS.
            labels = name.split(".")
            if (len(labels) < 2 or any(not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", x) for x in labels)
                    or labels[-1].isdigit() or name.endswith((".localhost", ".local", ".internal", ".lan", ".home", ".test", ".invalid"))
                    or name == "localhost"):
                raise DevicePairingDenied("non-public browser destination")
        else:
            if not ip.is_global or ip.is_multicast or ip.is_unspecified:
                raise DevicePairingDenied("non-public browser destination")
    except (ValueError, UnicodeError):
        raise DevicePairingDenied("invalid or non-public browser destination") from None
    return value


@dataclass(frozen=True)
class DeviceBinding:
    device_id: str
    generation: str
    connection_id: str
    capabilities: frozenset[str]
    app_ids: frozenset[str]
    expires_at: int


@dataclass(frozen=True)
class AuthorizedDeviceCommand:
    device_id: str
    connection_id: str
    request_id: str
    command: str
    args_json: str

    def frame(self) -> dict[str, Any]:
        """Fresh typed frame; validated immutable argument value is not writable."""
        return {"type": "command", "protocol": "friday-device-v1", "request_id": self.request_id,
                "device_id": self.device_id, "command": self.command,
                "args": json.loads(self.args_json)}


@dataclass
class _Challenge:
    code_hash: str
    capabilities: frozenset[str]
    app_ids: frozenset[str]
    expires_at: int


@dataclass
class _Session:
    token_hash: str
    generation: str
    capabilities: frozenset[str]
    app_ids: frozenset[str]
    expires_at: int
    binding: DeviceBinding | None = None


@dataclass
class _Grant:
    binding: DeviceBinding
    command: str
    arg_hash: str
    expires_at: int


@dataclass
class _Pending:
    binding: DeviceBinding
    command: str
    expires_at: int


class DevicePairingAuthority:
    """Atomic in-process issuer, one-connection device sessions, scoped grants."""

    def __init__(self, *, resolve_addresses=None):
        # A trusted bounded resolver must be explicitly supplied before public
        # browser action scope can be issued. The local client must repeat
        # destination validation; DNS/redirect changes are not proven safe.
        self._resolve_addresses = resolve_addresses
        self._lock = threading.Lock()
        self._challenges: dict[str, _Challenge] = {}
        self._sessions: dict[str, _Session] = {}
        self._grants: dict[str, _Grant] = {}
        self._pending: dict[str, _Pending] = {}

    def _prune(self, now):
        for table in (self._challenges, self._sessions, self._grants, self._pending):
            for ident, row in list(table.items()):
                if row.expires_at <= now:
                    del table[ident]

    def issue(self, device_id, capabilities, app_ids, *, owner_authenticated: bool, now=None):
        if owner_authenticated is not True:
            raise DevicePairingDenied("explicit owner authentication required")
        ident = _device(device_id)
        caps, apps = _strings(capabilities, allowed=_SCOPE), _strings(app_ids, app=True)
        if not caps or ("open_app" in caps) != bool(apps):
            raise DevicePairingDenied("explicit app allowlist required only for app capability")
        if "open_url" in caps and not callable(self._resolve_addresses):
            raise DevicePairingDenied("browser destination resolver unavailable")
        current = _now(now)
        with self._lock:
            self._prune(current)
            if ident in self._sessions:
                raise DevicePairingDenied("revoke the existing device session before pairing again")
            if len(self._challenges) + len(self._sessions) >= _MAX_DEVICES and ident not in self._challenges:
                raise DevicePairingDenied("pairing capacity reached")
            code = _opaque("fdp1.")
            self._challenges[ident] = _Challenge(_digest(code), caps, apps, current + _PAIR_TTL)
        return {"device_id": ident, "pairing_code": code, "expires_at": current + _PAIR_TTL,
                "capabilities": sorted(caps), "app_ids": sorted(apps)}

    def redeem(self, device_id, pairing_code, *, now=None):
        ident, current = _device(device_id), _now(now)
        if not _valid_opaque(pairing_code, "fdp1."):
            raise DevicePairingDenied("invalid or expired pairing code")
        with self._lock:
            self._prune(current)
            challenge = self._challenges.get(ident)
            if challenge is None or not hmac.compare_digest(challenge.code_hash, _digest(pairing_code)):
                raise DevicePairingDenied("invalid or expired pairing code")
            if ident in self._sessions:
                raise DevicePairingDenied("device session already exists")
            del self._challenges[ident]
            token = _opaque("fdt1.")
            session = _Session(_digest(token), secrets.token_hex(16), challenge.capabilities,
                               challenge.app_ids, current + _SESSION_TTL)
            self._sessions[ident] = session
        return {"device_id": ident, "device_token": token, "expires_at": session.expires_at,
                "capabilities": sorted(session.capabilities), "app_ids": sorted(session.app_ids)}

    def connect(self, device_id, device_token, hello, *, now=None) -> DeviceBinding:
        ident, current = _device(device_id), _now(now)
        if not _valid_opaque(device_token, "fdt1."):
            raise DevicePairingDenied("device token required")
        if not isinstance(hello, dict) or set(hello) != {"type", "protocol", "device_id", "capabilities", "app_ids"}:
            raise DevicePairingDenied("explicit scoped hello required")
        if hello["type"] != "hello" or hello["protocol"] != "friday-device-v1" or hello["device_id"] != ident:
            raise DevicePairingDenied("invalid scoped hello")
        caps = _strings(hello["capabilities"], allowed=_SCOPE)
        apps = _strings(hello["app_ids"], app=True)
        with self._lock:
            self._prune(current)
            sess = self._sessions.get(ident)
            if sess is None or sess.binding is not None or not hmac.compare_digest(sess.token_hash, _digest(device_token)):
                raise DevicePairingDenied("device token invalid, expired or already connected")
            granted, granted_apps = caps & sess.capabilities, apps & sess.app_ids
            if "open_app" in granted and not granted_apps:
                granted = granted - {"open_app"}
            if not granted:
                raise DevicePairingDenied("no mutually approved capabilities")
            binding = DeviceBinding(ident, sess.generation, secrets.token_hex(16), granted,
                                    granted_apps if "open_app" in granted else frozenset(), sess.expires_at)
            sess.binding = binding
            # Token is spent and cannot connect again, even if the first socket drops.
            sess.token_hash = ""
        return binding

    def active_binding(self, device_id, *, now=None):
        """Internal authority observation, not proof of current device effects."""
        with self._lock:
            self._prune(_now(now))
            session = self._sessions.get(_device(device_id))
            if session is None or session.binding is None:
                raise DevicePairingDenied("no paired active device session")
            return session.binding

    def welcome(self, binding: DeviceBinding, *, now=None) -> dict:
        with self._lock:
            self._prune(_now(now))
            self._active(binding)
        return {"type": "welcome", "protocol": "friday-device-v1", "device_id": binding.device_id,
                "capabilities": sorted(binding.capabilities), "app_ids": sorted(binding.app_ids),
                "session_expires_at": binding.expires_at}

    def _active(self, binding):
        sess = self._sessions.get(binding.device_id) if isinstance(binding, DeviceBinding) else None
        if sess is None or sess.binding is not binding:
            raise DevicePairingDenied("device binding not active")
        return sess

    def _command(self, binding, command, args):
        if not isinstance(command, str) or command not in binding.capabilities or not isinstance(args, dict):
            raise DevicePairingDenied("command not permitted")
        if command == "freefall_status" and not args:
            return {}
        if command == "open_url" and set(args) == {"url"}:
            return {"url": _public_browser_url(args["url"])}
        if command == "open_app" and set(args) == {"app_id"} and isinstance(args["app_id"], str) and args["app_id"] in binding.app_ids:
            return {"app_id": args["app_id"]}
        raise DevicePairingDenied("invalid scoped command arguments")

    def _verify_resolution(self, clean):
        if "url" not in clean:
            return
        host = urlsplit(clean["url"]).hostname
        try:
            literal = ipaddress.ip_address(host)
        except ValueError:
            if not callable(self._resolve_addresses):
                raise DevicePairingDenied("browser destination resolver unavailable")
            try:
                resolved = self._resolve_addresses(host)
                if not isinstance(resolved, (list, tuple)) or not 1 <= len(resolved) <= 32:
                    raise ValueError("missing DNS answers")
                addresses = [ipaddress.ip_address(x) for x in resolved]
            except Exception:
                raise DevicePairingDenied("browser destination resolution unavailable") from None
        else:
            addresses = [literal]
        if any(not ip.is_global or ip.is_multicast or ip.is_unspecified for ip in addresses):
            raise DevicePairingDenied("browser destination resolves to non-public address")

    @staticmethod
    def _arg_hash(args):
        return _digest(json.dumps(args, sort_keys=True, separators=(",", ":"), ensure_ascii=False))

    def issue_operation_grant(self, binding, command, args, *, owner_operation_authorized: bool, now=None):
        """Only a trusted owner authorization service may call this.

        The flag must never be accepted from a model, device message or HTTP
        request body. Session identity alone is not operation authorization.
        """
        if owner_operation_authorized is not True:
            raise DevicePairingDenied("separate operation authorization required")
        current = _now(now)
        with self._lock:
            self._prune(current)
            self._active(binding)
            clean = self._command(binding, command, args)
        self._verify_resolution(clean)
        with self._lock:
            self._prune(_now(now))
            self._active(binding)
            if len(self._grants) >= _MAX_GRANTS:
                raise DevicePairingDenied("operation capacity reached")
            token = _opaque("fdg1.")
            self._grants[_digest(token)] = _Grant(binding, command, self._arg_hash(clean),
                                                  min(current + _OPERATION_TTL, binding.expires_at))
        return token

    def consume_operation_grant(self, binding, grant, command, args, *, now=None) -> AuthorizedDeviceCommand:
        current = _now(now)
        if not _valid_opaque(grant, "fdg1."):
            raise DevicePairingDenied("operation grant required")
        with self._lock:
            self._prune(current)
            self._active(binding)
            clean = self._command(binding, command, args)
            key = _digest(grant)
            saved = self._grants.get(key)
            if saved is None or saved.binding is not binding or saved.command != command or not hmac.compare_digest(saved.arg_hash, self._arg_hash(clean)):
                raise DevicePairingDenied("operation grant invalid, expired or mismatched")
        self._verify_resolution(clean)
        with self._lock:
            self._prune(_now(now))
            self._active(binding)
            if self._grants.get(key) is not saved:
                raise DevicePairingDenied("operation grant no longer active")
            if len(self._pending) >= _MAX_PENDING:
                raise DevicePairingDenied("pending operation capacity reached")
            del self._grants[key]
            request_id = secrets.token_hex(16)
            self._pending[request_id] = _Pending(binding, command, min(_now(now) + _COMMAND_TTL, binding.expires_at))
            return AuthorizedDeviceCommand(binding.device_id, binding.connection_id,
                                           request_id, command,
                                           json.dumps(clean, sort_keys=True, separators=(",", ":"), ensure_ascii=False))

    def accept_result(self, binding, frame, *, now=None) -> dict:
        """Correlate one bounded device acknowledgement, never proof of effect.

        A stale/replaced socket, duplicate receipt, unknown command or file/
        image attachment cannot settle a pending operation.
        """
        current = _now(now)
        fields = {"type", "protocol", "device_id", "laptop_id", "request_id", "command",
                  "started_at", "finished_at", "ok", "output", "error"}
        if not isinstance(frame, dict) or set(frame) != fields:
            raise DevicePairingDenied("invalid scoped result frame")
        try:
            output_bytes = frame["output"].encode("utf-8") if isinstance(frame["output"], str) else b""
        except UnicodeError:
            raise DevicePairingDenied("invalid scoped result encoding") from None
        if (frame["type"] != "result" or frame["protocol"] != "friday-device-v1"
                or not isinstance(frame["request_id"], str) or not re.fullmatch(r"[0-9a-f]{32}", frame["request_id"])
                or type(frame["ok"]) is not bool or (frame["ok"] is True and frame["error"] not in (None, ""))
                or not isinstance(frame["output"], str) or len(output_bytes) > 16384
                or (frame["error"] is not None and (not isinstance(frame["error"], str) or len(frame["error"]) > 2048))):
            raise DevicePairingDenied("invalid scoped result evidence")
        try:
            start, finish = [datetime.fromisoformat(frame[x].replace("Z", "+00:00")) for x in ("started_at", "finished_at")]
            if start.utcoffset() is None or finish.utcoffset() is None or finish < start:
                raise ValueError("invalid client time")
        except (ValueError, TypeError, AttributeError):
            raise DevicePairingDenied("invalid scoped result timestamp") from None
        with self._lock:
            self._prune(current)
            self._active(binding)
            pending = self._pending.get(frame["request_id"])
            if (pending is None or pending.binding is not binding or frame["command"] != pending.command
                    or frame["device_id"] != binding.device_id or frame["laptop_id"] != binding.device_id):
                raise DevicePairingDenied("result not correlated to active operation")
            del self._pending[frame["request_id"]]
        return {"device_id": binding.device_id, "request_id": frame["request_id"], "command": pending.command,
                "evidence_class": "laptop_client_ack", "acknowledged": True,
                "client_reported_ok": frame["ok"], "effect_verified": False,
                "received_at": datetime.fromtimestamp(current, timezone.utc).isoformat(),
                "client_started_at": start.isoformat(), "client_finished_at": finish.isoformat(),
                "untrusted_client_output": frame["output"], "untrusted_client_error": frame["error"]}

    def disconnect(self, binding):
        with self._lock:
            try:
                self._active(binding)
            except DevicePairingDenied:
                return False
            self._revoke(binding.device_id)
            return True

    def _revoke(self, ident):
        session = self._sessions.pop(ident, None)
        challenge = self._challenges.pop(ident, None)
        for table in (self._grants, self._pending):
            for key, item in list(table.items()):
                if item.binding.device_id == ident:
                    del table[key]
        return session is not None or challenge is not None

    def revoke(self, device_id, *, owner_authenticated: bool):
        if owner_authenticated is not True:
            raise DevicePairingDenied("explicit owner authentication required")
        ident = _device(device_id)
        with self._lock:
            return self._revoke(ident)

    def status(self, *, owner_authenticated: bool, now=None):
        if owner_authenticated is not True:
            raise DevicePairingDenied("explicit owner authentication required")
        current = _now(now)
        with self._lock:
            self._prune(current)
            return [{"device_id": ident, "paired": True,
                     "session_bound": s.binding is not None, "expires_at": s.expires_at,
                     "capabilities": sorted(s.binding.capabilities if s.binding else s.capabilities),
                     # Pairing/connection authority is not independent live
                     # device health or completed operation evidence.
                     "online_verified": False, "effect_verified": False}
                    for ident, s in self._sessions.items()]


class PairingCodeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    device_id: str
    capabilities: list[str]
    app_ids: list[str]


class PairingRedeemRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    device_id: str
    pairing_code: str


def build_device_pairing_router(authority: DevicePairingAuthority, owner_dependency) -> APIRouter:
    """Mount only with the real explicit-owner-key dependency.

    This factory does not mount a generic WebSocket or command endpoint.
    A paired device alone cannot invoke any tool or action.
    """
    router = APIRouter(prefix="/api/laptop/scoped")
    headers = {"Cache-Control": "no-store", "Pragma": "no-cache"}

    @router.post("/pairing-code")
    async def issue_code(req: PairingCodeRequest, _: None = Depends(owner_dependency)):
        try:
            result = authority.issue(req.device_id, req.capabilities, req.app_ids, owner_authenticated=True)
        except DevicePairingDenied:
            raise HTTPException(400, "Invalid requested device pairing scope", headers=headers) from None
        return JSONResponse(content=result, headers=headers)

    @router.post("/pair")
    async def redeem_code(req: PairingRedeemRequest):
        try:
            result = authority.redeem(req.device_id, req.pairing_code)
        except DevicePairingDenied:
            raise HTTPException(401, "Pairing code invalid or expired", headers=headers) from None
        return JSONResponse(content=result, headers=headers)

    @router.delete("/devices/{device_id}")
    async def revoke_device(device_id: str, _: None = Depends(owner_dependency)):
        try:
            revoked = authority.revoke(device_id, owner_authenticated=True)
        except DevicePairingDenied:
            raise HTTPException(400, "Invalid device", headers=headers) from None
        return JSONResponse(content={"revoked": revoked}, headers=headers)

    @router.get("/devices")
    async def list_devices(_: None = Depends(owner_dependency)):
        return JSONResponse(content={"devices": authority.status(owner_authenticated=True)}, headers=headers)

    return router
