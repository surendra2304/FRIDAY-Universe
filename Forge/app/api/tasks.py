"""
Enhanced Task Management API for Project FORGE & FRIDAY Integration.
Provides full task lifecycle, inspection, logging, artifact download, cancellation, and soft-archive endpoints.
"""

import asyncio
import hmac
import json
import mimetypes
import os
import re
from datetime import datetime, timedelta, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from fastapi.responses import FileResponse

from app.agents.project_types import detect_project_type
from app.api.provider_stamp import get_provider_stamp
from app.api.schemas import (
    ArtifactResponse,
    FileInspection,
    LogEntry,
    TaskActionRequest,
    TaskActionResponse,
    TaskCreateRequest,
    TaskDetailResponse,
    TaskInspectResponse,
    TaskLogsResponse,
    TaskResponse,
    TaskSummaryResponse,
)
from app.api.webhooks import webhook_dispatcher
from app.api.websocket import ws_manager
from app.core.logging import get_logger
from app.core.orchestrator import OrchestratorCore
from app.core.progress_tracker import ProgressTracker
from app.core.workspace import canonical_path, workspace_manager
from app.execution.dependency_manager import DependencyManager
from app.integrations.memora_client import get_memora_client
from app.memory.db import db_manager
from app.memory.models import TaskMode, TaskState
from app.memory.state_store import StateStore
from app.memory.task_lifecycle import InvalidStateTransitionError, TaskStateMachine
from app.verification.engine import verification_engine
from app.verification.security_scanner import OutputSecurityScanner
from app.verification.verdict import POST_VERIFICATION_BLOCK_PREFIX


