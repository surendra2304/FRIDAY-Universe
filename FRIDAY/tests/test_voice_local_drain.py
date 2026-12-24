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

    # A real accepted request enters while the SDK is still draining.
    ctx = FakeContext(first.id)
    gate.entered(ctx)
    server.active_jobs = [object()]
    gate.observe(server)
    assert _read(gate)["active_jobs"] == 1 and not _verified(gate, token)
    await ctx.finish()
    gate.observe(server)
    assert not _verified(gate, token)  # SDK still has a runner
    server.active_jobs = []
    server.release.set()
    await asyncio.sleep(0)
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
@pytest.mark.parametrize("failure", ["sdk", "untracked", "callback", "accept", "unknown_sdk", "already_draining"])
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
    if failure == "already_draining":
        server.draining = True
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


@pytest.mark.asyncio
async def test_load_wrapper_keeps_existing_default_result(tmp_path):
    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    server = SimpleNamespace(active_jobs=[], draining=False, _loop=asyncio.get_running_loop())
    assert await asyncio.to_thread(gate.wrap_default_load(lambda: .42), server) == .42
    assert await asyncio.to_thread(gate.wrap_default_load(lambda actual: .63 if actual is server else 1), server) == .63
    await asyncio.sleep(0)
    assert _read(gate)["sdk_active_jobs"] == 0


@pytest.mark.asyncio
async def test_real_sdk_drain_waits_for_assignment_and_runner_without_timeout(tmp_path):
    """Execute the installed 1.8.11 AgentServer.drain with synthetic runners.

    The real SDK method waits its availability tasks before joining runners.
    Only its external status transport and process pool are fixtures. No RTC,
    process launch, network connection, or provider request is performed.
    """
    from livekit.agents import AgentServer, JobExecutorType, WorkerOptions, JobRequest
    from livekit.protocol import agent

    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    async def entry(_ctx):
        raise AssertionError("fixture never starts a real job")
    opts = WorkerOptions(entrypoint_fnc=entry, job_executor_type=JobExecutorType.THREAD,
                         request_fnc=gate.request)
    opts.load_fnc = gate.wrap_default_load(lambda: .42)
    server = AgentServer.from_server_options(opts)
    server._loop = asyncio.get_running_loop()
    server._proc_pool = SimpleNamespace(processes=[])
    status_updates = []
    async def update():
        status_updates.append(server.draining)
    server._update_worker_status = update

    launch = asyncio.Event()
    finish = asyncio.Event()
    joined = asyncio.Event()
    class Runner:
        running_job = object()
        async def join(self):
            joined.set()
            await finish.wait()
            self.running_job = None
    runner = Runner()
    calls = []
    async def accept(*_args, **_kwargs):
        calls.append("accepted")
    async def reject(*_args, **_kwargs):
        calls.append("rejected")
    req = JobRequest(job=agent.Job(id="fixture-sdk-job"), on_accept=accept, on_reject=reject)
    await opts.request_fnc(req)
    assert calls == ["accepted"]
    ctx = FakeContext(req.id)
    async def lifecycle():
        await launch.wait()
        gate.entered(ctx)
        server._proc_pool.processes.append(runner)
    assignment = asyncio.create_task(lifecycle())
    server._job_lifecycle_tasks = {assignment}
    token = _marker(gate)
    # Invoke actual SDK load adapter, not direct observer; this also checks
    # that the hook has a usable SDK event loop and retains default policy.
    assert await server._invoke_load_fnc() == .42
    for _ in range(30):
        await asyncio.sleep(.01)
        if server.draining and status_updates:
            break
    assert server.draining and status_updates == [True]
    assert not _verified(gate, token)
    late = JobRequest(job=agent.Job(id="fixture-sdk-late"), on_accept=accept, on_reject=reject)
    await opts.request_fnc(late)
    assert calls == ["accepted", "rejected"]
    launch.set()
    await asyncio.wait_for(joined.wait(), 1)
    assert len(server.active_jobs) == 1
    assert await server._invoke_load_fnc() == .42
    assert not _verified(gate, token)
    await ctx.finish()
    finish.set()
    for _ in range(30):
        await asyncio.sleep(.01)
        if _verified(gate, token):
            break
    assert assignment.done() and _verified(gate, token)
    assert "fixture-sdk" not in gate.status_path.read_text()


@pytest.mark.asyncio
async def test_late_entry_after_drain_invalidates_previous_receipt(tmp_path):
    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    server = SDKFixture()
    token = _marker(gate)
    gate.observe(server)
    await asyncio.sleep(0)
    server.release.set()
    await asyncio.sleep(0)
    assert _verified(gate, token)
    gate.entered(FakeContext("untracked-late"))
    assert not _verified(gate, token)


@pytest.mark.asyncio
async def test_sdk_return_cannot_erase_pending_preassignment_reservation(tmp_path):
    gate = LocalVoiceDrain(tmp_path / "request", tmp_path / "status")
    server = SDKFixture()
    await gate.request(FakeRequest("pending"))
    token = _marker(gate)
    gate.observe(server)
    await asyncio.sleep(0)
    server.release.set()
    await asyncio.sleep(0)
    assert _read(gate)["sdk_drain_complete"] is True
    assert _read(gate)["pending_jobs"] == 1
    assert not _verified(gate, token)
