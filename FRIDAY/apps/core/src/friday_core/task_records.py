"""
FRIDAY/apps/core/src/friday_core/task_records.py — unified task records (TASK-CORE-003).

The universe task router knows *assignment* (which owner agent a task went to)
and the universe dispatch bus knows *execution* (the receipt and result), but
nothing tied the two into one trackable record. This module is that unified
record: TASK-ID, owner agent, status, result — with a full, immutable
lifecycle audit trail — so FRIDAY can assign work, track it and report
completion (the TASK-ORCH-002 dependency).

Design notes:
- ``TaskRecordStore`` is the isolated in-memory implementation used by tests.
  Production uses ``OracleTaskRecordStore`` in FRIDAY's own Oracle schema and
  fails closed when that durable backend is unavailable.
- Both backends implement the same create / record_* / get / list / report
  interface, so the router and dispatch bus do not depend on storage details.
- Thread-safe: every store method takes a lock because the dispatch bus can be
  called from worker threads. Mutation methods raise ``KeyError`` on unknown
  task IDs (fail loud, never silently no-op).
- The SAME store instance is meant to be shared between a ``UniverseTaskRouter``
  and a ``UniverseDispatchBus``; the caller (FRIDAY, under TASK-ORCH-002)
  wires them together. The router records submission/assignment; the bus
  records dispatch/completion per its own dispatch task IDs.

Lifecycle (canonical order):
    submitted -> assigned -> dispatched -> completed | failed
    submitted -> routing_failed          (router could not assign an owner)
Transitions are *recorded*, not policed: a re-dispatch after a failure is a
legitimate flow, so the store appends to history instead of rejecting.
"""
from __future__ import annotations

import threading
import time
import json
import os
import sys
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TaskStatus(str, Enum):
    """Task record lifecycle statuses (minimal, documented set).

    - ``submitted``: the task exists (typically created by the task router)
      but no owner agent has been chosen yet.
    - ``assigned``: the router chose an owner agent for the task.
    - ``dispatched``: the task has been handed to the dispatch bus for
      delivery/execution by its owner agent.
    - ``completed``: execution finished successfully; ``TaskRecord.result``
      carries the receipt/result summary.
    - ``failed``: execution finished unsuccessfully; ``TaskRecord.error``
      carries the reason.
    - ``routing_failed``: the router could not assign an owner at all (e.g.
      no agents registered, or the routing request referenced an unknown
      task). Kept distinct from ``failed`` so assignment failures are never
      confused with execution failures.
    """

    SUBMITTED = "submitted"
    ASSIGNED = "assigned"
    DISPATCHED = "dispatched"
    COMPLETED = "completed"
    FAILED = "failed"
    ROUTING_FAILED = "routing_failed"


#: Every status value the store will accept as a transition target.
VALID_STATUSES: frozenset[str] = frozenset(s.value for s in TaskStatus)


#: Placeholder ``from_status`` for the history entry created with the record
#: (a new record has no prior status). Kept as "" so every history tuple is a
#: plain (timestamp, from_status, to_status) triple of strings.
_NO_PRIOR_STATUS = ""


