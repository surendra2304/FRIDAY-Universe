"""Synthetic exact-source detached-origin proof; no real memory or provider."""
import asyncio
from dataclasses import asdict
from types import SimpleNamespace

import pytest

from app.utils.detached_work import DetachedWorkKind as Kind, DetachedWorkTracker


async def eventually(predicate):
    for _ in range(100):
        if predicate():
            return
        await asyncio.sleep(0)
    raise AssertionError("condition did not converge")


@pytest.mark.asyncio
async def test_retained_lifetime_and_cancel_are_observed_without_cancelling_business_work():
    tracker=DetachedWorkTracker(retention_limit=2)
    entered=asyncio.Event()
    release=asyncio.Event()
    async def work():
        entered.set()
        await release.wait()
        return "synthetic"
    task=tracker.spawn(work(),kind=Kind.ORCHESTRATOR_TASK_SAVE)
    await asyncio.wait_for(entered.wait(),2)
    assert tracker.snapshot().retained_active==1
    assert tracker.snapshot().known_origins[Kind.ORCHESTRATOR_TASK_SAVE.value].started==1
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    await eventually(lambda: tracker.snapshot().retained_active==0)
    s=tracker.snapshot()
    assert s.known_origins[Kind.ORCHESTRATOR_TASK_SAVE.value].cancelled==1
    assert s.background_coverage=="partial_known_origins_only"
    assert not s.restart_authorized


@pytest.mark.asyncio
async def test_error_counts_and_log_do_not_include_raw_exception(caplog):
    tracker=DetachedWorkTracker()
    async def fail():
        raise RuntimeError("synthetic-sensitive-marker")
    task=tracker.spawn(fail(),kind=Kind.DEBATE_RUN_SAVE)
    with pytest.raises(RuntimeError,match="synthetic-sensitive-marker"):
        await task
    await eventually(lambda: tracker.snapshot().retained_active==0)
    s=tracker.snapshot()
    assert s.known_origins[Kind.DEBATE_RUN_SAVE.value].failed==1
    assert "Detached work failed: origin=debate_run_save" in caplog.text
    assert "synthetic-sensitive-marker" not in caplog.text
    assert "synthetic-sensitive-marker" not in str(asdict(s))


@pytest.mark.asyncio
async def test_retention_overflow_does_not_drop_or_queue_work_and_stays_visible():
    tracker=DetachedWorkTracker(retention_limit=1)
    release=asyncio.Event()
    entered=[]
    async def work(i):
        entered.append(i)
        await release.wait()
        return i
    tasks=[tracker.spawn(work(i),kind=Kind.DEBATE_MESSAGE_SAVE) for i in range(3)]
    try:
        await eventually(lambda: len(entered)==3)
        s=tracker.snapshot()
        assert s.retained_active==1 and s.overflow_active==2 and s.overflow_seen
        assert s.known_origins[Kind.DEBATE_MESSAGE_SAVE.value].overflow_started==2
        assert not s.restart_authorized
    finally:
        release.set()
        assert await asyncio.gather(*tasks)==[0,1,2]
    await eventually(lambda: tracker.snapshot().retained_active==tracker.snapshot().overflow_active==0)
    s=tracker.snapshot()
    assert s.overflow_seen
    assert s.known_origins[Kind.DEBATE_MESSAGE_SAVE.value].completed==3
    assert not s.restart_authorized


def test_invalid_cap_and_existing_no_running_loop_semantics():
    for cap in (0, -1, True, 1.0):
        with pytest.raises(ValueError):
            DetachedWorkTracker(cap)
    async def work():
        pass
    coro=work()
    try:
        with pytest.raises(RuntimeError):
            DetachedWorkTracker().spawn(coro,kind=Kind.STARTUP_PROVIDER_PREWARM)
    finally:
        coro.close()


class HeldSyntheticMemory:
    """No storage engine or network; captures only counts in synthetic tests."""
    def __init__(self):
        self.release=asyncio.Event()
        self.calls=[]
    async def _hold(self,kind):
        self.calls.append(kind)
        await self.release.wait()
    async def save_task(self,record):
        await self._hold("task")
    async def save_run(self,record):
        await self._hold("run")
    async def save_message(self,record):
        await self._hold("message")


