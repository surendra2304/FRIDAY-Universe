"""UTP-054: drain a local inference worker without losing its result.

Disposable MicroBatcher, counted in-flight request, stub provider,
short configured shutdown deadline. Completes-before-cutoff returns
its valid matching response once; cannot-return stub gets a typed
BatcherShutdownTimeout by the budget; worker stops accepting new work
and exits cleanly with a lifecycle receipt. No production process.
"""

from __future__ import annotations

import asyncio

import pytest

from app.inference_runtime.batch import BatcherShutdownTimeout, MicroBatcher


@pytest.mark.asyncio
async def test_inflight_completing_before_cutoff_returns_once():
    batcher: MicroBatcher[str] = MicroBatcher(max_batch=1, max_wait_ms=0)
    started = asyncio.Event()
    release = asyncio.Event()
    calls: list[list[str]] = []

    async def worker(payloads: list[str]) -> list[object]:
        calls.append(payloads)
        started.set()
        await release.wait()
        return [f"done:{payloads[0]}"]

    await batcher.start(worker)
    submission = asyncio.create_task(batcher.submit("req-1"))
    await asyncio.wait_for(started.wait(), timeout=1.0)

    close_task = asyncio.create_task(batcher.close(timeout_seconds=2.0))
    await asyncio.sleep(0)
    with pytest.raises(RuntimeError, match="closed batcher"):
        await batcher.submit("late")
    release.set()

    receipt = await asyncio.wait_for(close_task, timeout=1.0)
    assert await submission == "done:req-1"
    assert calls == [["req-1"]]  # exactly once, matching request
    assert receipt == {
        "drained": True,
        "timed_out": False,
        "completed": 1,
        "accepting_new_work": False,
    }


@pytest.mark.asyncio
async def test_stub_past_deadline_gets_typed_terminal_outcome():
    batcher: MicroBatcher[str] = MicroBatcher(max_batch=1, max_wait_ms=0)
    started = asyncio.Event()

    async def worker(payloads: list[str]) -> list[object]:
        started.set()
        await asyncio.sleep(60)  # cannot return before the deadline
        return ["fabricated"]

    await batcher.start(worker)
    submission = asyncio.create_task(batcher.submit("req-slow"))
    await asyncio.wait_for(started.wait(), timeout=1.0)

    receipt = await asyncio.wait_for(
        batcher.close(timeout_seconds=0.2), timeout=2.0
    )
    assert receipt["drained"] is False
    assert receipt["timed_out"] is True
    assert receipt["completed"] == 0
    assert receipt["accepting_new_work"] is False
    with pytest.raises(BatcherShutdownTimeout):
        await submission
    with pytest.raises(RuntimeError, match="closed batcher"):
        await batcher.submit("late")
    # Worker exited cleanly: a second close is an idempotent receipt.
    again = await batcher.close(timeout_seconds=0.2)
    assert again["accepting_new_work"] is False


@pytest.mark.asyncio
async def test_invalid_shutdown_budget_rejected():
    batcher: MicroBatcher[str] = MicroBatcher()
    with pytest.raises(ValueError, match="timeout_seconds"):
        await batcher.close(timeout_seconds=-1)


def test_huge_int_bounds_value_error_not_overflow():
    with pytest.raises(ValueError):
        MicroBatcher(max_wait_ms=10**400)


@pytest.mark.asyncio
async def test_huge_int_timeout_value_error_not_overflow():
    batcher = MicroBatcher(max_batch=1, max_wait_ms=0)
    with pytest.raises(ValueError):
        await batcher.close(timeout_seconds=10**400)