@dataclass
class TaskRecord:
    """One unified, trackable task record (TASK-ID, owner agent, status, result).

    Fields:
        task_id: unique TASK-ID. Router tasks use their ``task_<hex>`` id;
            dispatch-bus executions use the receipt's ``disp_<hex>`` id.
        description: human-readable description of the work.
        owner_agent: agent responsible for the work ("" while unassigned).
        status: current ``TaskStatus`` value (plain string for JSON friendliness).
        result: outcome payload on completion (receipt/result summary from the
            dispatch bus, or whatever the caller considers the result). A
            claimed dispatch temporarily holds internal handoff metadata here.
        error: failure reason when status is ``failed`` or ``routing_failed``.
        rationale: the router's ``RoutingDecision.reason`` for the assignment,
            when available (optional).
        created_at / updated_at: record creation and last-transition times.
        assigned_at: timestamp of the submitted->assigned transition (None before).
        completed_at: timestamp of the ->completed transition (None before).
        history: immutable audit trail of
            ``(timestamp, from_status, to_status)`` tuples, append-only, in
            order. Record creation is logged as ``("", "submitted")``.

    Callers should treat records as read-only; the store is the only writer.
    """

    task_id: str
    description: str = ""
    owner_agent: str = ""
    status: str = TaskStatus.SUBMITTED.value
    result: Any = None
    error: str = ""
    rationale: str | None = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = 0.0
    assigned_at: float | None = None
    completed_at: float | None = None
    history: list[tuple[float, str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.updated_at:
            self.updated_at = self.created_at
        if not self.history:
            self.history = [(self.created_at, _NO_PRIOR_STATUS, self.status)]


class TaskRecordStore:
    """In-memory, insertion-ordered, thread-safe store of :class:`TaskRecord`.

    Contract:
    - ``create`` raises ``ValueError`` on a duplicate task_id (fail loud).
    - All mutating ``record_*`` methods raise ``KeyError`` with a clear
      message for an unknown task_id (fail loud, never a silent no-op).
    - ``get``/``list``/``report`` are read-only and never raise on unknown ids.
    - Every mutation appends to the record's ``history`` and bumps
      ``updated_at``; history is append-only (auditability).
    """

    def __init__(self) -> None:
        # dict preserves insertion order -> list()/report() are deterministic.
        self._records: dict[str, TaskRecord] = {}
        # RLock: mutations are short and never re-enter today, but RLock keeps
        # the store safe if a future method ever composes two public calls.
        self._lock = threading.RLock()

    # ------------------------------------------------------------------
    # internals (call only while holding self._lock)
    # ------------------------------------------------------------------
    def _require(self, task_id: str) -> TaskRecord:
        record = self._records.get(task_id)
        if record is None:
            raise KeyError(
                f"Unknown task_id {task_id!r}: no task record exists "
                f"(store holds {len(self._records)} record(s))"
            )
        return record

    def _transition(self, record: TaskRecord, to_status: str,
                    timestamp: float | None = None) -> None:
        if to_status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid task status {to_status!r}; expected one of "
                f"{sorted(VALID_STATUSES)}"
            )
        now = timestamp if timestamp is not None else time.time()
        record.history.append((now, record.status, to_status))
        record.status = to_status
        record.updated_at = now

    # ------------------------------------------------------------------
    # public API
    # ------------------------------------------------------------------
    def create(self, task_id: str, description: str = "",
               owner_agent: str = "", rationale: str | None = None) -> TaskRecord:
        """Create a new record in ``submitted`` status.

        Raises ``ValueError`` if a record with this task_id already exists.
        """
        with self._lock:
            if task_id in self._records:
                raise ValueError(
                    f"Task record already exists for task_id {task_id!r}; "
                    "task IDs must be unique"
                )
            record = TaskRecord(
                task_id=task_id, description=description,
                owner_agent=owner_agent, rationale=rationale,
            )
            self._records[task_id] = record
            return record

    def record_assignment(self, task_id: str, owner_agent: str,
                          rationale: str | None = None) -> TaskRecord:
        """Record that the router assigned the task to ``owner_agent``."""
        with self._lock:
            record = self._require(task_id)
            record.owner_agent = owner_agent
            if rationale is not None:
                record.rationale = rationale
            self._transition(record, TaskStatus.ASSIGNED.value)
            record.assigned_at = record.updated_at
            return record

    def record_dispatch(self, task_id: str) -> TaskRecord:
        """Record that the task was handed to the dispatch bus for delivery."""
        with self._lock:
            record = self._require(task_id)
            self._transition(record, TaskStatus.DISPATCHED.value)
            return record

    def claim_dispatch(self, task_id: str, agent: str, started_at: float) -> TaskRecord:
        """Bind a dispatch to its specialist before the bus attempts delivery."""
        with self._lock:
            record = self._require(task_id)
            if record.status not in {TaskStatus.SUBMITTED.value, TaskStatus.ASSIGNED.value}:
                raise ValueError("Task already handed off")
            if record.owner_agent and record.owner_agent.casefold() != agent.casefold():
                raise ValueError("The task is assigned to a different specialist")
            record.owner_agent = agent
            record.result = {"source": "dispatch_handoff", "task_id": task_id,
                             "agent": agent, "started_at": started_at}
            self._transition(record, TaskStatus.DISPATCHED.value)
            return record

    def finish_dispatch(
        self, task_id: str, receipt: dict[str, Any], started_at: float,
    ) -> TaskRecord:
        """Keep the first terminal receipt for this bound dispatch."""
        with self._lock:
            record = self._require(task_id)
            binding = record.result
            if (
                not isinstance(binding, dict)
                or binding.get("source") not in {"dispatch_handoff", "dispatch_terminal_receipt"}
                or binding.get("task_id") != task_id
                or binding.get("agent") != record.owner_agent
                or binding.get("started_at") != started_at
                or receipt.get("task_id") != task_id
                or receipt.get("agent") != record.owner_agent
            ):
                raise ValueError("Task does not have a matching dispatch binding")
            if (record.status in {TaskStatus.COMPLETED.value, TaskStatus.FAILED.value}
                    and binding["source"] == "dispatch_terminal_receipt"):
                return record
            if (record.status != TaskStatus.DISPATCHED.value
                    or binding["source"] != "dispatch_handoff"):
                raise ValueError("Task is not waiting for a dispatch outcome")
            status = receipt.get("status")
            if status not in {TaskStatus.COMPLETED.value, TaskStatus.FAILED.value}:
                raise ValueError("Dispatch outcome is not terminal")
            record.result = {**receipt, "source": "dispatch_terminal_receipt",
                             "started_at": binding["started_at"]}
            record.error = (receipt.get("error") or "agent reported failure") if status == "failed" else ""
            self._transition(record, status)
            record.completed_at = record.updated_at
            return record

    def record_completion(self, task_id: str, result: Any = None) -> TaskRecord:
        """Record successful completion; ``result`` carries the outcome."""
        with self._lock:
            record = self._require(task_id)
            record.result = result
            record.error = ""
            self._transition(record, TaskStatus.COMPLETED.value)
            record.completed_at = record.updated_at
            return record

    def record_failure(self, task_id: str, error: str = "") -> TaskRecord:
        """Record an execution failure; ``error`` carries the reason."""
        with self._lock:
            record = self._require(task_id)
            record.error = error
            self._transition(record, TaskStatus.FAILED.value)
            return record

    def record_routing_failed(self, task_id: str, reason: str = "") -> TaskRecord:
        """Record that the router could not assign an owner agent at all."""
        with self._lock:
            record = self._require(task_id)
            record.error = reason
            self._transition(record, TaskStatus.ROUTING_FAILED.value)
            return record

    def get(self, task_id: str) -> TaskRecord | None:
        """Return the record for ``task_id`` or None (lookup, never raises)."""
        with self._lock:
            return self._records.get(task_id)

    def list(self, status: str | None = None,
             agent: str | None = None) -> list[TaskRecord]:
        """List records in insertion order, optionally filtered.

        ``status`` must be a valid :class:`TaskStatus` value when given
        (``ValueError`` otherwise — a typo in a filter must fail loudly, not
        silently return an empty list). ``agent`` filters by owner agent.
        """
        with self._lock:
            if status is not None and status not in VALID_STATUSES:
                raise ValueError(
                    f"Invalid status filter {status!r}; expected one of "
                    f"{sorted(VALID_STATUSES)}"
                )
            records = list(self._records.values())
        if status is not None:
            records = [r for r in records if r.status == status]
        if agent is not None:
            records = [r for r in records if r.owner_agent == agent]
        return records

    def report(self) -> dict[str, Any]:
        """Aggregate counts: per status, per owner agent.

        ``by_status`` always contains every documented status key (0 when
        absent) so the shape is deterministic; ``by_agent`` only contains
        agents that own at least one record, with ``unassigned`` counting
        records that have no owner yet.
        """
        with self._lock:
            by_status: dict[str, int] = {s.value: 0 for s in TaskStatus}
            by_agent: dict[str, int] = {}
            unassigned = 0
            for record in self._records.values():
                by_status[record.status] += 1
                if record.owner_agent:
                    by_agent[record.owner_agent] = (
                        by_agent.get(record.owner_agent, 0) + 1
                    )
                else:
                    unassigned += 1
            return {
                "total": len(self._records),
                "by_status": by_status,
                "by_agent": by_agent,
                "unassigned": unassigned,
            }


class OracleTaskRecordStore(TaskRecordStore):
    """Oracle-backed task ledger using FRIDAY's own schema.

    The in-memory implementation remains the isolated test backend. Production
    uses Oracle and fails closed if the FRIDAY schema cannot be reached.
    """

    def __init__(self, engine: Any = None) -> None:
        super().__init__()
        self._engine = engine
        self._table = None
        self._ready = engine is not None
        self._ready_lock = threading.Lock()
        if engine is not None:
            from friday.core.oracle import task_records_table
            self._table = task_records_table

    def _ensure_ready(self) -> None:
        if self._ready:
            return
        with self._ready_lock:
            if not self._ready:
                from friday.core.oracle import ensure_schema, get_engine, task_records_table
                self._engine = self._engine or get_engine(create_schema=False)
                self._table = task_records_table
                ensure_schema(self._engine)
                self._ready = True

    @staticmethod
    def _decode(row: Any) -> TaskRecord:
        return TaskRecord(
            task_id=row["task_id"], description=row["description"] or "",
            owner_agent=row["owner_agent"] or "", status=row["status"],
            result=json.loads(row["result_json"]) if row["result_json"] else None,
            error=row["error_text"] or "", rationale=row["rationale"],
            created_at=float(row["created_at"]), updated_at=float(row["updated_at"]),
            assigned_at=row["assigned_at"], completed_at=row["completed_at"],
            history=[tuple(item) for item in json.loads(row["history_json"])],
        )

    @staticmethod
    def _values(record: TaskRecord) -> dict[str, Any]:
        return {
            "task_id": record.task_id, "description": record.description,
            "owner_agent": record.owner_agent, "status": record.status,
            "result_json": json.dumps(record.result, ensure_ascii=False) if record.result is not None else None,
            "error_text": record.error or None, "rationale": record.rationale,
            "created_at": record.created_at, "updated_at": record.updated_at,
            "assigned_at": record.assigned_at, "completed_at": record.completed_at,
            "history_json": json.dumps(record.history),
        }

    def _mutate(self, task_id: str, method: str, *args: Any, **kwargs: Any) -> TaskRecord:
        from sqlalchemy import select, update
        self._ensure_ready()
        with self._engine.begin() as conn:
            row = conn.execute(select(self._table).where(
                self._table.c.task_id == task_id).with_for_update()).mappings().first()
            if row is None:
                raise KeyError(f"Unknown task_id {task_id!r}: no task record exists")
            record = self._decode(row)
            temporary = TaskRecordStore()
            temporary._records[task_id] = record
            changed = getattr(temporary, method)(task_id, *args, **kwargs)
            conn.execute(update(self._table).where(
                self._table.c.task_id == task_id).values(**self._values(changed)))
            return changed

    def create(self, task_id: str, description: str = "", owner_agent: str = "",
               rationale: str | None = None) -> TaskRecord:
        from sqlalchemy import insert
        self._ensure_ready()
        record = TaskRecord(task_id, description, owner_agent, rationale=rationale)
        try:
            with self._engine.begin() as conn:
                conn.execute(insert(self._table).values(**self._values(record)))
        except Exception as exc:
            # Keep duplicate IDs distinguishable while not masking connectivity
            # failures as successful writes.
            from sqlalchemy.exc import IntegrityError
            if isinstance(exc, IntegrityError):
                raise ValueError(f"Task record already exists for task_id {task_id!r}") from exc
            raise
        return record

    def record_assignment(self, task_id: str, owner_agent: str,
                          rationale: str | None = None) -> TaskRecord:
        return self._mutate(task_id, "record_assignment", owner_agent, rationale)

    def record_dispatch(self, task_id: str) -> TaskRecord:
        return self._mutate(task_id, "record_dispatch")

    def claim_dispatch(self, task_id: str, agent: str, started_at: float) -> TaskRecord:
        return self._mutate(task_id, "claim_dispatch", agent, started_at)

    def finish_dispatch(
        self, task_id: str, receipt: dict[str, Any], started_at: float,
    ) -> TaskRecord:
        # _mutate keeps the read/check/write under the Oracle row lock.
        return self._mutate(task_id, "finish_dispatch", receipt, started_at)

    def record_completion(self, task_id: str, result: Any = None) -> TaskRecord:
        return self._mutate(task_id, "record_completion", result)

    def record_failure(self, task_id: str, error: str = "") -> TaskRecord:
        return self._mutate(task_id, "record_failure", error)

    def record_routing_failed(self, task_id: str, reason: str = "") -> TaskRecord:
        return self._mutate(task_id, "record_routing_failed", reason)

    def get(self, task_id: str) -> TaskRecord | None:
        from sqlalchemy import select
        self._ensure_ready()
        with self._engine.connect() as conn:
            row = conn.execute(select(self._table).where(
                self._table.c.task_id == task_id)).mappings().first()
        return self._decode(row) if row else None

    def list(self, status: str | None = None,
             agent: str | None = None) -> list[TaskRecord]:
        from sqlalchemy import select
        self._ensure_ready()
        if status is not None and status not in VALID_STATUSES:
            raise ValueError(f"Invalid status filter {status!r}; expected one of {sorted(VALID_STATUSES)}")
        query = select(self._table).order_by(self._table.c.created_at, self._table.c.task_id)
        if status is not None:
            query = query.where(self._table.c.status == status)
        if agent is not None:
            query = query.where(self._table.c.owner_agent == agent)
        with self._engine.connect() as conn:
            rows = conn.execute(query).mappings().all()
        return [self._decode(row) for row in rows]

    def report(self) -> dict[str, Any]:
        records = self.list()
        by_status = {status.value: 0 for status in TaskStatus}
        by_agent: dict[str, int] = {}
        unassigned = 0
        for record in records:
            by_status[record.status] += 1
            if record.owner_agent:
                by_agent[record.owner_agent] = by_agent.get(record.owner_agent, 0) + 1
            else:
                unassigned += 1
        return {"total": len(records), "by_status": by_status,
                "by_agent": by_agent, "unassigned": unassigned}


# ----------------------------------------------------------------------
# shared process-wide store (TASK-ORCH-002)
# ----------------------------------------------------------------------
_SHARED_STORE: "TaskRecordStore | None" = None
_SHARED_STORE_LOCK = threading.Lock()


def get_shared_task_records() -> "TaskRecordStore":
    """Return the one process-wide shared ``TaskRecordStore`` (lazily created).

    TASK-ORCH-002: the universe task router (assignment) and the universe
    dispatch bus (execution) record into the SAME store, so one task leaves
    one coherent lifecycle trail: ``submitted -> assigned -> dispatched ->
    completed | failed``. Both ``friday_core.universe_task_router.engine``
    and ``friday_core.universe_dispatch_bus.engine`` are wired to this
    singleton at import time; tests that need isolation construct their own
    ``TaskRecordStore`` and pass it explicitly.
    """
    global _SHARED_STORE
    if _SHARED_STORE is None:
        with _SHARED_STORE_LOCK:
            if _SHARED_STORE is None:
                # Unit tests remain isolated and deterministic. Runtime always
                # uses FRIDAY's Oracle schema; no process-local fallback.
                ephemeral = (
                    os.getenv("FRIDAY_ENV", "").strip().lower() in {"testing", "test"}
                    or "pytest" in sys.modules
                )
                _SHARED_STORE = (TaskRecordStore() if ephemeral
                                 else OracleTaskRecordStore())
    return _SHARED_STORE
