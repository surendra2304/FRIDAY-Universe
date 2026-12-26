"""Review-only detached-task provenance. Process-local, incomplete coverage.

No operator endpoint, no admission change, no automatic restart authorization.
This observes specified existing detached call sites, not arbitrary tasks, other
processes, external queues or external side effects.
"""
from __future__ import annotations

import asyncio
import logging
import threading
from dataclasses import dataclass
from enum import Enum
from typing import Any, Coroutine, TypeVar

T = TypeVar("T")
logger = logging.getLogger(__name__)


class DetachedWorkKind(str, Enum):
    ORCHESTRATOR_TASK_SAVE = "orchestrator_task_save"
    DEBATE_RUN_SAVE = "debate_run_save"
    DEBATE_MESSAGE_SAVE = "debate_message_save"
    STARTUP_PROVIDER_PREWARM = "startup_provider_prewarm"


@dataclass(frozen=True)
class OriginSnapshot:
    started: int
    retained_active: int
    overflow_active: int
    completed: int
    cancelled: int
    failed: int
    overflow_started: int


@dataclass(frozen=True)
class DetachedWorkSnapshot:
    known_origins: dict[str, OriginSnapshot]
    retention_limit: int
    retained_active: int
    overflow_active: int
    overflow_seen: bool
    background_coverage: str = "partial_known_origins_only"
    restart_authorized: bool = False


class DetachedWorkTracker:
    """Retain at most a fixed number of task handles; fixed-size origin counters.

    Scheduling semantics stay the same, even on overflow: work is still
    scheduled instead of being rejected, queued, awaited or cancelled by the
    tracker. Overflow tasks get completion callbacks but are not retained by
    this tracker; their coverage is strictly weaker and overflow is permanently
    visible for the lifetime of the tracker. Neither zero counters nor absence
    of overflow can prove all background work has finished.
    """

    def __init__(self, retention_limit: int = 1024) -> None:
        if isinstance(retention_limit, bool) or not isinstance(retention_limit, int) or retention_limit < 1:
            raise ValueError("retention_limit must be a positive integer")
        self._limit = retention_limit
        self._lock = threading.Lock()
        self._retained: set[asyncio.Task[Any]] = set()
        self._stats = {
            kind: dict(started=0, retained_active=0, overflow_active=0,
                       completed=0, cancelled=0, failed=0, overflow_started=0)
            for kind in DetachedWorkKind
        }

    def spawn(self, coroutine: Coroutine[Any, Any, T], *, kind: DetachedWorkKind) -> asyncio.Task[T]:
        if not isinstance(kind, DetachedWorkKind):
            raise ValueError("unknown detached work origin")
        task = asyncio.create_task(coroutine)
        with self._lock:
            stats = self._stats[kind]
            stats["started"] += 1
            retained = len(self._retained) < self._limit
            if retained:
                self._retained.add(task)
                stats["retained_active"] += 1
            else:
                stats["overflow_active"] += 1
                stats["overflow_started"] += 1
        task.add_done_callback(lambda done: self._finished(done, kind, retained))
        return task

    def _finished(self, task: asyncio.Task[Any], kind: DetachedWorkKind, retained: bool) -> None:
        if task.cancelled():
            outcome = "cancelled"
        else:
            outcome = "failed" if task.exception() is not None else "completed"
        with self._lock:
            stats = self._stats[kind]
            if retained:
                self._retained.discard(task)
                stats["retained_active"] -= 1
            else:
                stats["overflow_active"] -= 1
            stats[outcome] += 1
        if outcome == "failed":
            # Retrieve the exception and report the stable category only. No
            # arbitrary exception text, record IDs, query text or result data.
            logger.warning("Detached work failed: origin=%s", kind.value)

    def snapshot(self) -> DetachedWorkSnapshot:
        with self._lock:
            origins = {kind.value: OriginSnapshot(**stats) for kind, stats in self._stats.items()}
            return DetachedWorkSnapshot(
                known_origins=origins,
                retention_limit=self._limit,
                retained_active=len(self._retained),
                overflow_active=sum(s.overflow_active for s in origins.values()),
                overflow_seen=any(s.overflow_started for s in origins.values()),
            )


detached_work = DetachedWorkTracker()