def _as_utc(value: datetime) -> datetime:
    """Normalize a possibly naive datetime to UTC for comparison."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


logger = get_logger("api.tasks")
tasks_router = APIRouter(prefix="/tasks", tags=["Tasks"])

def _parse_concurrency_limit(
    raw_value: str | None, *, default: int = 3, maximum: int = 32
) -> int:
    """Parse an operator-configured worker limit without breaking application startup."""
    if (
        isinstance(default, bool)
        or not isinstance(default, int)
        or isinstance(maximum, bool)
        or not isinstance(maximum, int)
        or default < 1
        or maximum < default
    ):
        raise ValueError("default and maximum must be positive ordered integers")
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = int(raw_value.strip())
    except ValueError:
        logger.warning(
            "FORGE_MAX_CONCURRENT_TASKS must be an integer; using default %d",
            default,
        )
        return default
    if value < 1:
        logger.warning(
            "FORGE_MAX_CONCURRENT_TASKS must be positive; using default %d",
            default,
        )
        return default
    if value > maximum:
        logger.warning(
            "FORGE_MAX_CONCURRENT_TASKS exceeds safe maximum; clamping to %d",
            maximum,
        )
        return maximum
    return value



def get_state_store() -> StateStore:
    return StateStore(db_manager)


# Background execution registry. Keyed by task_id so a duplicate submission
# cannot start two concurrent loops for the same task.
# Bounded cache of task_id -> project category. detect_project_type() scans the
# goal against a keyword table and is pure, so memoising it is safe and removes
# the dominant per-request cost of GET /api/tasks.
_project_type_cache: dict[str, str] = {}
_PROJECT_TYPE_CACHE_MAX = 2048

_running_tasks: dict[str, asyncio.Task] = {}
_execution_slot_holders: set[str] = set()
_running_tasks_guard = asyncio.Lock()
# This is an observed local runner condition, never a durable completion proof.
_post_verification_pending: set[str] = set()
_post_verification_uncertain: set[str] = set()
_POST_VERIFICATION_UNCERTAIN_MAX = 2048
_post_verification_uncertainty_saturated = False


def _mark_post_verification_uncertain(task_id: str) -> None:
    global _post_verification_uncertainty_saturated
    if len(_post_verification_uncertain) < _POST_VERIFICATION_UNCERTAIN_MAX:
        _post_verification_uncertain.add(task_id)
    else:
        # Never evict an uncertain gate and then certify the stale record.
        _post_verification_uncertainty_saturated = True


class _PostVerificationFailure(RuntimeError):
    """A required post-run gate could not establish a safe delivery."""


# Bound concurrent autonomous pipelines: each can spawn subprocesses and LLM calls.
# Excess submissions wait on this semaphore instead of an unbounded worker pool.
MAX_CONCURRENT_TASKS = _parse_concurrency_limit(
    os.environ.get("FORGE_MAX_CONCURRENT_TASKS")
)
_execution_slots = asyncio.Semaphore(MAX_CONCURRENT_TASKS)


async def _run_task_supervised(
    task_id: str,
    webhook_url: str | None,
    require_sentinel: bool = False,
    memora_goal: str | None = None,
) -> None:
    """Drive a task to a terminal state, reporting progress over the websocket."""
    async with _execution_slots:
        _execution_slot_holders.add(task_id)
        try:
            await _run_task_body(task_id, webhook_url, require_sentinel, memora_goal)
        finally:
            _execution_slot_holders.discard(task_id)


async def _run_task_body(
    task_id: str,
    webhook_url: str | None,
    require_sentinel: bool = False,
    memora_goal: str | None = None,
) -> None:
    store = StateStore(db_manager)
    tracker = ProgressTracker.get_tracker(task_id)
    gated = require_sentinel or memora_goal is not None
    if gated:
        _post_verification_pending.add(task_id)
    try:
        orchestrator = OrchestratorCore(store=store)
        try:
            final = await orchestrator.run_task(task_id)
        except Exception as exc:
            if gated:
                raise _PostVerificationFailure("required execution did not establish delivery") from exc
            raise
        # TASK-FRG-038: the delegate execute_now path used to do its
        # verification re-run, Sentinel gate and Memora writeback inline
        # on the request. They now run here, after run_task's own
        # verify+settle, only when the submitter flagged them — the
        # default background path is unchanged (no second battery run).
        # The flags ride the runner, not the task record: a duplicate
        # submission reuses the live runner and its flags (see
        # _schedule_execution).
        if gated:
            try:
                report = await verification_engine.verify_task(task_id)
                manifest = verification_engine.generate_manifest(task_id, report)
                settled = await orchestrator.apply_final_verdict(task_id, report)
                if settled is None:
                    raise _PostVerificationFailure("required verification settlement unavailable")
                final = settled
                if final.state == TaskState.COMPLETED and manifest.all_passed is not True:
                    raise _PostVerificationFailure("required verification did not pass")

                if require_sentinel and final.state == TaskState.COMPLETED:
                    paths = workspace_manager.get_workspace_paths(task_id)
                    if not paths:
                        raise _PostVerificationFailure("required Sentinel workspace unavailable")
                    scan_report = OutputSecurityScanner(paths.project).scan_all()
                    if (
                        scan_report.blocks_delivery is not False
                        or scan_report.passed is not True
                        or type(scan_report.scanned_files_count) is not int
                        or scan_report.scanned_files_count <= 0
                        or type(scan_report.critical_count) is not int
                        or scan_report.critical_count != 0
                        or type(scan_report.high_count) is not int
                        or scan_report.high_count != 0
                    ):
                        sentinel_error = "required Sentinel gate did not certify delivery"
                        await orchestrator.apply_final_verdict(
                            task_id, report, extra_hard_failure_reasons=[sentinel_error]
                        )
                        # A gate failure is not a delivery, even when the
                        # older build verdict could be reconciled. Preserve
                        # its hard reason through the existing failure write.
                        raise _PostVerificationFailure(sentinel_error)
            except _PostVerificationFailure:
                raise
            except Exception as exc:
                raise _PostVerificationFailure("required post-run verification unavailable") from exc
            if (
                memora_goal is not None
                and manifest.all_passed
                and final.state == TaskState.COMPLETED
            ):
                try:
                    memora = get_memora_client()
                    await memora.a_record_interaction(
                        user_input=f"Engineering build: {memora_goal}",
                        agent_output=f"Successfully synthesized and verified goal in task {task_id}",
                        agent_name="forge",
                        event_type="swe_build_verified",
                        tags=["forge", "verified", "production_pass"],
                        metadata={"task_id": task_id, "stages": manifest.total_stages},
                    )
                    logger.info(f"Recorded verified build experience to Memora for task {task_id}")
                except Exception as mem_err:
                    logger.warning(f"Memora writeback non-fatal warning: {mem_err}")
        if gated:
            _post_verification_uncertain.discard(task_id)
        if tracker:
            await tracker.complete_task(success=final.state == TaskState.COMPLETED)
        # TASK-P22-379: FRG-009 provider stamp for the completion webhook —
        # the event is recorded during run_task, before the COMPLETED
        # transition, so it exists by the time the webhook fires.
        provider_stamp = await get_provider_stamp(store, task_id)
        if webhook_url:
            await webhook_dispatcher.dispatch_event(
                webhook_url=webhook_url,
                task_id=task_id,
                event="task_completed" if final.state == TaskState.COMPLETED else "task_failed",
                data={
                    "state": final.state.value,
                    "error": final.error_message,
                    "provider_stamp": provider_stamp,
                },
            )
    except asyncio.CancelledError:
        if gated:
            _mark_post_verification_uncertain(task_id)
        raise
    except _PostVerificationFailure as exc:
        failure = POST_VERIFICATION_BLOCK_PREFIX + str(exc)
        logger.warning("Required post-verification incomplete for task %s", task_id)
        recorded = False
        try:
            failed = await store.update_task_state(task_id, TaskState.FAILED, error_message=failure)
            recorded = failed is not None and failed.state == TaskState.FAILED and failed.error_message == failure
        except Exception:
            pass
        if recorded:
            _post_verification_uncertain.discard(task_id)
        else:
            _mark_post_verification_uncertain(task_id)
        if tracker:
            try:
                await tracker.complete_task(success=False, error=failure)
            except Exception:
                pass
        if webhook_url:
            try:
                await webhook_dispatcher.dispatch_event(
                    webhook_url=webhook_url, task_id=task_id, event="task_failed",
                    data={"state": "FAILED" if recorded else "UNVERIFIED", "error": failure,
                          "delivery_verified": False, "settlement_recorded": recorded},
                )
            except Exception:
                pass
    except Exception as exc:
        logger.error(f"Background execution failed for task {task_id}: {exc}", exc_info=True)
        try:
            await store.update_task_state(task_id, TaskState.FAILED, error_message=str(exc))
        except Exception:
            pass
        if webhook_url:
            try:
                await webhook_dispatcher.dispatch_event(
                    webhook_url=webhook_url,
                    task_id=task_id,
                    event="task_failed",
                    data={"error": str(exc)},
                )
            except Exception:
                pass
    finally:
        _post_verification_pending.discard(task_id)
        async with _running_tasks_guard:
            _running_tasks.pop(task_id, None)


def get_execution_evidence(task_id: str) -> dict[str, Any]:
    """Observe only this process's runner registry and explicit semaphore ownership."""
    task = _running_tasks.get(task_id)
    state = "unverified"
    if task is not None and not task.done():
        state = "executing" if task_id in _execution_slot_holders else "queued"
    return {
        "state": state,
        "source": "process_local_execution_registry",
        "observed_at": datetime.now(UTC).isoformat(),
        "worker_progress_verified": False,
        "post_verification": (
            "pending" if task_id in _post_verification_pending
            else "uncertain" if task_id in _post_verification_uncertain or _post_verification_uncertainty_saturated
            else "not_observed"
        ),
    }


