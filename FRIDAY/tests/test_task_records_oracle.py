"""Persistence contract for the task ledger (SQLite is test-only here)."""
from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy import create_engine

CORE_SRC = Path(__file__).resolve().parents[1] / "apps" / "core" / "src"
if str(CORE_SRC) not in sys.path:
    sys.path.insert(0, str(CORE_SRC))

from friday.core.oracle import task_records_table
from friday_core.task_records import OracleTaskRecordStore


def test_records_survive_store_recreation_and_keep_lifecycle():
    engine = create_engine("sqlite://")
    task_records_table.create(engine)
    first = OracleTaskRecordStore(engine=engine)
    first.create("task_persist_001", "research", "")
    first.record_assignment("task_persist_001", "intelx", "news")
    first.record_dispatch("task_persist_001")
    first.record_completion("task_persist_001", {"items": ["one"]})

    second = OracleTaskRecordStore(engine=engine)
    record = second.get("task_persist_001")
    assert record is not None
    assert record.status == "completed"
    assert record.result == {"items": ["one"]}
    assert [transition[2] for transition in record.history] == [
        "submitted", "assigned", "dispatched", "completed"
    ]
    assert second.report()["by_agent"] == {"intelx": 1}
    engine.dispose()