@pytest.mark.asyncio
async def test_actual_orchestrator_returns_with_two_known_detached_saves_still_active(monkeypatch):
    from app.core import orchestrator as module
    from app.agents.debate import CollaborationResult
    tracker=DetachedWorkTracker()
    monkeypatch.setattr(module,"detached_work",tracker)
    memory=HeldSyntheticMemory()
    orch=module.Orchestrator(memory=memory)
    async def collaboration(**kwargs):
        return CollaborationResult(
            debate_id="synthetic-debate",task_id=kwargs["task_id"],
            canonical_problem="synthetic",final_answer="synthetic answer",confidence=0.5,
            participating_agents=["researcher"],models_used=["synthetic-model"],
        )
    monkeypatch.setattr(orch.debate_engine,"run_collaboration",collaboration)
    try:
        result=await orch.process_task(module.OrchestrationRequest(question="synthetic question",mode="fast",max_agents=1))
        assert result.answer=="synthetic answer"
        await eventually(lambda: len(memory.calls)==2)
        assert memory.calls==["task","task"]
        s=tracker.snapshot()
        assert s.known_origins[Kind.ORCHESTRATOR_TASK_SAVE.value].retained_active==2
        assert not s.restart_authorized
    finally:
        memory.release.set()
        await eventually(lambda: tracker.snapshot().retained_active==0)
    assert tracker.snapshot().known_origins[Kind.ORCHESTRATOR_TASK_SAVE.value].completed==2


@pytest.mark.asyncio
@pytest.mark.parametrize("healthy", [True,False])
async def test_actual_debate_call_sites_observe_success_and_failure_records_without_provider(monkeypatch,healthy):
    from app.agents import debate as module
    from app.agents.roles import register_all_specialists
    from app.providers.base import ProviderResponse
    register_all_specialists()
    tracker=DetachedWorkTracker()
    monkeypatch.setattr(module,"detached_work",tracker)
    memory=HeldSyntheticMemory()
    engine=module.CollaborationEngine(memory=memory)
    agent=engine.registry.get_agent("researcher")
    assert agent is not None
    monkeypatch.setattr(engine,"_provider_is_usable",lambda cfg:True)
    async def invoke(**kwargs):
        if not healthy:
            return None,0.01,RuntimeError("synthetic provider failure")
        return ProviderResponse(content="synthetic model answer",model="synthetic-model",
            provider="synthetic-provider",total_tokens=10,prompt_tokens=5,completion_tokens=5),0.01,None
    monkeypatch.setattr(engine,"_invoke_single_model",invoke)
    kwargs=dict(task_id="synthetic-task",stage_name="synthetic",round_number=1,
        agent=agent,messages=[])
    try:
        if healthy:
            await engine._execute_agent_call(**kwargs)
            await eventually(lambda: len(memory.calls)==2)
            assert memory.calls==["run","message"]
        else:
            with pytest.raises(module.AgentCallUnavailable):
                await engine._execute_agent_call(**kwargs)
            await eventually(lambda: len(memory.calls)==1)
            assert memory.calls==["run"]
        s=tracker.snapshot()
        assert s.known_origins[Kind.DEBATE_RUN_SAVE.value].retained_active==1
        assert s.known_origins[Kind.DEBATE_MESSAGE_SAVE.value].retained_active==int(healthy)
        assert not s.restart_authorized
    finally:
        memory.release.set()
        await eventually(lambda: tracker.snapshot().retained_active==0)


@pytest.mark.asyncio
async def test_actual_lifespan_prewarm_is_observed_and_watchdog_remains_separate(monkeypatch):
    from app import main
    tracker=DetachedWorkTracker()
    monkeypatch.setattr(main,"detached_work",tracker)
    entered=asyncio.Event()
    release=asyncio.Event()
    watchdog_entered=asyncio.Event()
    watchdog_cancelled=asyncio.Event()
    async def prewarm(endpoints):
        assert len(endpoints)==4
        entered.set()
        await release.wait()
    async def noop(*args,**kwargs):
        pass
    async def watchdog(*args,**kwargs):
        watchdog_entered.set()
        try:
            await asyncio.Event().wait()
        finally:
            watchdog_cancelled.set()
    monkeypatch.setattr(type(main.settings),"validate_database_configuration",lambda self:None)
    monkeypatch.setattr(type(main.settings),"validate_environment",
        lambda self:dict(app_env="testing",database_backend="synthetic",configured_providers=[]))
    monkeypatch.setattr(main,"register_software_specialists",lambda:None)
    monkeypatch.setattr(main.orchestrator,"memory",SimpleNamespace(initialize=noop,close=noop))
    monkeypatch.setattr(main.http_client_pool,"get_client",noop)
    monkeypatch.setattr(main.http_client_pool,"close",noop)
    monkeypatch.setattr(main.http_client_pool,"prewarm",prewarm)
    monkeypatch.setattr(main,"idle_trim_watchdog",watchdog)
    async with main.lifespan(main.app):
        await asyncio.wait_for(entered.wait(),2)
        await asyncio.wait_for(watchdog_entered.wait(),2)
        try:
            s=tracker.snapshot()
            assert s.retained_active==1
            assert s.known_origins[Kind.STARTUP_PROVIDER_PREWARM.value].retained_active==1
            assert s.background_coverage=="partial_known_origins_only"
            assert not s.restart_authorized
        finally:
            release.set()
            await eventually(lambda: tracker.snapshot().retained_active==0)
    assert watchdog_cancelled.is_set()
    assert tracker.snapshot().known_origins[Kind.STARTUP_PROVIDER_PREWARM.value].completed==1
