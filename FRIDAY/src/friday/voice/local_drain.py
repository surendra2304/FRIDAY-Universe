"""Local, content-free LiveKit worker admission and drain evidence.

A drain is one-way for a worker process. Operators create a private marker
with the process instance from its current status and a fresh request nonce,
wait for an exact fresh safe_to_restart receipt, then stop the drained worker.
Never use a stale receipt or remove the marker while relying on it.
"""
from __future__ import annotations

import asyncio
import inspect
import json
import os
import re
import stat
import tempfile
import threading
import time
import uuid
from pathlib import Path


_NONCE = re.compile(r"[0-9a-f]{32}")


def _private_json(path: Path, limit: int = 4096) -> tuple[str, dict]:
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return "absent", {}
    except OSError:
        return "invalid", {}
    try:
        info = os.fstat(fd)
        if (
            not stat.S_ISREG(info.st_mode)
            or (os.geteuid() != 0 and info.st_uid not in (0, os.geteuid()))
            or stat.S_IMODE(info.st_mode) & 0o077
            or info.st_size > limit
        ):
            return "invalid", {}
        raw = os.read(fd, limit + 1)
        if len(raw) > limit:
            return "invalid", {}
        data = json.loads(raw)
        return ("valid", data) if isinstance(data, dict) else ("invalid", {})
    except (OSError, ValueError, TypeError):
        return "invalid", {}
    finally:
        os.close(fd)


def verified_drain_receipt(
    status_path: Path, request_path: Path, *, pid: int, instance: str,
    request: str, max_age_seconds: float = 15.0,
) -> bool:
    """An operator must supply the current systemd PID and matching nonces."""
    if (type(pid) is not int or pid <= 0 or not isinstance(instance, str)
            or not _NONCE.fullmatch(instance) or not isinstance(request, str)
            or not _NONCE.fullmatch(request) or not 0 < max_age_seconds <= 15.0):
        return False
    marker_state, marker = _private_json(request_path, 512)
    status_state, status = _private_json(status_path)
    if (marker_state != "valid" or status_state != "valid"
            or marker != {"instance": instance, "request": request}):
        return False
    observed = status.get("observed_monotonic")
    if type(observed) not in (int, float) or not 0 <= time.monotonic() - observed <= max_age_seconds:
        return False
    return (
        status.get("version") == 1 and status.get("pid") == pid
        and status.get("instance") == instance and status.get("request") == request
        and status.get("marker") == "valid" and status.get("admission") == "closed"
        and status.get("sdk_draining") is True and status.get("sdk_drain_complete") is True
        and status.get("uncertain") is False and status.get("safe_to_restart") is True
        and all(type(status.get(key)) is int and status[key] == 0 for key in
                ("pending_jobs", "active_jobs", "sdk_active_jobs"))
    )


