"""Review-only, default-off local root operator control for covered admission.

This is not a restart gate. Background lifecycle, event consumers, TLS/DNS,
watchdog and durable/remote work remain unverified even if covered work settles.
No HTTP endpoint, external identity, or service-key authorization is added.
"""
from __future__ import annotations

import asyncio
import json
import os
import socket
import struct
import uuid

from .maintenance_admission import MaintenanceAdmission


_UNTRACKED = (
    "durable_task_lifecycle_and_detached_jobs",
    "memora_advisory_consumer",
    "tls_dns_daemon",
    "deploy_watchdog",
    "other_processes_and_external_work",
)


class CoveredAdmissionControl:
    """Combined gate on the one app event loop; never attests full local drain."""

    def __init__(self, gate: MaintenanceAdmission, scheduler):
        self.gate = gate
        self.scheduler = scheduler
        self.instance = uuid.uuid4().hex
        self.generation = 0
        self.closed: tuple[int, int] | None = None

    def receipt(self):
        fg = self.gate.receipt()
        probe = self.scheduler.probe_admission_receipt()
        consistent = self.closed == (fg["generation"], probe["generation"]) and not fg["admission_open"] and not probe["admission_open"]
        return {
            "scope": "this_process_covered_foreground_and_assessment_probe_only",
            "pid": os.getpid(),
            "instance": self.instance,
            "generation": self.generation,
            "covered_admission_closed": consistent,
            "active_http": fg["active_http"],
            "active_websocket": fg["active_websocket"],
            "active_assessment_probes": probe["active_probes"],
            "covered_work_quiescent": bool(consistent and fg["local_foreground_quiescent"] and probe["local_probe_quiescent"]),
            "unverified_background": list(_UNTRACKED),
            "complete_process_quiescence_verified": False,
            "fleet_quiescent": False,
            "maintenance_authorized": False,
        }

    def command(self, request):
        if not isinstance(request, dict):
            return {"error": "invalid_request"}
        action = request.get("action")
        if action == "status" and set(request) == {"action"}:
            return self.receipt()
        if action not in ("close", "reopen") or set(request) != {"action", "instance", "generation"}:
            return {"error": "invalid_request"}
        generation = request.get("generation")
        if type(generation) is not int or generation != self.generation or request.get("instance") != self.instance:
            return {"error": "stale_instance_or_generation"}
        fg, probe = self.gate.receipt(), self.scheduler.probe_admission_receipt()
        if action == "close":
            if self.closed is None:
                if not fg["admission_open"] or not probe["admission_open"]:
                    return {"error": "inconsistent_covered_gate"}
                self.closed = (self.gate.close_admission(), self.scheduler.close_probe_admission())
                self.generation += 1
            elif not self.receipt()["covered_admission_closed"]:
                return {"error": "inconsistent_covered_gate"}
        else:
            if self.closed is None or not self.receipt()["covered_admission_closed"]:
                return {"error": "inconsistent_covered_gate"}
            # Both current generations were inspected synchronously above. No
            # event-loop yield allows another controller command to interleave.
            a, b = self.closed
            if not self.gate.reopen_admission(expected_generation=a):
                return {"error": "foreground_reopen_failed"}
            if not self.scheduler.reopen_probe_admission(expected_generation=b):
                # Keep admission closed rather than report partial rollback.
                self.gate.close_admission()
                return {"error": "probe_reopen_failed"}
            self.closed = None
            self.generation += 1
        return self.receipt()


def _peer_uid(writer):
    try:
        sock = writer.get_extra_info("socket")
        if sock is None or not hasattr(socket, "SO_PEERCRED"):
            return None
        _, uid, _ = struct.unpack("3i", sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")))
        return uid
    except (OSError, TypeError, ValueError, struct.error):
        return None


class LocalRootAdmissionSocket:
    """Linux kernel-authenticated root peer, one bounded line per connection."""

    def __init__(self, control):
        self.control = control
        self.address = chr(0) + "sentinel-maintenance-" + str(os.getpid())
        self.server = None
        self._clients: set[asyncio.Task] = set()
        self._closing = False

    async def start(self):
        if not hasattr(socket, "SO_PEERCRED"):
            raise RuntimeError("Linux peer credentials required for maintenance control")
        self.server = await asyncio.start_unix_server(self._handle, path=self.address, limit=1024, backlog=8)

    async def stop(self):
        self._closing = True
        if self.server is not None:
            self.server.close()
            await self.server.wait_closed()
        tasks = tuple(self._clients)
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _handle(self, reader, writer):
        task = asyncio.current_task()
        admitted = False
        try:
            # Reject before consuming bytes; no caller-controlled identity or
            # fallback based on remote address, key, or service header.
            if _peer_uid(writer) != 0:
                return
            if self._closing or len(self._clients) >= 8 or task is None:
                return
            self._clients.add(task)
            admitted = True
            try:
                line = await asyncio.wait_for(reader.readline(), timeout=.5)
                if not line.endswith(b"\n") or len(line) > 1024:
                    result = {"error": "invalid_request"}
                else:
                    result = self.control.command(json.loads(line))
            except (asyncio.TimeoutError, UnicodeError, ValueError, TypeError):
                result = {"error": "invalid_request"}
            writer.write(json.dumps(result, separators=(",",":")).encode() + b"\n")
            await asyncio.wait_for(writer.drain(), timeout=.5)
        except (OSError, asyncio.TimeoutError):
            pass
        finally:
            writer.close()
            if admitted:
                self._clients.discard(task)


def verified_local_root_command(*, expected_pid: int, expected_uid: int, request: dict) -> dict:
    """Operator-side helper. PID/uid must come from the verified service unit.

    Never discovers or trusts a server based solely on the abstract name.
    No service stop/restart or privilege escalation is performed.
    """
    if os.geteuid() != 0:
        raise PermissionError("Local operator root capability required")
    if type(expected_pid) is not int or expected_pid <= 0:
        raise ValueError("Expected service PID required")
    if type(expected_uid) is not int or expected_uid < 0:
        raise ValueError("Expected service uid required")
    payload = json.dumps(request, separators=(",", ":")).encode() + b"\n"
    if len(payload) > 1024:
        raise ValueError("Command too large")
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as peer:
        peer.settimeout(.75)
        peer.connect(chr(0) + "sentinel-maintenance-" + str(expected_pid))
        peer_pid, peer_uid, _ = struct.unpack("3i", peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")))
        if (peer_pid, peer_uid) != (expected_pid, expected_uid):
            raise PermissionError("Maintenance service kernel peer mismatch")
        peer.sendall(payload)
        with peer.makefile("rb") as response:
            line = response.readline(4097)
        if not line.endswith(b"\n") or len(line) > 4096:
            raise ValueError("Invalid maintenance response framing")
        result = json.loads(line)
        if not isinstance(result, dict):
            raise ValueError("Invalid maintenance response")
        if "error" not in result and result.get("pid") != expected_pid:
            raise PermissionError("Maintenance response process mismatch")
        return result
