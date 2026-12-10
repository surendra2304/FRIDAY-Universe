"""The actual queue endpoint distinguishes worker-slot holders from waiters."""
import asyncio

import httpx
import pytest
from fastapi import FastAPI

from app.api import tasks


@pytest.mark.asyncio
async def test_http_queue_moves_waiting_jobs_after_cancellation_and_completion(monkeypatch):
    semaphore = asyncio.Semaphore(1)
    starts = {tid: asyncio.Event() for tid in ("first", "waiting", "next")}
    releases = {tid: asyncio.Event() for tid in starts}
    cleanup = []

    async def body(tid, *_):
        starts[tid].set()
        try:
            await releases[tid].wait()
        finally:
            cleanup.append(tid)

    monkeypatch.setattr(tasks, "_running_tasks", {})
    monkeypatch.setattr(tasks, "_execution_slots", semaphore)
    monkeypatch.setattr(tasks, "_run_task_body", body)
    app = FastAPI()
    app.include_router(tasks.tasks_router)

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://owned") as client:
        async def snapshot(running, waiting):
            response = await client.get("/tasks/queue")
            assert response.status_code == 200
            result = response.json()
            assert result["running"] == running and result["running_count"] == len(running), result
            assert result["waiting"] == waiting and result["waiting_count"] == len(waiting), result

        workers = []
        try:
            for tid in starts:
                tasks._schedule_execution(tid)
                workers.append(tasks._running_tasks[tid])
            first, waiting, next_job = workers
            await asyncio.wait_for(starts["first"].wait(), timeout=1)
            await snapshot(["first"], ["next", "waiting"])

            waiting.cancel()
            await asyncio.gather(waiting, return_exceptions=True)
            await snapshot(["first"], ["next"])
            assert not starts["waiting"].is_set()
            assert "waiting" not in tasks._running_tasks

            releases["first"].set()
            await asyncio.wait_for(starts["next"].wait(), timeout=1)
            await snapshot(["next"], [])
            next_job.cancel()
            await asyncio.gather(first, next_job, return_exceptions=True)
            await snapshot([], [])
            assert set(cleanup) == {"first", "next"}
            assert not tasks._running_tasks
        finally:
            for worker in workers:
                worker.cancel()
            await asyncio.gather(*workers, return_exceptions=True)


@pytest.mark.asyncio
async def test_delegate_informs_caller_it_is_queued_until_worker_starts(monkeypatch, tmp_path):
    import socket
    from contextlib import asynccontextmanager
    from types import SimpleNamespace

    import uvicorn

    from app.api import delegate
    from app.memory.models import TaskEntity, TaskState
    from app.memory.sqlite_test_backend import SQLiteTestDatabase
    from app.memory.state_store import StateStore

    store = StateStore(SQLiteTestDatabase(tmp_path / "forge-queue.sqlite"))
    entered = asyncio.Event()
    release = asyncio.Event()
    slot = asyncio.Semaphore(0)

    class FixturePlanner:
        async def intake_and_plan(self, *, goal, requirements, mode, **_):
            task = TaskEntity(goal=goal, requirements=requirements, mode=mode,
                              workspace_path=str(tmp_path), state=TaskState.READY)
            return await store.create_task(task), SimpleNamespace(nodes={"fixture": object()})

    async def fixture_work(task_id, *_):
        await store.update_task_state(task_id, TaskState.RUNNING)
        entered.set()
        await release.wait()

    monkeypatch.setattr(tasks, "_running_tasks", {})
    monkeypatch.setattr(tasks, "_active_slot_holders", set())
    monkeypatch.setattr(tasks, "_execution_slots", slot)
    monkeypatch.setattr(tasks, "_run_task_body", fixture_work)
    app = FastAPI()
    app.include_router(delegate.delegate_router)
    app.include_router(tasks.tasks_router)
    app.dependency_overrides[tasks.get_state_store] = lambda: store
    app.dependency_overrides[tasks.get_orchestrator] = FixturePlanner
    @asynccontextmanager
    async def loopback_server():
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
            server = uvicorn.Server(uvicorn.Config(app, lifespan="off", log_level="warning"))
            worker_server = asyncio.create_task(server.serve(sockets=[listener]))

            async def wait_for_start():
                while not server.started:
                    if worker_server.done():
                        worker_server.result()
                        raise RuntimeError("fixture server exited before startup")
                    await asyncio.sleep(0.01)

            try:
                await asyncio.wait_for(wait_for_start(), timeout=3)
                async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{port}", trust_env=False) as client:
                    yield client
            finally:
                server.should_exit = True
                await asyncio.wait_for(worker_server, timeout=4)

    worker = None
    async with loopback_server() as client:
        try:
            response = await client.post("/forge/delegate", json={
                "action": "build", "payload": {"goal": "format the disposable fixture"},
            })
            assert response.status_code == 200, response.text
            admitted = response.json()
            task_id = admitted["result"]["forge_task_id"]
            worker = tasks._running_tasks[task_id]
            route = f"/forge/tasks/{task_id}/status"

            queued = (await client.get("/tasks/queue")).json()
            before = (await client.get(route)).json()
            assert queued["waiting"] == [task_id] and not queued["running"]
            assert not entered.is_set()
            assert before["status"] == "PENDING"
            assert admitted["status"] == "PENDING", admitted
            assert admitted["result"]["state"] == "PENDING" and admitted["receipt"] is None

            slot.release()
            await asyncio.wait_for(entered.wait(), timeout=2)
            active = (await client.get("/tasks/queue")).json()
            after = (await client.get(route)).json()
            assert active["running"] == [task_id] and not active["waiting"]
            assert after["status"] == "RUNNING"
        finally:
            release.set()
            if worker:
                worker.cancel()
                await asyncio.gather(worker, return_exceptions=True)
