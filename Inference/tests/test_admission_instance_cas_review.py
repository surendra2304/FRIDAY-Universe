"""Pure unmounted revision/instance CAS and partial detached coverage tests."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import threading

import pytest

from app.middleware import drain_admission as module
from app.utils.detached_work import DetachedWorkTracker, DetachedWorkKind


async def noop(scope, receive, send):
    pass


def change(gate, view, *, closed):
    return gate.compare_and_set_admission(expected_instance=view.process_instance,
        expected_generation=view.generation,closed=closed)


def test_stale_resume_from_old_drain_cannot_reopen_new_generation():
    gate=module.DrainAdmissionGate(noop)
    initial=gate.snapshot()
    first=change(gate,initial,closed=True)
    assert first.applied and first.snapshot.generation==1
    assert first.snapshot.admission_closed
    replay=change(gate,initial,closed=True)
    assert not replay.applied and replay.reason=="generation_mismatch"
    reopened=change(gate,first.snapshot,closed=False)
    assert reopened.applied and reopened.snapshot.generation==2
    second=change(gate,reopened.snapshot,closed=True)
    assert second.applied and second.snapshot.generation==3
    stale_rollback=change(gate,first.snapshot,closed=False)
    assert not stale_rollback.applied and stale_rollback.reason=="generation_mismatch"
    assert stale_rollback.snapshot.admission_closed
    assert stale_rollback.snapshot.generation==3
    current=change(gate,second.snapshot,closed=False)
    assert current.applied and not current.snapshot.admission_closed
    assert current.snapshot.generation==4
    assert not current.snapshot.restart_authorized


def test_replaced_gate_instance_rejects_matching_generation_from_predecessor():
    old=module.DrainAdmissionGate(noop)
    old_closed=change(old,old.snapshot(),closed=True).snapshot
    replacement=module.DrainAdmissionGate(noop)
    new_closed=change(replacement,replacement.snapshot(),closed=True).snapshot
    assert old_closed.generation==new_closed.generation
    assert old_closed.process_instance!=new_closed.process_instance
    rejected=change(replacement,old_closed,closed=False)
    assert rejected.reason=="instance_mismatch" and not rejected.applied
    assert rejected.snapshot.admission_closed
    assert not rejected.snapshot.restart_authorized


def test_pid_change_distinguishes_inherited_gate_incarnation(monkeypatch):
    gate=module.DrainAdmissionGate(noop)
    first=change(gate,gate.snapshot(),closed=True).snapshot
    current_pid=module.os.getpid()
    with monkeypatch.context() as m:
        m.setattr(module.os,"getpid",lambda:current_pid+1)
        inherited=gate.snapshot()
        assert inherited.process_instance!=first.process_instance
        assert inherited.generation==first.generation
        rejected=change(gate,first,closed=False)
        assert rejected.reason=="instance_mismatch"
        assert rejected.snapshot.admission_closed


def test_two_concurrent_commands_from_same_view_exactly_one_wins():
    gate=module.DrainAdmissionGate(noop)
    view=gate.snapshot()
    barrier=threading.Barrier(2)
    def close():
        barrier.wait(timeout=2)
        return change(gate,view,closed=True)
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures=[executor.submit(close) for _ in range(2)]
        outcomes=[f.result(timeout=3) for f in futures]
    assert sorted(r.reason for r in outcomes)==["applied","generation_mismatch"]
    assert sum(r.applied for r in outcomes)==1
    assert gate.snapshot().generation==1
    assert gate.snapshot().admission_closed


@pytest.mark.parametrize("invalid", [True,-1,1.0,"0",None])
def test_invalid_generation_never_mutates_closed_state(invalid):
    gate=module.DrainAdmissionGate(noop)
    initial=gate.snapshot()
    result=gate.compare_and_set_admission(expected_instance=initial.process_instance,
        expected_generation=invalid,closed=True)
    assert result.reason=="invalid_request"
    assert not result.applied and result.snapshot.generation==0
    assert not result.snapshot.admission_closed


def test_current_state_noop_and_no_unconditional_mutator():
    gate=module.DrainAdmissionGate(noop)
    first=gate.snapshot()
    same=change(gate,first,closed=False)
    assert same.reason=="unchanged" and not same.applied
    assert same.snapshot.generation==0
    assert not hasattr(gate,"close_admission")
    assert not hasattr(gate,"reopen_admission")
    invalid=gate.compare_and_set_admission(expected_instance=first.process_instance,
        expected_generation=0,closed="true")
    assert invalid.reason=="invalid_request"
    assert not gate.snapshot().admission_closed


@pytest.mark.asyncio
async def test_detached_snapshot_is_partial_even_after_closed_asgi_quiescence_and_completion():
    tracker=DetachedWorkTracker(retention_limit=1)
    release=asyncio.Event()
    tasks=[]
    async def detached():
        await release.wait()
    async def inner(scope,receive,send):
        tasks.extend([tracker.spawn(detached(),kind=DetachedWorkKind.DEBATE_RUN_SAVE)
                      for _ in range(2)])
    gate=module.DrainAdmissionGate(inner,detached_tracker=tracker)
    async def send(event):
        pass
    async def receive():
        return {"type":"http.disconnect"}
    await gate({"type":"http"},receive,send)
    closed=change(gate,gate.snapshot(),closed=True)
    try:
        assert closed.applied and closed.snapshot.asgi_quiescent
        assert closed.snapshot.detached_retained_active==1
        assert closed.snapshot.detached_overflow_active==1
        assert closed.snapshot.detached_overflow_seen is True
        assert closed.snapshot.background_coverage=="partial_known_origins_only"
        assert not closed.snapshot.restart_authorized
    finally:
        release.set()
        await asyncio.gather(*tasks)
    await asyncio.sleep(0)
    after=gate.snapshot()
    assert after.asgi_quiescent
    assert after.detached_retained_active==0 and after.detached_overflow_active==0
    assert after.detached_overflow_seen is True
    assert after.background_coverage=="partial_known_origins_only"
    assert not after.restart_authorized
    assert change(gate,after,closed=False).applied


def test_detached_telemetry_failure_reports_unknown_not_false_zero():
    class FailedTracker:
        def snapshot(self):
            raise RuntimeError("synthetic-sensitive-marker")
    gate=module.DrainAdmissionGate(noop,detached_tracker=FailedTracker())
    closed=change(gate,gate.snapshot(),closed=True)
    assert closed.applied and closed.snapshot.admission_closed
    assert closed.snapshot.background_coverage=="unavailable"
    assert closed.snapshot.detached_retained_active is None
    assert closed.snapshot.detached_overflow_active is None
    assert closed.snapshot.detached_overflow_seen is None
    assert not closed.snapshot.restart_authorized
    assert "synthetic-sensitive-marker" not in repr(closed.snapshot)
