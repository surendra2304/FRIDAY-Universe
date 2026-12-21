"""Stage 2 exit proof: durable, idempotent FRIDAY supervisor tasks.

Accepted tasks are written to a file under FRIDAY's runtime data directory
before they are acknowledged. A file lock protects every claim, so overlapping
poller loops or processes cannot execute the same task twice. A task claimed
by a process that dies before completion is preserved as interrupted/failed,
never silently re-run, because re-running could duplicate side effects.

No outside channel is used. Handlers are small local safe operations only.
"""

from __future__ import annotations

import fcntl
import json
import os
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

DEFAULT_LEASE_SECONDS = 60
DEFAULT_TASK_TYPE = "stage2_probe"


def _utc(value: datetime | None = None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _iso(value: datetime | None = None) -> str:
    return _utc(value).isoformat().replace("+00:00", "Z")


def _parse_iso(value: Any) -> datetime | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return _utc(value)
    if not isinstance(value, str):
        return None
    try:
        return _utc(datetime.fromisoformat(value.strip().replace("Z", "+00:00")))
    except ValueError:
        return None


def default_tasks_path() -> str:
    override = (os.getenv("FRIDAY_SUPERVISOR_TASKS_FILE") or "").strip()
    if override:
        return override
    cwd = os.getcwd()
    if os.path.basename(cwd) == "FRIDAY" or os.path.isdir(os.path.join(cwd, ".data")):
        return os.path.abspath(os.path.join(cwd, ".data", "supervisor", "tasks.json"))
    here = os.path.dirname(__file__)  # FRIDAY/src/friday/proactive
    return os.path.abspath(
        os.path.join(here, "..", "..", "..", ".data", "supervisor", "tasks.json")
    )


class SupervisorTaskStore:
    """Atomic, cross-process file-backed accepted-task queue."""

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path or default_tasks_path()).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock_path = Path(str(self.path) + ".lock")
        self._thread_lock = threading.RLock()

    @contextmanager
    def _locked(self):
        with self._thread_lock:
            with open(self._lock_path, "a+", encoding="utf-8") as lock_file:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
                try:
                    yield
                finally:
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"version": 1, "tasks": []}
        try:
            with open(self.path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except Exception as exc:
            raise RuntimeError(f"supervisor task store unreadable: {self.path.name} ({type(exc).__name__})")
        if not isinstance(data, dict) or not isinstance(data.get("tasks"), list):
            raise RuntimeError(f"supervisor task store has invalid shape: {self.path.name}")
        return data

    def _save(self, data: dict[str, Any]) -> None:
        tmp = f"{self.path}.tmp.{os.getpid()}.{uuid.uuid4().hex[:8]}"
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False, default=str)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, self.path)

    @staticmethod
    def _copy(record: dict[str, Any]) -> dict[str, Any]:
        return json.loads(json.dumps(record, ensure_ascii=False, default=str))

    def accept_task(
        self,
        *,
        task_type: str,
        idempotency_key: str,
        payload: dict[str, Any] | None = None,
        task_id: str | None = None,
        not_before_utc: str | datetime | None = None,
        now: datetime | None = None,
    ) -> tuple[dict[str, Any], bool]:
        """Persist a new accepted task. Return (record, duplicate)."""
        task_type = (task_type or "").strip()
        idempotency_key = (idempotency_key or "").strip()
        if not task_type:
            raise ValueError("task_type is required")
        if not idempotency_key:
            raise ValueError("idempotency_key is required")
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")
        now_dt = _utc(now)
        not_before = _parse_iso(not_before_utc) or now_dt
        with self._locked():
            data = self._load()
            tasks = data["tasks"]
            for existing in tasks:
                if not isinstance(existing, dict):
                    continue
                if existing.get("idempotency_key") == idempotency_key:
                    return self._copy(existing), True
                if task_id and existing.get("task_id") == task_id:
                    raise ValueError(f"task_id already exists with a different idempotency_key: {task_id}")
            tid = (task_id or "").strip() or f"sup_{uuid.uuid4().hex[:12]}"
            record = {
                "task_id": tid,
                "task_type": task_type,
                "idempotency_key": idempotency_key,
                "payload": self._copy(payload),
                "status": "accepted",
                "created_at_utc": _iso(now_dt),
                "not_before_utc": _iso(not_before),
                "updated_at_utc": _iso(now_dt),
                "started_at_utc": None,
                "completed_at_utc": None,
                "attempts": 0,
                "max_attempts": 1,
                "execution_count": 0,
                "claim_id": None,
                "claimed_by": None,
                "claim_expires_at_utc": None,
                "result": None,
                "error": None,
                "executions": [],
                "recoveries": [],
                "requested_task_id": (task_id or "").strip() or None,
            }
            tasks.append(record)
            self._save(data)
            return self._copy(record), False

    def get_task(self, task_id: str) -> dict[str, Any] | None:
        with self._locked():
            for task in self._load()["tasks"]:
                if isinstance(task, dict) and task.get("task_id") == task_id:
                    return self._copy(task)
        return None

    def list_tasks(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._locked():
            tasks = [t for t in self._load()["tasks"] if isinstance(t, dict)]
        tasks.sort(key=lambda t: str(t.get("created_at_utc") or ""), reverse=True)
        return [self._copy(t) for t in tasks[: max(0, int(limit))]]

    def count_tasks(self) -> int:
        with self._locked():
            return len([t for t in self._load()["tasks"] if isinstance(t, dict)])

    def delete_task(self, task_id: str) -> bool:
        with self._locked():
            data = self._load()
            before = len(data["tasks"])
            data["tasks"] = [
                t for t in data["tasks"]
                if not (isinstance(t, dict) and t.get("task_id") == task_id)
            ]
            if len(data["tasks"]) == before:
                return False
            self._save(data)
            return True

    def claim_next(
        self,
        worker_id: str,
        *,
        now: datetime | None = None,
        lease_seconds: int = DEFAULT_LEASE_SECONDS,
    ) -> dict[str, Any] | None:
        """Atomically claim one due accepted task, or return None."""
        now_dt = _utc(now)
        with self._locked():
            data = self._load()
            due: list[dict[str, Any]] = []
            for task in data["tasks"]:
                if not isinstance(task, dict) or task.get("status") != "accepted":
                    continue
                not_before = _parse_iso(task.get("not_before_utc")) or now_dt
                attempts = int(task.get("attempts") or 0)
                max_attempts = int(task.get("max_attempts") or 1)
                if not_before <= now_dt and attempts < max_attempts:
                    due.append(task)
            if not due:
                return None
            due.sort(key=lambda t: (str(t.get("created_at_utc") or ""), str(t.get("task_id") or "")))
            task = due[0]
            claim_id = f"claim_{uuid.uuid4().hex[:12]}"
            task["status"] = "running"
            task["attempts"] = int(task.get("attempts") or 0) + 1
            task["execution_count"] = int(task.get("execution_count") or 0) + 1
            task["claim_id"] = claim_id
            task["claimed_by"] = worker_id
            task["claimed_at_utc"] = _iso(now_dt)
            task["started_at_utc"] = _iso(now_dt)
            task["claim_expires_at_utc"] = _iso(now_dt + timedelta(seconds=int(lease_seconds)))
            task["updated_at_utc"] = _iso(now_dt)
            task.setdefault("executions", []).append(
                {
                    "execution_id": claim_id,
                    "worker_id": worker_id,
                    "status": "running",
                    "started_at_utc": _iso(now_dt),
                    "finished_at_utc": None,
                }
            )
            self._save(data)
            return self._copy(task)

    def _finish_execution(
        self,
        data: dict[str, Any],
        task: dict[str, Any],
        claim_id: str,
        *,
        status: str,
        now: datetime,
        result: Any = None,
        error: str | None = None,
    ) -> None:
        task["status"] = status
        task["completed_at_utc"] = _iso(now)
        task["updated_at_utc"] = _iso(now)
        task["claim_expires_at_utc"] = None
        if status == "completed":
            task["result"] = result
            task["error"] = None
        else:
            task["result"] = None
            task["error"] = error
        for entry in task.get("executions") or []:
            if isinstance(entry, dict) and entry.get("execution_id") == claim_id:
                entry["status"] = status
                entry["finished_at_utc"] = _iso(now)
                if status != "completed":
                    entry["error"] = error

    def complete_task(
        self,
        task_id: str,
        claim_id: str,
        result: Any,
        *,
        now: datetime | None = None,
    ) -> dict[str, Any] | None:
        now_dt = _utc(now)
        with self._locked():
            data = self._load()
            for task in data["tasks"]:
                if not isinstance(task, dict) or task.get("task_id") != task_id:
                    continue
                if task.get("status") != "running" or task.get("claim_id") != claim_id:
                    return None
                self._finish_execution(
                    data, task, claim_id, status="completed", now=now_dt, result=self._copy(result)
                )
                self._save(data)
                return self._copy(task)
        return None

    def fail_task(
        self,
        task_id: str,
        claim_id: str,
        error: str,
        *,
        now: datetime | None = None,
    ) -> dict[str, Any] | None:
        now_dt = _utc(now)
        with self._locked():
            data = self._load()
            for task in data["tasks"]:
                if not isinstance(task, dict) or task.get("task_id") != task_id:
                    continue
                if task.get("status") != "running" or task.get("claim_id") != claim_id:
                    return None
                self._finish_execution(
                    data, task, claim_id, status="failed", now=now_dt, error=str(error)[:500]
                )
                self._save(data)
                return self._copy(task)
        return None

    def recover_on_startup(self, worker_id: str, *, now: datetime | None = None) -> dict[str, Any]:
        """Record restart recovery; preserve accepted tasks and stop duplicate work."""
        now_dt = _utc(now)
        recovered_pending = 0
        interrupted_running = 0
        with self._locked():
            data = self._load()
            changed = False
            for task in data["tasks"]:
                if not isinstance(task, dict):
                    continue
                status = task.get("status")
                if status == "accepted":
                    recovered_pending += 1
                    task.setdefault("recoveries", []).append(
                        {
                            "at_utc": _iso(now_dt),
                            "worker_id": worker_id,
                            "from_status": "accepted",
                            "action": "kept_pending_for_execution_once",
                        }
                    )
                    task["updated_at_utc"] = _iso(now_dt)
                    changed = True
                elif status == "running":
                    interrupted_running += 1
                    error = (
                        "interrupted_by_restart: previous worker did not finish; "
                        "not re-run automatically to avoid duplicate side effects"
                    )
                    claim_id = str(task.get("claim_id") or "")
                    self._finish_execution(
                        data, task, claim_id, status="failed", now=now_dt, error=error
                    )
                    task["interrupted_by_restart"] = True
                    task.setdefault("recoveries", []).append(
                        {
                            "at_utc": _iso(now_dt),
                            "worker_id": worker_id,
                            "from_status": "running",
                            "action": "marked_failed_interrupted_not_rerun",
                        }
                    )
                    changed = True
            if changed:
                self._save(data)
        return {
            "worker_id": worker_id,
            "recovered_at_utc": _iso(now_dt),
            "recovered_pending": recovered_pending,
            "interrupted_running": interrupted_running,
        }

    def process_due_tasks(
        self,
        handlers: dict[str, Callable[[dict[str, Any]], Any]],
        worker_id: str,
        *,
        now: datetime | None = None,
        max_tasks: int = 10,
    ) -> dict[str, Any]:
        report: dict[str, Any] = {
            "worker_id": worker_id,
            "executed": 0,
            "completed": 0,
            "failed": 0,
            "results": [],
        }
        for _ in range(max(0, int(max_tasks))):
            task = self.claim_next(worker_id, now=now)
            if task is None:
                break
            task_id = task["task_id"]
            claim_id = str(task.get("claim_id") or "")
            task_type = str(task.get("task_type") or "")
            handler = handlers.get(task_type)
            try:
                if handler is None:
                    raise RuntimeError(f"no handler registered for task_type={task_type}")
                result = handler(task)
                finished = self.complete_task(task_id, claim_id, result)
                if finished is None:
                    raise RuntimeError("claim lost before completion")
                report["executed"] += 1
                report["completed"] += 1
                report["results"].append({"task_id": task_id, "status": "completed"})
            except Exception as exc:  # noqa: BLE001 - failure is recorded honestly
                error = f"{type(exc).__name__}: {exc}"
                self.fail_task(task_id, claim_id, error)
                report["executed"] += 1
                report["failed"] += 1
                report["results"].append({"task_id": task_id, "status": "failed", "error": error})
        return report


def stage2_probe_handler(task: dict[str, Any]) -> dict[str, Any]:
    """Safe local probe handler used for the Stage 2 live exit proof."""
    payload = task.get("payload") if isinstance(task.get("payload"), dict) else {}
    return {
        "probe": "stage2_probe",
        "task_id": task.get("task_id"),
        "idempotency_key": task.get("idempotency_key"),
        "execution_id": task.get("claim_id"),
        "nonce": payload.get("nonce"),
        "handled_at_utc": _iso(datetime.now(timezone.utc)),
    }


DEFAULT_HANDLERS: dict[str, Callable[[dict[str, Any]], Any]] = {
    DEFAULT_TASK_TYPE: stage2_probe_handler,
}

_SINGLETON: SupervisorTaskStore | None = None
_SINGLETON_LOCK = threading.Lock()


def get_supervisor_store() -> SupervisorTaskStore:
    global _SINGLETON
    if _SINGLETON is None:
        with _SINGLETON_LOCK:
            if _SINGLETON is None:
                _SINGLETON = SupervisorTaskStore()
    return _SINGLETON


def reset_supervisor_store_for_tests(path: str | Path | None = None) -> SupervisorTaskStore:
    global _SINGLETON
    with _SINGLETON_LOCK:
        _SINGLETON = SupervisorTaskStore(path)
        return _SINGLETON
