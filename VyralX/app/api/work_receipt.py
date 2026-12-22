"""Read-only aggregate work snapshot; not a drain lock or restart authorization."""
from __future__ import annotations

import asyncio
import json
import math
import os
import stat
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import case, func, literal, select, union_all

from app.config import get_settings
from app.database import SessionLocal
from app.models import AgentTask, PublishJob, RenderJob, VideoProject
from app.security import require_api_key

router = APIRouter(prefix="/api/operations", dependencies=[Depends(require_api_key)])
_READ_BUDGET_SECONDS = 3.0
_HEARTBEAT_MAX_BYTES = 4096
# Only the fixed status buckets leave the database; never expose record IDs,
# job names, authors, titles, stored payloads, errors, or arbitrary statuses.
_BUCKETS = ("queued", "running", "resumable", "uploading", "pending_review",
            "uncertain", "terminal", "unknown")
_COMMON_TERMINAL = ("completed", "failed", "cancelled")
_LANES = (
    ("renders", RenderJob, {"queued": ("queued",), "running": ("running",),
                             "terminal": _COMMON_TERMINAL}),
    ("publishes", PublishJob, {"queued": ("queued",), "resumable": ("resumable",),
                                 "uploading": ("uploading",), "pending_review": ("pending_approval",),
                                 "uncertain": ("uncertain",),
                                 "terminal": _COMMON_TERMINAL + ("uploaded", "published")}),
    ("agent_tasks", AgentTask, {"queued": ("queued",), "running": ("running",),
                                 "terminal": _COMMON_TERMINAL}),
    ("projects", VideoProject, {"queued": ("queued",), "running": ("running",),
                                  "terminal": _COMMON_TERMINAL}),
)
_inflight: asyncio.Task | None = None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _aggregate_statement():
    selects = []
    for name, model, groups in _LANES:
        all_known = tuple(status for statuses in groups.values() for status in statuses)
        columns = [literal(name).label("lane"), func.count(model.id).label("total")]
        for bucket in _BUCKETS:
            if bucket == "unknown":
                condition = model.status.is_(None) | model.status.not_in(all_known)
                column = func.count(case((condition, model.id)))
            elif bucket in groups:
                column = func.count(case((model.status.in_(groups[bucket]), model.id)))
            else:
                column = literal(0)
            columns.append(column.label(bucket))
        selects.append(select(*columns).select_from(model))
    # One statement, so all buckets have a single database statement snapshot.
    return union_all(*selects)


def _read_aggregate() -> dict:
    # The background task owns the session all the way to completion. A
    # disconnected HTTP request cannot close a connection in use by its query.
    with SessionLocal() as db:
        rows = db.execute(_aggregate_statement()).mappings().all()
    counts = {}
    for row in rows:
        lane = row["lane"]
        if lane not in {item[0] for item in _LANES} or lane in counts:
            raise ValueError("Invalid aggregate shape")
        values = {}
        for key in ("total", *_BUCKETS):
            raw = row[key]
            value = int(raw)
            if isinstance(raw, bool) or raw != value:
                raise ValueError("Invalid aggregate counter")
            values[key] = value
        if any(value < 0 for value in values.values()) or values["total"] != sum(
                values[bucket] for bucket in _BUCKETS):
            raise ValueError("Invalid aggregate counts")
        counts[lane] = values
    if len(counts) != len(_LANES):
        raise ValueError("Incomplete aggregate")
    return {"observed_at": _now(), "lanes": counts}


def _read_finished(task: asyncio.Task) -> None:
    global _inflight
    if not task.cancelled():
        task.exception()  # consume without disclosing raw DB errors
    if _inflight is task:
        _inflight = None


async def _bounded_read() -> tuple[dict | None, str | None]:
    global _inflight
    if _inflight is None or _inflight.done():
        _inflight = asyncio.create_task(asyncio.to_thread(_read_aggregate))
        _inflight.add_done_callback(_read_finished)
    task = _inflight
    if task.get_loop() is not asyncio.get_running_loop():
        return None, "aggregate_read_busy"
    done, _ = await asyncio.wait({task}, timeout=_READ_BUDGET_SECONDS)
    if not done:
        return None, "aggregate_read_pending"
    if task.cancelled():
        return None, "aggregate_unavailable"
    try:
        return task.result(), None
    except Exception:
        return None, "aggregate_unavailable"


def _worker_receipt(settings) -> dict:
    result = {"source": "worker_heartbeat_file", "required": bool(settings.worker_required),
              "state": None, "fresh": False, "reported_at": None, "age_seconds": None,
              "reason": "heartbeat_unavailable"}
    path = settings.data_dir / "worker-heartbeat.json"
    try:
        # Fixed operator-configured path; regular file, no symlink/FIFO, and
        # bounded bytes. Never emit heartbeat PID, job label or raw content.
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        if path.is_symlink():
            return result
        fd = os.open(path, flags)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= _HEARTBEAT_MAX_BYTES:
                return result
            content = os.read(fd, _HEARTBEAT_MAX_BYTES + 1)
        finally:
            os.close(fd)
        if len(content) > _HEARTBEAT_MAX_BYTES:
            return result
        data = json.loads(content)
        if not isinstance(data, dict) or data.get("service") != "vyralx-worker":
            return result
        state = data.get("state")
        if state not in ("idle", "busy", "degraded", "stopped"):
            return result
        updated = datetime.fromisoformat(data["updated_at"])
        if updated.tzinfo is None:
            return result
        updated = updated.astimezone(timezone.utc)
        age = (datetime.now(timezone.utc) - updated).total_seconds()
        timeout = float(settings.worker_heartbeat_timeout_seconds)
        if not math.isfinite(timeout) or timeout <= 0:
            return result
        if not math.isfinite(age) or age < 0:
            result["reason"] = "heartbeat_future_dated"
            return result
        fresh = age <= timeout
        result.update(state=state, fresh=fresh, reported_at=updated.isoformat(),
                      age_seconds=round(age, 3), reason=None if fresh else "heartbeat_stale")
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        pass
    return result


@router.get("/work-receipt")
async def work_receipt(request: Request):
    """Report aggregates and a non-authoritative heartbeat snapshot."""
    if request.query_params:
        raise HTTPException(400, "No query parameters accepted")
    settings = get_settings()
    aggregate, reason = await _bounded_read()
    worker = _worker_receipt(settings)
    outstanding = None
    if aggregate is not None:
        outstanding = sum(
            counts[bucket] for counts in aggregate["lanes"].values()
            for bucket in _BUCKETS if bucket != "terminal"
        )
    observed_idle = bool(outstanding == 0 and worker["fresh"] and worker["state"] == "idle")
    return JSONResponse(
        status_code=200 if aggregate is not None else 503,
        content={
            "status": "observed" if aggregate is not None else "unavailable",
            "reason": reason, "checked_at": _now(),
            "queue_snapshot": aggregate, "queue_source": "single_read_only_sql_statement",
            "outstanding_observed_count": outstanding,
            "worker": worker, "idle_snapshot_observed": observed_idle,
            "lease_state": "unverified", "restart_safe": False,
            "restart_gate_verified": False,
            "limitation": "No atomic drain lock, worker lease verification, or guarantee against new claims.",
        },
    )
