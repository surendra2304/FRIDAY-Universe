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
