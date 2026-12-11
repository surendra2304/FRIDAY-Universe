"""Killed worker and competing workers; no provider or external operations."""
from __future__ import annotations

import asyncio
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

from app.core.orchestrator import OrchestratorCore
from app.memory.models import TaskEntity, TaskGraph, TaskNode, TaskState
from app.memory.sqlite_test_backend import SQLiteTestDatabase
from app.memory.state_store import StateStore

TASK = "owned-wave-task"


def store(root):
    return StateStore(SQLiteTestDatabase(root / "wave.sqlite"))


async def seed(root):
    db = store(root)
    await db.create_task(TaskEntity(
        id=TASK, goal="write one fixture receipt", workspace_path=str(root), state=TaskState.RUNNING,
    ))
    graph = TaskGraph(id="owned-wave", project_id=TASK, goal="fixture")
    graph.add_node(TaskNode(id="first", title="fixture node"))
    await db.save_task_graph(graph)
    return db


def orchestrator(db, agent):
    return OrchestratorCore(
        store=db,
        registry=SimpleNamespace(create_agent=lambda _: agent),
        ctx_manager=SimpleNamespace(
            build_agent_context=lambda **_: {},
            record_step_result=lambda *_: None,
        ),
    )


async def worker(root):
    class ReceiptThenExit:
        async def execute_step(self, **_):
            with (root / "effect.txt").open("a") as file:
                file.write("effect\n")
                file.flush()
                os.fsync(file.fileno())
            os._exit(71)

    await orchestrator(store(root), ReceiptThenExit()).step_task(TASK)


@pytest.mark.asyncio
async def test_process_exit_after_recorded_effect_does_not_repeat_or_finalize(tmp_path):
    await seed(tmp_path)
    child = subprocess.run([sys.executable, __file__, str(tmp_path)], capture_output=True, text=True, timeout=25)
    assert child.returncode == 71, child.stderr
    db = store(tmp_path)
    graph = await db.get_latest_task_graph_for_project(TASK)

    class NoReplay:
        async def execute_step(self, **_):
            with (tmp_path / "effect.txt").open("a") as file:
                file.write("replayed\n")
            return {"fixture": True}

    replacement = orchestrator(db, NoReplay())

    async def fail_if_verified(*_):
        pytest.fail("an ambiguous wave cannot run the final verification battery")

    replacement._verify_and_repair = fail_if_verified
    assert graph.nodes["first"].status == TaskState.RUNNING
    result = await replacement.run_task(TASK)
    assert result.state == TaskState.RUNNING
    assert (tmp_path / "effect.txt").read_text() == "effect\n"
    assert (await db.get_latest_task_graph_for_project(TASK)).nodes["first"].result is None

    import httpx
    from fastapi import FastAPI
    from app.api import delegate, tasks

    fixture_app = FastAPI()
    fixture_app.include_router(delegate.delegate_router)
    fixture_app.dependency_overrides[tasks.get_state_store] = lambda: db
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=fixture_app), base_url="http://owned",
    ) as client:
        reply = await client.get(f"/forge/tasks/{TASK}/status")
    assert reply.status_code == 200, reply.text
    data = reply.json()
    assert data["receipt"] is None
    assert data["result"]["execution_evidence"] == "wave_claimed_worker_unconfirmed"
    assert "do not replay" in data["summary"]