@tasks_router.get("/queue", summary="Background Execution Queue Status")
async def execution_queue_status() -> dict[str, Any]:
    """Report observed local slot owners and queued runners without claiming progress."""
    running: list[str] = []
    waiting: list[str] = []
    for tid in list(_running_tasks):
        state = get_execution_evidence(tid)["state"]
        if state == "executing":
            running.append(tid)
        elif state == "queued":
            waiting.append(tid)
    return {
        "max_concurrent": MAX_CONCURRENT_TASKS,
        "running": sorted(running),
        "waiting": sorted(waiting),
        "running_count": len(running),
        "waiting_count": len(waiting),
        "evidence_source": "process_local_execution_registry",
        "observed_at": datetime.now(UTC).isoformat(),
        "worker_progress_verified": False,
    }


def _schedule_execution(
    task_id: str,
    webhook_url: str | None = None,
    require_sentinel: bool = False,
    memora_goal: str | None = None,
) -> None:
    """Start (or reuse) the background execution loop for a task.

    TASK-FRG-038: the post-completion flags (Sentinel gate, Memora
    writeback) ride the runner. A duplicate submission reuses the live
    runner and its flags; the second caller's flags are dropped.
    """
    existing = _running_tasks.get(task_id)
    if existing is not None and not existing.done():
        logger.info(f"Task {task_id} is already executing; not starting a second loop")
        return
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        logger.warning(f"No running event loop; task {task_id} will not execute")
        return
    runner = loop.create_task(
        _run_task_supervised(task_id, webhook_url, require_sentinel, memora_goal)
    )
    _running_tasks[task_id] = runner
    if require_sentinel or memora_goal is not None:
        _post_verification_pending.add(task_id)

    def _cleanup(completed: asyncio.Task) -> None:
        # Includes cancellation while waiting for a slot, i.e. before the body.
        if _running_tasks.get(task_id) is completed:
            _running_tasks.pop(task_id, None)
            _post_verification_pending.discard(task_id)

    runner.add_done_callback(_cleanup)


async def reconcile_stale_tasks(ttl_hours: float | None = None) -> int:
    """Expire tasks parked in PENDING/READY that nothing will ever run.

    TASK-REL-011: the delegate intake path used to accept tasks without
    scheduling execution, so they sat in READY forever — production held 141
    of them, all counted as "active" work. A task in PENDING/READY older
    than the TTL with no live runner in ``_running_tasks`` can never
    execute: background runners are in-process and die with the service,
    and every legitimate submission registers its runner at intake. Such
    tasks are transitioned to CANCELLED through the lifecycle machine
    (which writes the audit event); records are never deleted. Anything
    still relevant is re-filed by its caller — FRIDAY's reflex broker
    re-detects faults that persist.
    """
    if ttl_hours is None:
        try:
            ttl_hours = float(os.environ.get("FORGE_STALE_TASK_TTL_HOURS", "24"))
        except (TypeError, ValueError):
            ttl_hours = 24.0
    store = get_state_store()
    lifecycle = TaskStateMachine(store)
    cutoff = datetime.now(UTC) - timedelta(hours=ttl_hours)
    expired = 0
    for state in (TaskState.PENDING, TaskState.READY):
        try:
            tasks = await store.list_tasks(state=state, limit=1000)
        except Exception as exc:
            logger.warning(f"reconcile_stale_tasks: list_tasks({state.value}) failed: {exc}")
            continue
        for task in tasks:
            if task.id in _running_tasks or task.created_at is None:
                continue
            # TASK-REL-019: a plan_only task resting in READY is a delivered
            # plan, not a zombie — it is *supposed* to have no runner. The
            # reconciler must never expire it to CANCELLED; that would
            # falsify a completed planning record.
            task_mode = str(getattr(getattr(task, "mode", None), "value", getattr(task, "mode", "")) or "")
            if task_mode == TaskMode.PLAN_ONLY.value:
                continue
            if _as_utc(task.created_at) >= cutoff:
                continue
            try:
                await lifecycle.transition(
                    task_id=task.id,
                    to_state=TaskState.CANCELLED,
                    reason=(
                        f"Expired by reconciliation: parked in {state.value} for over "
                        f"{ttl_hours:g}h with no scheduled execution (TASK-REL-011)."
                    ),
                )
                expired += 1
            except Exception as exc:
                logger.warning(f"reconcile_stale_tasks: could not expire {task.id}: {exc}")
    if expired:
        logger.info(f"reconcile_stale_tasks: expired {expired} stale task(s) to CANCELLED")
    return expired