class LocalVoiceDrain:
    """Track admission before SDK assignment and use the SDK's own drain.

    The worker uses THREAD executors; job callbacks and admission share this
    process. Unknown or ambiguous lifecycle transitions never certify zero.
    """

    def __init__(self, request_path: Path, status_path: Path):
        self.request_path = request_path
        self.status_path = status_path
        self.pid = os.getpid()
        self.instance = uuid.uuid4().hex
        self._lock = threading.RLock()
        self._pending: set[str] = set()
        self._active: set[str] = set()
        self._uncertain = False
        self._request: str | None = None
        self._drain_started = False
        self._drain_complete = False
        self._drain_failed = False

    def _marker(self) -> tuple[str, str | None]:
        """Missing = open; malformed/unreadable = unknown, fail closed."""
        state, data = _private_json(self.request_path, 512)
        if state != "valid":
            return state, None
        if set(data) != {"instance", "request"}:
            return "invalid", None
        token = data["request"]
        if data["instance"] != self.instance or not isinstance(token, str) or not _NONCE.fullmatch(token):
            return "invalid", None
        return "valid", token

    def _sample_marker(self) -> tuple[str, str | None]:
        state, token = self._marker()
        if state == "valid":
            if self._request is None:
                self._request = token
            elif token != self._request:
                return "invalid", None
        return state, token

    async def request(self, req) -> None:
        """Reserve before await accept; never erase ambiguous assignment."""
        job_id = getattr(req, "id", None)
        with self._lock:
            state, _ = self._sample_marker()
            admitted = (
                state == "absent" and self._request is None
                and isinstance(job_id, str) and bool(job_id)
                and job_id not in self._pending and job_id not in self._active
            )
            if admitted:
                self._pending.add(job_id)
        if not admitted:
            await req.reject()
            return
        try:
            await req.accept()
        except BaseException:
            # The server may have accepted before this failed. There is no
            # trustworthy completion receipt; leave the reservation in place.
            with self._lock:
                self._uncertain = True
            raise

    def entered(self, ctx) -> None:
        """Record actual job entry even when SDK resumes an existing job."""
        job_id = getattr(getattr(ctx, "job", None), "id", None)
        if not isinstance(job_id, str) or not job_id:
            with self._lock:
                self._uncertain = True
            return
        with self._lock:
            if self._drain_complete:
                # Any unexpected late entry invalidates a previous receipt immediately.
                self._uncertain = True
                self._write({"version": 1, "pid": self.pid, "instance": self.instance,
                             "observed_monotonic": time.monotonic(), "safe_to_restart": False})
            if job_id not in self._pending:
                # A bypass/untracked job cannot certify admission completeness.
                self._uncertain = True
            self._pending.discard(job_id)
            self._active.add(job_id)

        async def finished() -> None:
            with self._lock:
                self._active.discard(job_id)

        try:
            ctx.add_shutdown_callback(finished)
        except Exception:
            with self._lock:
                self._uncertain = True

    async def _drain_sdk(self, server) -> None:
        try:
            # This SDK's drain returns immediately if already draining. That
            # is not our completion receipt; don't mistake another drain for ours.
            if server.draining is not False:
                raise RuntimeError("SDK drain already active or unknown")
            # No deadline here: never cut off an existing owner call.
            await server.drain(timeout=None)
        except BaseException:
            with self._lock:
                self._drain_failed = True
            raise
        else:
            with self._lock:
                self._drain_complete = True
        finally:
            self.observe(server)

    @staticmethod
    def _consume(task) -> None:
        if not task.cancelled():
            task.exception()

    def observe(self, server) -> None:
        """SDK loop callback: latch local marker, invoke actual SDK drain."""
        with self._lock:
            state, token = self._sample_marker()
            if self._request is not None and not self._drain_started:
                self._drain_started = True
                try:
                    task = asyncio.get_running_loop().create_task(self._drain_sdk(server))
                    task.add_done_callback(self._consume)
                except RuntimeError:
                    self._drain_failed = True
            try:
                sdk_jobs = len(server.active_jobs)
                sdk_draining = server.draining
                if type(sdk_draining) is not bool:
                    raise TypeError("unknown SDK drain state")
            except Exception:
                sdk_jobs = None
                sdk_draining = None
            safe = (
                state == "valid" and token == self._request and self._request is not None
                and self._drain_complete and not self._drain_failed and not self._uncertain
                and sdk_jobs == 0 and sdk_draining is True
                and not self._pending and not self._active
            )
            payload = {
                "version": 1,
                "pid": self.pid,
                "instance": self.instance,
                "observed_monotonic": time.monotonic(),
                "request": self._request,
                "marker": state,
                "admission": "closed" if state != "absent" or self._request is not None else "open",
                "pending_jobs": len(self._pending),
                "active_jobs": len(self._active),
                "sdk_active_jobs": sdk_jobs,
                "sdk_draining": sdk_draining,
                "sdk_drain_complete": self._drain_complete,
                "uncertain": self._uncertain or self._drain_failed or sdk_jobs is None,
                "safe_to_restart": bool(safe),
            }
            # All writes happen under the same lock, so an old snapshot can
            # never overwrite a newer one. A failed write leaves a stale receipt.
            self._write(payload)

    def _write(self, payload: dict) -> None:
        tmp = None
        try:
            self.status_path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.status_path.parent,
                prefix=".voice-drain-", delete=False,
            ) as stream:
                tmp = stream.name
                json.dump(payload, stream, separators=(",", ":"))
                stream.flush()
            os.replace(tmp, self.status_path)
            tmp = None
        except OSError:
            # Never substitute a zero or disrupt ordinary voice service.
            pass
        finally:
            if tmp is not None:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass

    def wrap_default_load(self, default_load):
        """Observe the SDK without replacing its ordinary CPU load policy."""
        signature = inspect.signature(default_load)
        try:
            signature.bind(object())
            accepts_server = True
        except TypeError:
            accepts_server = False

        def load(server):
            # LiveKit 1.8.11 invokes the synchronous load callback in a
            # thread executor. Its initialized server loop owns the SDK
            # process pool and drain coroutine. Marshal the observation
            # to that loop, never inspect or mutate the SDK from the worker
            # thread. Missing/closed loop yields no fresh safe receipt.
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = getattr(server, "_loop", None)
                try:
                    if loop is not None and loop.is_running():
                        loop.call_soon_threadsafe(self.observe, server)
                except (AttributeError, RuntimeError):
                    pass
            else:
                self.observe(server)
            return default_load(server) if accepts_server else default_load()

        return load
