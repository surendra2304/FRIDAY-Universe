"""Synthetic local admission/drain fixtures; no RTC, provider, or room data."""
import asyncio
import inspect
import json
import os
import time
from types import SimpleNamespace

import pytest

from friday.voice.local_drain import LocalVoiceDrain, verified_drain_receipt


class FakeRequest:
    def __init__(self, fixture_id, accept_error=False):
        self.id = fixture_id
        self.accepted = self.rejected = False
        self.accept_error = accept_error

    async def accept(self):
        self.accepted = True
        if self.accept_error:
            raise RuntimeError("fixture assignment uncertain")

    async def reject(self):
        self.rejected = True


class FakeContext:
    def __init__(self, fixture_id, registration_error=False):
        self.job = SimpleNamespace(id=fixture_id)
        self.callbacks = []
        self.registration_error = registration_error

    def add_shutdown_callback(self, callback):
        if self.registration_error:
            raise RuntimeError("fixture callback unavailable")
        self.callbacks.append(callback)

    async def finish(self):
        for callback in self.callbacks:
            await callback()


class SDKFixture:
    def __init__(self):
        self.active_jobs = []
        self.draining = False
        self.drain_calls = []
        self.release = asyncio.Event()
        self.fail = False

    async def drain(self, timeout):
        self.drain_calls.append(timeout)
        self.draining = True
        await self.release.wait()
        if self.fail:
            raise RuntimeError("fixture SDK drain failure")


def _read(gate):
    return json.loads(gate.status_path.read_text())


def _marker(gate, token="b" * 32, mode=0o600):
    gate.request_path.write_text(json.dumps({"instance": gate.instance, "request": token}))
    os.chmod(gate.request_path, mode)
    return token


def _verified(gate, token):
    return verified_drain_receipt(gate.status_path, gate.request_path,
                                  pid=gate.pid, instance=gate.instance, request=token)


@pytest.mark.asyncio
async def test_pending_admission_and_active_thread_job_block_restart_until_sdk_drained(tmp_path):
    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    server = SDKFixture()
    gate.observe(server)
    assert _read(gate)["admission"] == "open"
    first = FakeRequest("synthetic-id-not-to-be-written")
    await gate.request(first)
    assert first.accepted and not first.rejected
    token = _marker(gate)
    gate.observe(server)
    await asyncio.sleep(0)
    assert server.drain_calls == [None]
    assert _read(gate)["pending_jobs"] == 1 and not _verified(gate, token)
    second = FakeRequest("synthetic-new")
    await gate.request(second)
    assert second.rejected and not second.accepted

    # The SDK might return before an accepted request enters; the local
    # pre-assignment reservation must still prohibit restart.
    server.release.set()
    await asyncio.sleep(0)
    assert _read(gate)["sdk_drain_complete"] is True
    assert not _verified(gate, token)
    ctx = FakeContext(first.id)
    gate.entered(ctx)
    server.active_jobs = [object()]
    gate.observe(server)
    assert _read(gate)["active_jobs"] == 1 and not _verified(gate, token)
    await ctx.finish()
    gate.observe(server)
    assert not _verified(gate, token)  # SDK still has a runner
    server.active_jobs = []
    gate.observe(server)
    assert _verified(gate, token)
    assert "synthetic" not in gate.status_path.read_text()
    assert (gate.status_path.stat().st_mode & 0o777) == 0o600

    # A stale, wrong-PID, wrong-nonce or deleted marker cannot be reused.
    assert not verified_drain_receipt(gate.status_path, gate.request_path,
        pid=gate.pid + 1, instance=gate.instance, request=token)
    stale = _read(gate)
    stale["observed_monotonic"] = time.monotonic() - 100
    gate.status_path.write_text(json.dumps(stale))
    assert not _verified(gate, token)
    gate.observe(server)
    gate.request_path.unlink()
    assert not _verified(gate, token)
    third = FakeRequest("synthetic-after-marker-removal")
    await gate.request(third)
    assert third.rejected  # drain is latched until process replacement


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", ["sdk", "untracked", "callback", "accept", "unknown_sdk"])
async def test_uncertain_lifecycle_never_certifies_drain(tmp_path, failure):
    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    server = SDKFixture()
    if failure == "untracked":
        ctx = FakeContext("untracked")
        gate.entered(ctx)
        await ctx.finish()
    if failure in {"callback", "accept"}:
        req = FakeRequest("fixture", accept_error=failure == "accept")
        if failure == "accept":
            with pytest.raises(RuntimeError):
                await gate.request(req)
        else:
            await gate.request(req)
            gate.entered(FakeContext(req.id, registration_error=True))
    if failure == "sdk":
        server.fail = True
    if failure == "unknown_sdk":
        del server.active_jobs
    token = _marker(gate)
    gate.observe(server)
    await asyncio.sleep(0)
    server.release.set()
    await asyncio.sleep(0)
    gate.observe(server)
    assert _read(gate)["uncertain"] is True
    assert not _verified(gate, token)


@pytest.mark.asyncio
async def test_invalid_or_insecure_marker_blocks_new_admission_without_drain_receipt(tmp_path):
    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    server = SDKFixture()
    token = _marker(gate, mode=0o644)
    req = FakeRequest("fixture")
    await gate.request(req)
    assert req.rejected
    gate.observe(server)
    assert _read(gate)["marker"] == "invalid" and not _verified(gate, token)
    assert server.drain_calls == []
    gate.request_path.unlink()
    gate.request_path.symlink_to(gate.status_path)
    req2 = FakeRequest("fixture2")
    await gate.request(req2)
    assert req2.rejected
    gate.observe(server)
    assert not _verified(gate, token)


def test_exact_sdk_worker_options_preserve_thread_and_supported_hooks():
    from livekit.agents import AgentServer, JobExecutorType, WorkerOptions
    from friday.voice import livekit_worker as worker

    opts = worker._worker_options()
    assert opts.job_executor_type == JobExecutorType.THREAD
    assert opts.num_idle_processes == 1
    assert opts.prewarm_fnc is worker._prewarm_job_executor
    assert opts.request_fnc == worker._VOICE_DRAIN.request
    assert inspect.signature(opts.load_fnc).bind(object())
    assert isinstance(AgentServer.active_jobs, property)
    assert isinstance(AgentServer.draining, property)
    assert inspect.iscoroutinefunction(AgentServer.drain)
    assert inspect.signature(AgentServer.drain).bind(object(), timeout=None)


def test_load_wrapper_keeps_existing_default_result(tmp_path):
    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    server = SimpleNamespace(active_jobs=[], draining=False)
    assert gate.wrap_default_load(lambda: .42)(server) == .42
    assert gate.wrap_default_load(lambda actual: .63 if actual is server else 1)(server) == .63