def get_task_lifecycle(store: StateStore = Depends(get_state_store)) -> TaskStateMachine:
    return TaskStateMachine(store)


def get_orchestrator(store: StateStore = Depends(get_state_store)) -> OrchestratorCore:
    return OrchestratorCore(store=store)


@tasks_router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit Engineering Task",
)
async def create_task(
    request: TaskCreateRequest,
    orchestrator: OrchestratorCore = Depends(get_orchestrator),
    store: StateStore = Depends(get_state_store),
) -> TaskResponse:
    """Intake, analyze, and provision a new autonomous engineering task."""
    metadata = {}
    if request.task_metadata:
        metadata = request.task_metadata.model_dump(mode="json")
    else:
        metadata = {"priority": "normal", "tags": [], "archived": False}

    if request.webhook_url and "webhook_url" not in metadata:
        metadata["webhook_url"] = request.webhook_url

    task, _ = await orchestrator.intake_and_plan(
        goal=request.goal,
        requirements=request.requirements,
        mode=request.mode,
        repo_url=request.repo_url,
        local_path=request.local_path,
        max_budget=request.max_budget,
    )

    # Attach task metadata
    task.metadata.update(metadata)
    await store.save_task(task)

    # Initialize progress tracker for task
    ptype = detect_project_type(task.goal, task.requirements).category.value
    ProgressTracker.get_or_create(task.id, project_type=ptype)

    # Actually run it. This endpoint used to call intake_and_plan() and stop, so
    # every task submitted over HTTP sat in READY forever -- the API was a
    # write-only task board, not an autonomous engine. The execution loop now
    # runs as a supervised background task and the endpoint returns immediately.
    # TASK-REL-019 exception: a plan_only submission is a request for the
    # plan itself — intake already produced it, and scheduling the runner
    # would execute work the caller explicitly did not ask for. (verify_only
    # still schedules: the runner's verify-only path runs just the battery.)
    plan_only = request.mode == TaskMode.PLAN_ONLY
    if not plan_only:
        _schedule_execution(task.id, task.metadata.get("webhook_url"))

    # Optional webhook dispatch (a plan_only task never starts, so it must
    # not emit a task_started event either)
    webhook_url = task.metadata.get("webhook_url")
    if webhook_url and not plan_only:
        await webhook_dispatcher.dispatch_event(
            webhook_url=webhook_url,
            task_id=task.id,
            event="task_started",
            data={"goal": task.goal, "state": task.state.value, "metadata": task.metadata},
        )

    # Broadcast task creation via WebSocket
    await ws_manager.broadcast_global(
        {
            "event": "task.created",
            "task_id": task.id,
            "goal": task.goal,
            "state": task.state.value,
            "metadata": task.metadata,
        }
    )

    return TaskResponse(
        id=task.id,
        goal=task.goal,
        requirements=task.requirements,
        mode=task.mode,
        workspace_path=task.workspace_path,
        max_budget=task.max_budget,
        budget_consumed=task.budget_consumed,
        state=task.state,
        progress_percentage=task.progress_percentage,
        error_message=task.error_message,
        metadata=task.metadata,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@tasks_router.get("", response_model=list[TaskSummaryResponse], summary="List Tasks")
async def list_tasks(
    status: TaskState | None = Query(default=None, description="Filter by lifecycle state"),
    limit: int = Query(default=50, ge=1, le=500, description="Max tasks to return"),
    since_timestamp: datetime | None = Query(
        default=None, description="Filter tasks updated after timestamp"
    ),
    include_archived: bool = Query(default=False, description="Include soft-archived tasks"),
    store: StateStore = Depends(get_state_store),
) -> list[TaskSummaryResponse]:
    """Retrieve summarized list of engineering tasks with optional status and time filtering."""
    # The store-level LIMIT must not pre-empt the caller's filters. Fetching
    # exactly `limit` rows and then dropping archived / stale ones returned
    # fewer results (often none) even when matches existed further down the
    # ordering. Fetch a bounded superset, filter, then truncate to `limit`.
    #
    # The superset is only widened when a post-LIMIT filter is actually active:
    # widening unconditionally made GET /api/tasks?limit=10 scan 500 rows and run
    # project-type detection on every one (measured p50 255ms under sustained
    # load, p99 3.0s).
    needs_superset = since_timestamp is not None or not include_archived
    fetch_limit = min(max(limit * 5, limit + 50), 2000) if needs_superset else limit
    tasks = await store.list_tasks(state=status, limit=fetch_limit, since_timestamp=since_timestamp)
    summaries: list[TaskSummaryResponse] = []

    for t in tasks:
        is_archived = t.metadata.get("archived", False)
        if not include_archived and is_archived:
            continue

        if since_timestamp and t.updated_at and t.updated_at < since_timestamp:
            continue

        if len(summaries) >= limit:
            break

        # Project type is derived from the goal text, which never changes for a
        # given task. Recomputing it on every list call made each request O(rows
        # x keyword scan) and serialized on the event loop: 10 concurrent readers
        # on one worker measured 398ms p50 / 562ms p99 for limit=10. Cache by
        # task id and fall back to the persisted value when available.
        ptype = _project_type_cache.get(t.id)
        if ptype is None:
            ptype = t.metadata.get("project_type")
        if ptype is None:
            ptype = detect_project_type(t.goal, t.requirements).category.value
            if len(_project_type_cache) >= _PROJECT_TYPE_CACHE_MAX:
                _project_type_cache.clear()
            _project_type_cache[t.id] = ptype
        priority = t.metadata.get("priority", "normal")

        summaries.append(
            TaskSummaryResponse(
                id=t.id,
                goal=t.goal,
                state=t.state,
                progress_percentage=t.progress_percentage,
                project_type=ptype,
                priority=priority,
                created_at=t.created_at,
                updated_at=t.updated_at,
                archived=is_archived,
            )
        )

    # TASK-P22-401 (slice 2): FRG-009 provider stamp on the list view too.
    # The stamp only exists once a task completes (the orchestrator records
    # task.provider_degraded before the COMPLETED transition), so stamp
    # reads run only for COMPLETED summaries, concurrently, over the final
    # truncated list — never over the widened fetch superset. A stamp read
    # never raises (degrades to None), so listing cannot break.
    completed = [s for s in summaries if s.state == TaskState.COMPLETED]
    if completed:
        stamps = await asyncio.gather(
            *(get_provider_stamp(store, s.id) for s in completed)
        )
        for summary, stamp in zip(completed, stamps):
            summary.provider_stamp = stamp

    return summaries


def require_stored_summary_auth(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> None:
    """Require the existing Forge service key, even when generic API auth is off."""
    from app.config.production import production_settings

    expected = production_settings.forge_api_key or ""
    if (len(expected) < 32 or not expected.isascii() or expected.strip() != expected
            or expected.lower() in {"forge_api", "change-me", "changeme", "password", "secret"}
            or expected == production_settings.friday_api_key):
        raise HTTPException(status_code=503, detail="Stored task summary credential unavailable.")
    supplied = x_api_key
    if not supplied and authorization and authorization.lower().startswith("bearer "):
        supplied = authorization[7:].strip()
    if not supplied:
        raise HTTPException(status_code=401, detail="Forge service key required.")
    if not hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8")):
        raise HTTPException(status_code=403, detail="Invalid Forge service key.")


@tasks_router.get("/stored-summary", summary="Read bounded stored task metadata only")
async def list_stored_task_summary(
    limit: int = Query(default=5, ge=1, le=5),
    _: None = Depends(require_stored_summary_auth),
    store: StateStore = Depends(get_state_store),
) -> dict[str, Any]:
    """No goals, progress, provider labels, task actions, or live worker claims."""
    fetch_limit = max(limit * 5, limit + 50)
    try:
        tasks = await store.list_tasks(state=None, limit=fetch_limit, since_timestamp=None)
    except Exception:
        raise HTTPException(status_code=503, detail="Stored task summary unavailable.") from None
    if not isinstance(tasks, (list, tuple)) or len(tasks) > fetch_limit:
        raise HTTPException(status_code=503, detail="Stored task summary unavailable.")
    now = datetime.now(UTC)
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for task in tasks:
        if not isinstance(task.metadata, dict):
            raise HTTPException(status_code=503, detail="Stored task summary unavailable.")
        if task.metadata.get("archived", False) is not False:
            continue
        if len(rows) >= limit:
            break
        if (not isinstance(task.id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", task.id)
                or task.id.lower().startswith(("sk-", "ghp_", "github_pat_"))
                or task.id in seen or not isinstance(task.state, TaskState)):
            raise HTTPException(status_code=503, detail="Stored task summary unavailable.")
        seen.add(task.id)
        observed = task.updated_at
        valid_time = (isinstance(observed, datetime) and observed.tzinfo is not None
                      and observed.utcoffset() is not None and observed <= now)
        timestamp = observed.astimezone(UTC).isoformat() if valid_time else None
        degradation = "not_applicable"
        if task.state == TaskState.COMPLETED:
            stamp = await get_provider_stamp(store, task.id)
            if isinstance(stamp, dict) and stamp.get("generation_degraded") is True:
                degradation = "recorded"
            elif stamp is None:
                degradation = "not_recorded"
            else:
                degradation = "unavailable"
        rows.append({"id": task.id, "state": task.state.value, "archived": False,
                     "updated_at": timestamp, "timestamp_status": "recorded" if valid_time else "unverified",
                     "provider_degradation_status": degradation})
    return {"evidence_scope": "bounded_stored_task_lifecycle", "source": "stored_task_records",
            "observed_at": now.isoformat(), "limit": limit, "complete_inventory": False,
            "live_execution_verified": False, "records": rows}


@tasks_router.get("/{task_id}", response_model=TaskDetailResponse, summary="Get Task Details & ETA")
async def get_task(
    task_id: str,
    store: StateStore = Depends(get_state_store),
) -> TaskDetailResponse:
    """Retrieve fine-grained task status, current DAG stage, and dynamic ETA estimation."""
    task = await store.get_task(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Task '{task_id}' not found."
        )

    paths = workspace_manager.get_workspace_paths(task_id)
    workspace_dirs = {}
    if paths:
        workspace_dirs = {
            "root": str(paths.root),
            "project": str(paths.project),
            "artifacts": str(paths.artifacts),
            "logs": str(paths.logs),
            "state": str(paths.state),
            "cache": str(paths.cache),
        }

    # A lingering tracker after a worker restart does not prove live progress.
    execution_evidence = get_execution_evidence(task_id)
    tracker = ProgressTracker.get_tracker(task_id) if execution_evidence["state"] == "executing" else None
    current_stage = None
    est_remaining = None
    est_completion = None
    if tracker:
        snapshot = tracker.get_snapshot()
        current_stage = snapshot.current_stage.value
        est_remaining = snapshot.estimated_remaining_seconds
        est_completion = snapshot.estimated_completion_at

    # Check fallback stub flag or provenance
    provenance_summary = task.metadata.get("provenance_summary")
    if not provenance_summary and paths and (paths.state / "FALLBACK_STUB.json").exists():
        provenance_summary = "Fallback Stub Generation Detected"

    checkpoints = await store.list_checkpoints(task_id)
    # list_checkpoints orders by step_number ASC, so the LAST entry is the most
    # recent checkpoint. Indexing [0] here reported step 1 forever.
    latest_cp = checkpoints[-1].id if checkpoints else None

    # TASK-P22-379: FRG-009 provider stamp — which provider generated the
    # build (mock/degraded disclosure) — surfaced on the detail read; None
    # for a clean build.
    provider_stamp = await get_provider_stamp(store, task.id)

    return TaskDetailResponse(
        id=task.id,
        goal=task.goal,
        requirements=task.requirements,
        mode=task.mode,
        workspace_path=task.workspace_path,
        max_budget=task.max_budget,
        budget_consumed=task.budget_consumed,
        state=task.state,
        progress_percentage=task.progress_percentage,
        error_message=task.error_message,
        metadata=task.metadata,
        workspace_dirs=workspace_dirs,
        current_stage=current_stage,
        estimated_remaining_seconds=est_remaining,
        estimated_completion_at=est_completion,
        provenance_summary=provenance_summary,
        provider_stamp=provider_stamp,
        execution_evidence=execution_evidence,
        latest_checkpoint_id=latest_cp,
        checkpoints_count=len(checkpoints),
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@tasks_router.get(
    "/{task_id}/logs", response_model=TaskLogsResponse, summary="Get Structured Execution Logs"
)
async def get_task_logs(
    task_id: str,
    level: str | None = Query(
        default=None, description="Filter log level (DEBUG, INFO, WARNING, ERROR)"
    ),
    tail_lines: int = Query(default=100, ge=1, le=1000, description="Number of recent log lines"),
    since_timestamp: str | None = Query(
        default=None, description="Filter log lines since ISO timestamp"
    ),
    store: StateStore = Depends(get_state_store),
) -> TaskLogsResponse:
    """Retrieve structured execution and build logs from task sandbox."""
    paths = workspace_manager.get_workspace_paths(task_id)
    if not paths or not paths.logs.exists():
        return TaskLogsResponse(task_id=task_id, total_lines=0, logs=[])

    # `since_timestamp` used to be accepted and then ignored entirely.
    parsed_since = None
    if since_timestamp:
        try:
            parsed_since = datetime.fromisoformat(since_timestamp.replace("Z", "+00:00"))
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid since_timestamp '{since_timestamp}'; expected ISO-8601.",
            )

    log_files = list(paths.logs.glob("*.log"))
    entries: list[LogEntry] = []

    for lf in log_files:
        try:
            lines = lf.read_text(encoding="utf-8", errors="ignore").splitlines()
            for line in lines:
                if not line.strip():
                    continue

                # Infer log level
                entry_level = "INFO"
                if "DEBUG" in line.upper():
                    entry_level = "DEBUG"
                elif "WARNING" in line.upper() or "WARN" in line.upper():
                    entry_level = "WARNING"
                elif (
                    "ERROR" in line.upper() or "FAIL" in line.upper() or "EXCEPTION" in line.upper()
                ):
                    entry_level = "ERROR"

                if level and entry_level != level.upper():
                    continue

                # Only apply the timestamp filter when the line actually carries a
                # parseable timestamp; lines without one are kept (they cannot be
                # proven stale) but reported as timestamp=None.
                entry_ts = None
                head = line[:64]
                for fmt in ("%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z",
                            "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
                    try:
                        entry_ts = datetime.strptime(head[: len(fmt) + 12], fmt)
                        break
                    except ValueError:
                        continue
                if entry_ts is None:
                    try:
                        entry_ts = datetime.fromisoformat(head.split(" ")[0].rstrip(","))
                    except ValueError:
                        entry_ts = None

                if (
                    parsed_since is not None
                    and entry_ts is not None
                    and _as_utc(entry_ts) < _as_utc(parsed_since)
                ):
                    continue

                entries.append(
                    LogEntry(
                        timestamp=entry_ts.isoformat() if entry_ts is not None else None,
                        level=entry_level,
                        message=line,
                    )
                )
        except Exception:
            pass

    selected = entries[-tail_lines:] if len(entries) > tail_lines else entries
    return TaskLogsResponse(
        task_id=task_id,
        total_lines=len(entries),
        logs=selected,
    )


@tasks_router.get(
    "/{task_id}/inspect", response_model=TaskInspectResponse, summary="Deep Task Inspection"
)
async def inspect_task(
    task_id: str,
    store: StateStore = Depends(get_state_store),
) -> TaskInspectResponse:
    """Perform deep inspection of files, verification breakdown, dependencies, and artifacts."""
    task = await store.get_task(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Task '{task_id}' not found."
        )

    paths = workspace_manager.get_workspace_paths(task_id)
    files_created: list[FileInspection] = []
    artifacts_list: list[str] = []
    dependencies: list[str] = []
    verification_summary = {}

    if paths:
        # Inspect created project files
        if paths.project.exists():
            for f in paths.project.glob("**/*"):
                if f.is_file():
                    try:
                        content = f.read_text(encoding="utf-8", errors="ignore")
                        lines = len(content.splitlines())
                        files_created.append(
                            FileInspection(
                                path=str(f.relative_to(paths.project)),
                                size_bytes=f.stat().st_size,
                                lines_count=lines,
                            )
                        )
                    except Exception:
                        pass

            # Detect dependencies
            dep_mgr = DependencyManager()
            dependencies = sorted(list(dep_mgr.detect_workspace_dependencies(paths.project)))

        # Inspect artifacts
        if paths.artifacts.exists():
            for art in paths.artifacts.glob("*"):
                if art.is_file():
                    artifacts_list.append(art.name)

        # Inspect verification reports
        report_file = paths.artifacts / "completion_report.json"
        if report_file.exists():
            try:
                data = json.loads(report_file.read_text(encoding="utf-8"))
                verification_summary = data.get("verification_summary", {})
            except Exception:
                pass

    provenance = task.metadata.get("provenance", {})

    return TaskInspectResponse(
        task_id=task.id,
        goal=task.goal,
        state=task.state,
        files_created=files_created,
        verification_summary=verification_summary,
        dependencies=dependencies,
        artifacts=artifacts_list,
        provenance=provenance,
    )


@tasks_router.get(
    "/{task_id}/artifacts",
    response_model=list[ArtifactResponse],
    summary="List Downloadable Artifacts",
)
async def list_task_artifacts(
    task_id: str,
    store: StateStore = Depends(get_state_store),
) -> list[ArtifactResponse]:
    """List all available delivery and verification artifacts for a task."""
    paths = workspace_manager.get_workspace_paths(task_id)
    if not paths or not paths.artifacts.exists():
        return []

    results = []
    for art in paths.artifacts.glob("*"):
        if art.is_file():
            mime, _ = mimetypes.guess_type(art.name)
            results.append(
                ArtifactResponse(
                    id=art.stem,
                    task_id=task_id,
                    name=art.name,
                    path=str(art),
                    file_type=mime or "application/octet-stream",
                    size_bytes=art.stat().st_size,
                    created_at=datetime.fromtimestamp(art.stat().st_ctime),
                )
            )

    return results


@tasks_router.get("/{task_id}/artifacts/{filename}", summary="Download Artifact File")
async def download_task_artifact(
    task_id: str,
    filename: str,
):
    """Download a specific artifact file (e.g. completion report, screenshot)."""
    paths = workspace_manager.get_workspace_paths(task_id)
    if not paths or not paths.artifacts.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Artifacts directory not found."
        )

    # Defense in depth: the artifact must resolve to a file that is strictly
    # contained in this task's artifacts directory. Without this check a
    # traversal filename (e.g. "../../pyproject.toml") escapes the sandbox and
    # streams an arbitrary host file to the caller.
    artifacts_root = canonical_path(paths.artifacts)
    artifact_file = canonical_path(artifacts_root / filename)
    try:
        artifact_file.relative_to(artifacts_root)
    except ValueError as exc:
        logger.warning(
            f"Blocked artifact path traversal attempt for task '{task_id}': '{filename}'"
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artifact '{filename}' not found.",
        ) from exc

    if not artifact_file.exists() or not artifact_file.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Artifact '{filename}' not found."
        )

    mime, _ = mimetypes.guess_type(filename)
    return FileResponse(
        path=str(artifact_file),
        filename=filename,
        media_type=mime or "application/octet-stream",
    )


# TASK-FRG-031: live preview of generated web output.
#
# Forge verifies generated static output with checkers but, before this
# route, never served a generated site for the owner to look at before
# delivery (Forge/docs/IG_EVALUATION_NOTES.md section 5, source
# DXMg0D9jD3Y). The preview serves the task workspace's project/
# directory read-only and always reads the latest bytes on disk, so it
# tracks the build loop live. It serves exactly the tree the checkers
# verified; the X-Forge-Verification-Report header states whether a
# verification report exists for the task, so a preview of unverified
# output is never mistaken for verified output.
_PREVIEW_INDEX_CANDIDATES = ("index.html", "index.htm")


def _preview_verification_state(paths) -> str:
    """Return "present" when the task has a verification report on disk."""
    report = paths.artifacts / "verification_report.json"
    return "present" if report.is_file() else "absent"


def _serve_preview_file(task_id: str, paths, relative_path: str) -> FileResponse:
    """Serve one file from the task's project dir, traversal-guarded."""
    project_root = canonical_path(paths.project)
    target = canonical_path(project_root / relative_path)
    try:
        target.relative_to(project_root)
    except ValueError as exc:
        logger.warning(
            f"Blocked preview path traversal attempt for task '{task_id}': "
            f"'{relative_path}'"
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Preview file '{relative_path}' not found.",
        ) from exc

    if not target.exists() or not target.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Preview file '{relative_path}' not found.",
        )

    mime, _ = mimetypes.guess_type(target.name)
    response = FileResponse(
        path=str(target),
        media_type=mime or "application/octet-stream",
    )
    response.headers["X-Forge-Verification-Report"] = _preview_verification_state(paths)
    # Live preview: never let a browser or proxy cache a stale build.
    response.headers["Cache-Control"] = "no-store"
    return response


@tasks_router.get(
    "/{task_id}/preview", summary="Live Preview of Generated Web Output"
)
async def preview_task_output(task_id: str):
    """Serve the entry page of the task's generated web output, live.

    Returns project/index.html (or index.htm) from the task workspace.
    The dashboard can frame this URL; asset requests resolve against
    the sibling /preview/{path} route below.
    """
    paths = workspace_manager.get_workspace_paths(task_id)
    if not paths or not paths.project.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task workspace not found.",
        )
    for candidate in _PREVIEW_INDEX_CANDIDATES:
        if (paths.project / candidate).is_file():
            return _serve_preview_file(task_id, paths, candidate)
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="No web output (index.html) in this task's project directory.",
    )


