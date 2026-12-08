"""Completed dispatch receipts remain readable after process restart."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

CORE_SRC = Path(__file__).resolve().parents[1] / "apps" / "core" / "src"
if str(CORE_SRC) not in sys.path:
    sys.path.insert(0, str(CORE_SRC))

from friday_core.task_records import TaskRecordStore  # noqa: E402
from friday_core.universe_dispatch_bus import UniverseDispatchBus  # noqa: E402


def test_completed_receipt_is_restored_from_durable_task_record():
    store = TaskRecordStore()
    task_id = "codex-persisted-receipt-123"
    summary = {
        "task_id": task_id,
        "agent": "Futuris",
        "status": "completed",
        "result": "forecast persisted",
        "latency_ms": 125.5,
        "completed_at": 1_765_000_000.0,
        "error": "",
    }
    store.create(task_id, owner_agent="Futuris")
    store.record_dispatch(task_id)
    store.record_completion(task_id, result=summary)

    # A fresh bus has an empty in-memory receipt cache, like a restarted FRIDAY.
    receipt = UniverseDispatchBus(task_records=store).get_receipt(task_id)

    assert receipt == summary


def test_receipt_is_not_reconstructed_from_an_unrelated_or_incomplete_record():
    store = TaskRecordStore()
    store.create("task-in-progress", owner_agent="Futuris")
    store.record_dispatch("task-in-progress")
    store.create("task-corrupt-summary", owner_agent="Futuris")
    store.record_dispatch("task-corrupt-summary")
    store.record_completion("task-corrupt-summary", result={
        "task_id": "some-other-task",
        "agent": "Futuris",
        "status": "completed",
    })

    bus = UniverseDispatchBus(task_records=store)
    for task_id in ("task-in-progress", "task-corrupt-summary", "unknown-task"):
        with pytest.raises(HTTPException) as raised:
            bus.get_receipt(task_id)
        assert raised.value.status_code == 404
