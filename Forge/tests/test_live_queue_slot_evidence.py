"""Source-exact Forge queue proof; synthetic body, no job or DB."""
import asyncio
import pytest
from app.api import tasks as lane


async def settle(predicate):
    deadline=asyncio.get_running_loop().time()+2
    while not predicate():
        assert asyncio.get_running_loop().time()<deadline
        await asyncio.sleep(.005)


def test_waiting_running_and_cancellation_are_counted_by_actual_slot(monkeypatch):
    async def go():
        started=[]
        hold=asyncio.Event()
        async def fixture_body(task_id,*args):
            started.append(task_id)
            await hold.wait()
        monkeypatch.setattr(lane,"_execution_slots",asyncio.Semaphore(1))
        monkeypatch.setattr(lane,"_running_tasks",{})
        monkeypatch.setattr(lane,"_running_task_slots",set())
        monkeypatch.setattr(lane,"_run_task_body",fixture_body)
        lane._schedule_execution("fixture-running")
        await settle(lambda: started==["fixture-running"])
        lane._schedule_execution("fixture-waiting")
        await asyncio.sleep(.01)
        receipt=await lane.execution_queue_status()
        assert receipt["running"]==["fixture-running"] and receipt["running_count"]==1
        assert receipt["waiting"]==["fixture-waiting"] and receipt["waiting_count"]==1
        waiting=lane._running_tasks["fixture-waiting"]
        waiting.cancel()
        await asyncio.gather(waiting,return_exceptions=True)
        receipt=await lane.execution_queue_status()
        assert receipt["running_count"]==1 and receipt["waiting_count"]==0
        assert len(lane._running_task_slots)==1
        assert "fixture-waiting" not in lane._running_tasks
        running=lane._running_tasks["fixture-running"]
        running.cancel()
        await asyncio.gather(running,return_exceptions=True)
        receipt=await lane.execution_queue_status()
        assert receipt["running_count"]==receipt["waiting_count"]==0
        assert lane._running_task_slots==set()
        assert lane._running_tasks=={}
    asyncio.run(go())


def test_slot_release_on_exception_and_subsequent_runner(monkeypatch):
    async def go():
        calls=[]
        hold=asyncio.Event()
        async def fixture_body(task_id,*args):
            calls.append(task_id)
            if task_id=="fixture-error":
                raise RuntimeError("synthetic failure")
            await hold.wait()
        monkeypatch.setattr(lane,"_execution_slots",asyncio.Semaphore(1))
        monkeypatch.setattr(lane,"_running_tasks",{})
        monkeypatch.setattr(lane,"_running_task_slots",set())
        monkeypatch.setattr(lane,"_run_task_body",fixture_body)
        lane._schedule_execution("fixture-error")
        errored=lane._running_tasks["fixture-error"]
        with pytest.raises(RuntimeError,match="synthetic failure"):
            await errored
        assert lane._running_task_slots==set()
        assert "fixture-error" not in lane._running_tasks
        lane._schedule_execution("fixture-next")
        await settle(lambda: calls==["fixture-error","fixture-next"])
        r=await lane.execution_queue_status()
        assert r["running"]==["fixture-next"] and r["waiting_count"]==0
        hold.set()
        await lane._running_tasks["fixture-next"]
        r=await lane.execution_queue_status()
        assert r["running_count"]==r["waiting_count"]==0
        assert lane._running_task_slots==set()
        assert not lane._running_tasks
    asyncio.run(go())


def test_done_callback_preserves_newer_runner_identity(monkeypatch):
    async def go():
        started=asyncio.Event()
        async def fixture_body(task_id,*args):
            started.set()
            await asyncio.Future()
        monkeypatch.setattr(lane,"_execution_slots",asyncio.Semaphore(1))
        monkeypatch.setattr(lane,"_running_tasks",{})
        monkeypatch.setattr(lane,"_running_task_slots",set())
        monkeypatch.setattr(lane,"_run_task_body",fixture_body)
        lane._schedule_execution("fixture-reused-id")
        old=lane._running_tasks["fixture-reused-id"]
        await asyncio.wait_for(started.wait(),1)
        replacement=asyncio.create_task(asyncio.sleep(10))
        lane._running_tasks["fixture-reused-id"]=replacement
        old.cancel()
        await asyncio.gather(old,return_exceptions=True)
        assert lane._running_tasks["fixture-reused-id"] is replacement
        assert not lane._running_task_slots
        replacement.cancel()
        await asyncio.gather(replacement,return_exceptions=True)
    asyncio.run(go())