@tasks_router.get(
    "/{task_id}/preview/{preview_path:path}", summary="Live Preview Asset"
)
async def preview_task_asset(task_id: str, preview_path: str):
    """Serve one asset (css/js/image/...) of the generated web output."""
    paths = workspace_manager.get_workspace_paths(task_id)
    if not paths or not paths.project.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task workspace not found.",
        )
    return _serve_preview_file(task_id, paths, preview_path)


async def execute_task_cancellation(
    task_id: str,
    reason: str,
    lifecycle: TaskStateMachine,
    store: StateStore,
) -> TaskActionResponse:
    """Cancel a task and fire every side effect a cancellation should have:
    state transition, progress-tracker close-out, WebSocket broadcast, and
    webhook dispatch.

    This used to live inline inside `tasks_router`'s `/{task_id}/cancel`
    handler, while `app/api/routes.py` registered a second, independent
    `cancel_task` for the exact same logical path -- one that only called
    `lifecycle.cancel()` and skipped the progress tracker, WebSocket
    broadcast, and webhook dispatch entirely. Because FastAPI resolves
    overlapping routes by registration order, `/api/tasks/{id}/cancel` and
    `/api/v1/tasks/{id}/cancel` silently ran *different* handlers: live
    testing confirmed cancelling the same task via the v1 path never
    notified webhooks or WebSocket subscribers, while the non-v1 path did.
    Factoring the real implementation out here and having both routers call
    it removes the possibility of the two paths ever diverging again.
    """
    task = await store.get_task(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Task '{task_id}' not found."
        )

    prev_state = task.state

    try:
        await lifecycle.transition(
            task_id=task_id,
            to_state=TaskState.CANCELLED,
            reason=reason,
        )

        # Notify progress tracker and WebSockets
        tracker = ProgressTracker.get_tracker(task_id)
        if tracker:
            await tracker.complete_task(success=False, error=reason)

        await ws_manager.broadcast_to_task(
            task_id,
            {
                "event": "task.cancelled",
                "task_id": task_id,
                "previous_state": prev_state.value,
                "current_state": TaskState.CANCELLED.value,
                "reason": reason,
            },
        )
        await ws_manager.broadcast_global(
            {
                "event": "task.cancelled",
                "task_id": task_id,
                "reason": reason,
            }
        )

        webhook_url = task.metadata.get("webhook_url")
        if webhook_url:
            await webhook_dispatcher.dispatch_event(
                webhook_url=webhook_url,
                task_id=task_id,
                event="task_failed" if reason else "task_completed",
                data={"status": "CANCELLED", "reason": reason},
            )

        return TaskActionResponse(
            task_id=task_id,
            previous_state=prev_state,
            current_state=TaskState.CANCELLED,
            message=f"Task cancelled successfully: {reason}",
            checkpoint_id=None,
        )
    except InvalidStateTransitionError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@tasks_router.post(
    "/{task_id}/cancel", response_model=TaskActionResponse, summary="Cancel Running Task"
)
async def cancel_task(
    task_id: str,
    request: TaskActionRequest | None = None,
    lifecycle: TaskStateMachine = Depends(get_task_lifecycle),
    store: StateStore = Depends(get_state_store),
) -> TaskActionResponse:
    """Gracefully cancel a running task and cleanup background resources."""
    reason = (request.reason if request and request.reason else "Cancelled via FRIDAY management API")
    return await execute_task_cancellation(task_id, reason, lifecycle, store)


@tasks_router.delete("/{task_id}", summary="Archive Task (Soft Delete)")
async def archive_task(
    task_id: str,
    store: StateStore = Depends(get_state_store),
):
    """Soft-archive a task while preserving all sandbox files on disk."""
    task = await store.get_task(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Task '{task_id}' not found."
        )

    task.metadata["archived"] = True
    task.metadata["archived_at"] = datetime.now(UTC).isoformat()
    await store.save_task(task)

    logger.info(f"Task '{task_id}' archived successfully.")
    return {
        "status": "success",
        "task_id": task_id,
        "archived": True,
        "message": f"Task '{task_id}' has been archived and removed from active task listings.",
    }