@pytest.mark.asyncio
async def test_two_workers_cannot_both_dispatch_a_ready_wave(tmp_path):
    await seed(tmp_path)
    started = asyncio.Event()
    release = asyncio.Event()
    entered = []
    both_loaded = asyncio.Event()
    loads = 0

    class BarrierStore(StateStore):
        async def get_latest_task_graph_for_project(self, task_id):
            nonlocal loads
            snapshot = await super().get_latest_task_graph_for_project(task_id)
            loads += 1
            if loads == 2:
                both_loaded.set()
            await asyncio.wait_for(both_loaded.wait(), timeout=4)
            return snapshot

    class ControlledAgent:
        async def execute_step(self, **_):
            entered.append(1)
            started.set()
            await release.wait()
            return {"fixture": True}

    left = orchestrator(BarrierStore(SQLiteTestDatabase(tmp_path / "wave.sqlite")), ControlledAgent())
    right = orchestrator(BarrierStore(SQLiteTestDatabase(tmp_path / "wave.sqlite")), ControlledAgent())
    tasks = [asyncio.create_task(worker.step_task(TASK)) for worker in (left, right)]
    try:
        await asyncio.wait_for(started.wait(), timeout=4)
        done, _ = await asyncio.wait(tasks, timeout=2, return_when=asyncio.FIRST_COMPLETED)
        assert len(done) == 1 and len(entered) == 1
        assert next(iter(done)).result()[1] == []
        release.set()
        results = await asyncio.gather(*tasks)
        assert sorted(len(executed) for _, executed in results) == [0, 1]
        assert (await store(tmp_path).get_latest_task_graph_for_project(TASK)).nodes["first"].result
    finally:
        release.set()
        await asyncio.gather(*tasks, return_exceptions=True)



async def extended_worker(root, scenario):
    db = store(root)

    class FixtureAgent:
        async def execute_step(self, *, node_title, **_):
            with (root / "journal.txt").open("a") as stream:
                stream.write(node_title + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            if node_title == "sibling" and scenario == "parallel_crash":
                # Allow the other specialist to return. Exit only after the
                # completion was durably visible or the old behavior times out.
                for _ in range(35):
                    saved = await db.get_latest_task_graph_for_project(TASK)
                    if saved.nodes["first"].status == TaskState.COMPLETED:
                        break
                    await asyncio.sleep(0.03)
                os._exit(72)
            return {"fixture_receipt": node_title}

    instance = orchestrator(db, FixtureAgent())
    if scenario == "checkpoint_crash":
        task, executed = await instance.step_task(TASK)
        assert task.state == TaskState.RUNNING and executed == ["first"]
        os._exit(73)
    if scenario == "parallel_crash":
        await instance.step_task(TASK)
        raise AssertionError("the fixture worker never crashed")
    task, executed = await instance.step_task(TASK)
    assert executed == (["sibling"] if scenario == "continue_after_checkpoint" else [])
    assert task.state == (TaskState.COMPLETED if executed else TaskState.RUNNING)


@pytest.mark.parametrize("scenario", ["checkpoint_crash", "parallel_crash"])
@pytest.mark.asyncio
async def test_real_worker_restart_preserves_known_results_without_repeating_work(tmp_path, scenario):
    db = await seed(tmp_path)
    graph = await db.get_latest_task_graph_for_project(TASK)
    graph.add_node(TaskNode(id="sibling", title="sibling"))
    if scenario == "checkpoint_crash":
        graph.add_edge("first", "sibling")
    await db.save_task_graph(graph)

    def run(action, code):
        result = subprocess.run(
            [sys.executable, __file__, str(tmp_path), action],
            capture_output=True, text=True, timeout=25,
        )
        assert result.returncode == code, result.stdout + result.stderr

    run(scenario, 73 if scenario == "checkpoint_crash" else 72)
    after = await db.get_latest_task_graph_for_project(TASK)
    assert after.nodes["first"].status == TaskState.COMPLETED
    assert after.nodes["first"].result["fixture_receipt"] == "fixture node"
    if scenario == "checkpoint_crash":
        assert after.nodes["sibling"].status == TaskState.PENDING
        run("continue_after_checkpoint", 0)
        assert (tmp_path / "journal.txt").read_text().splitlines() == ["fixture node", "sibling"]
    else:
        assert after.nodes["sibling"].status == TaskState.RUNNING
        assert after.nodes["sibling"].result is None
        before = (tmp_path / "journal.txt").read_text().splitlines()
        assert sorted(before) == ["fixture node", "sibling"]
        run("refuse_ambiguous_sibling", 0)
        assert (tmp_path / "journal.txt").read_text().splitlines() == before


if __name__ == "__main__":
    root = Path(sys.argv[1])
    asyncio.run(extended_worker(root, sys.argv[2]) if len(sys.argv) > 2 else worker(root))
