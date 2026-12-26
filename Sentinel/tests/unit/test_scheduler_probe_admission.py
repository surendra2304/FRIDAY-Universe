"""Synthetic local scheduler admission; no external targets/providers."""
import asyncio
import pytest
from sentinel.modules.operations.scheduler import AssessmentScheduler, ProbeAdmissionClosed


def test_admission_defers_new_probes_and_preserves_due_state():
    async def go():
        started=asyncio.Event()
        release=asyncio.Event()
        calls=[]
        async def fixture_provider(job):
            calls.append(job.job_id)
            started.set()
            await release.wait()
            return None
        scheduler=AssessmentScheduler(snapshot_provider=fixture_provider)
        j=scheduler.add_monitoring_job("fixture-a","fixture local","fixture",300)
        scheduler._consecutive_failures[j.job_id]=2
        due=j.next_run
        existing=asyncio.create_task(scheduler.run_job_now(j.job_id))
        await asyncio.wait_for(started.wait(),1)
        gen=scheduler.close_probe_admission()
        assert scheduler.close_probe_admission()==gen
        assert scheduler.probe_admission_receipt()["active_probes"]==1
        with pytest.raises(ProbeAdmissionClosed):
            await scheduler.run_job_now(j.job_id)
        assert await scheduler.run_due_jobs()=={}
        assert calls==["fixture-a"] and j.next_run==due
        assert j.run_count==0 and j.failure_count==0 and scheduler._consecutive_failures[j.job_id]==2
        timed=await scheduler.wait_probe_quiescence(generation=gen,timeout=.01)
        assert timed["wait_result"]=="timeout"
        release.set()
        assert await asyncio.wait_for(existing,1)==[]
        local=await scheduler.wait_probe_quiescence(generation=gen,timeout=.2)
        assert local["wait_result"]=="local_probe_only" and local["active_probes"]==0
        assert not local["fleet_quiescent"] and not local["maintenance_authorized"]
        assert not local["other_background_work_verified"]
        assert scheduler.reopen_probe_admission(expected_generation=gen)
        stale=await scheduler.wait_probe_quiescence(generation=gen,timeout=.1)
        assert stale["wait_result"]=="generation_invalidated"
        assert await scheduler.run_job_now(j.job_id)==[]
        assert calls==["fixture-a","fixture-a"]
    asyncio.run(go())


def test_cancelled_probe_releases_count_without_claiming_fleet_quiet():
    async def go():
        started=asyncio.Event()
        async def fixture_provider(job):
            started.set()
            await asyncio.Future()
        scheduler=AssessmentScheduler(snapshot_provider=fixture_provider)
        j=scheduler.add_monitoring_job("fixture-b","fixture local","fixture",300)
        task=asyncio.create_task(scheduler.run_job_now(j.job_id))
        await asyncio.wait_for(started.wait(),1)
        gen=scheduler.close_probe_admission()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        local=await scheduler.wait_probe_quiescence(generation=gen,timeout=.1)
        assert local["local_probe_quiescent"] and not local["fleet_quiescent"]
    asyncio.run(go())
