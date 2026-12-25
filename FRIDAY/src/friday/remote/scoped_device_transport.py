"""Candidate-only scoped WebSocket transport; no automatic production mount."""
from __future__ import annotations

import asyncio
import json
import socket
import threading
import queue
from dataclasses import dataclass, field
from fastapi import WebSocket, WebSocketDisconnect
from .device_pairing import DeviceBinding, DevicePairingAuthority, DevicePairingDenied, build_device_pairing_router


class BoundedPublicResolver:
    """One outstanding DNS job, bounded wait; address validity checked by authority."""
    def __init__(self, timeout=2.0):
        self._lock = threading.Lock()
        self._timeout = timeout

    def __call__(self, host):
        if not self._lock.acquire(blocking=False):
            raise ValueError("DNS busy")
        result = queue.Queue(maxsize=1)
        def work():
            try:
                rows = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
                result.put_nowait(list({row[4][0] for row in rows
                                       if row[0] in (socket.AF_INET, socket.AF_INET6)}))
            except Exception:
                result.put_nowait(None)
            finally:
                self._lock.release()
        try:
            threading.Thread(target=work, daemon=True).start()
        except Exception:
            self._lock.release()
            raise
        try:
            addresses = result.get(timeout=self._timeout)
        except queue.Empty:
            raise ValueError("DNS timed out") from None
        if not addresses:
            raise ValueError("DNS failed")
        return addresses


@dataclass
class _Connection:
    binding: DeviceBinding
    socket: WebSocket
    send_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    inflight: dict = field(default_factory=dict)


class ScopedDeviceTransport:
    """One process/async loop. Dispatch needs trusted operation service, not model boolean."""
    def __init__(self, authority, authorize_owner_operation, recheck_owner_operation=None):
        if not callable(authorize_owner_operation):
            raise ValueError("trusted authorizer required")
        self.authority = authority
        self.authorize_owner_operation = authorize_owner_operation
        self.recheck_owner_operation = recheck_owner_operation
        self._connections = {}

    async def dispatch(self, authorization, device_id, command, args):
        # This is in-process only, deliberately not an HTTP or model tool route.
        c = self._connections.get(device_id)
        if c is None:
            raise DevicePairingDenied("no scoped connection")
        # Fix the exact argument bytes before awaiting owner authorization.
        # Never dispatch a caller-mutated argument after owner approval.
        try:
            serialized = json.dumps(args, sort_keys=True, separators=(",", ":"), allow_nan=False)
            if len(serialized.encode()) > 4096:
                raise ValueError("arguments too large")
            authorized_args = json.loads(serialized)
        except (ValueError, TypeError, UnicodeError):
            raise DevicePairingDenied("invalid operation arguments") from None
        if await self.authorize_owner_operation(authorization, device_id, command, authorized_args) is not True:
            raise DevicePairingDenied("owner operation denied")
        if json.dumps(authorized_args, sort_keys=True, separators=(",", ":"), allow_nan=False) != serialized:
            raise DevicePairingDenied("owner operation arguments changed")
        args = json.loads(serialized)
        grant = await asyncio.to_thread(self.authority.issue_operation_grant, c.binding, command, args,
                                        owner_operation_authorized=True)
        frame = await asyncio.to_thread(self.authority.consume_operation_grant, c.binding, grant, command, args)
        async with c.send_lock:
            self.authority.welcome(c.binding)  # state check after both DNS waits
            if self._connections.get(device_id) is not c:
                raise DevicePairingDenied("connection replaced")
            if self.recheck_owner_operation is not None and await self.recheck_owner_operation(authorization,device_id,command,args) is not True:
                raise DevicePairingDenied("owner operation revoked before send")
            future = asyncio.get_running_loop().create_future()
            c.inflight[frame.request_id] = future
            try:
                await c.socket.send_json(frame.frame())
            except BaseException:
                c.inflight.pop(frame.request_id, None)
                raise
        try:
            return await asyncio.wait_for(future, timeout=25)
        finally:
            c.inflight.pop(frame.request_id, None)

    async def handle(self, ws, device_id):
        binding = None
        c = None
        token_headers = ws.headers.getlist("x-friday-device-token")
        # No query, broad credentials, or alternative fallback for this route.
        if (len(token_headers) != 1 or ws.url.query or ws.headers.get("authorization")
                or ws.headers.get("x-friday-api-key") or ws.headers.get("x-friday-control-token")):
            await ws.close(code=1008)
            return
        try:
            await ws.accept()
            hello = await asyncio.wait_for(ws.receive_text(), 5)
            if len(hello.encode()) > 4096:
                raise DevicePairingDenied("hello too large")
            binding = self.authority.connect(device_id, token_headers[0], json.loads(hello))
            c = _Connection(binding, ws)
            self._connections[device_id] = c
            await ws.send_json(self.authority.welcome(binding))
            while True:
                self.authority.welcome(binding)
                try:
                    raw = await asyncio.wait_for(ws.receive_text(), 2)
                except asyncio.TimeoutError:
                    continue
                if len(raw.encode()) > 40000:
                    raise DevicePairingDenied("frame too large")
                frame = json.loads(raw)
                if not isinstance(frame, dict):
                    raise DevicePairingDenied("invalid frame")
                if (frame.get("type") == "ping" and set(frame) == {"type", "timestamp"}
                        and isinstance(frame["timestamp"], str) and len(frame["timestamp"]) <= 64):
                    async with c.send_lock:
                        self.authority.welcome(binding)
                        await ws.send_json({"type":"pong", "timestamp": frame["timestamp"]})
                    continue
                req = frame.get("request_id")
                if not isinstance(req, str) or req not in c.inflight:
                    raise DevicePairingDenied("unexpected acknowledgement")
                evidence = self.authority.accept_result(binding, frame)
                future = c.inflight.get(req)
                if future and not future.done():
                    future.set_result(evidence)
        except (DevicePairingDenied, ValueError, UnicodeError, asyncio.TimeoutError, WebSocketDisconnect):
            try:
                await ws.close(code=1008)
            except RuntimeError:
                pass
        finally:
            if binding is not None:
                self.authority.disconnect(binding)
            if c is not None:
                if self._connections.get(device_id) is c:
                    self._connections.pop(device_id, None)
                for future in c.inflight.values():
                    if not future.done():
                        future.set_exception(DevicePairingDenied("device disconnected"))


def build_scoped_router(authority, owner_dependency, authorize_owner_operation, recheck_owner_operation=None):
    router = build_device_pairing_router(authority, owner_dependency)
    transport = ScopedDeviceTransport(authority, authorize_owner_operation, recheck_owner_operation)
    @router.websocket("/connect/{device_id}")
    async def scoped_socket(ws: WebSocket, device_id: str):
        await transport.handle(ws, device_id)
    return router, transport
