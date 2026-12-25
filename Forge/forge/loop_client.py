"""Independent local client event loops without stranding a job (UTP-142)."""
from __future__ import annotations
import copy

def _clean(value, limit=512):
    if type(value) is not str:
        return None
    v = value.strip()
    if not v or len(v) > limit:
        return None
    try:
        v.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return v

def _safe_deepcopy(value):
    try:
        return True, copy.deepcopy(value)
    except Exception:
        return False, None

class LoopClient:
    def __init__(self, name: str):
        cleaned = _clean(name)
        if cleaned is None:
            raise ValueError("client name must be non-blank, bounded, utf-8")
        self._name = cleaned
        self._closed = False
        self._jobs = {}
        self._in_flight = set()

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        cleaned = _clean(value)
        if cleaned is None:
            raise ValueError("client name must be non-blank, bounded, utf-8")
        self._name = cleaned

    @property
    def closed(self):
        return self._closed

    @property
    def jobs(self):
        ok, copied = _safe_deepcopy(self._jobs)
        if ok:
            return copied
        return {k: {"status": v.get("status"), "job_id": v.get("job_id"),
                    "client": self._name, "executions": v.get("executions", 0)}
                for k, v in self._jobs.items()}

    def close(self):
        self._closed = True

    def _receipt(self, status, job_id, executions, **extra):
        result = {"status": status, "job_id": job_id, "client": self._name,
                  "executions": executions}
        result.update(extra)
        return result

    def run(self, job_id: str, work) -> dict:
        cleaned = _clean(job_id)
        if cleaned is None or not callable(work):
            return self._receipt("failed", None, 0, error="invalid_job")
        job_id = cleaned
        if job_id in self._in_flight:
            return self._receipt("failed", job_id, 0, error="reentrant_job")
        if job_id in self._jobs:
            cached = self._jobs[job_id]
            if cached["status"] == "completed":
                # Replay is by job_id, not callable identity: a fresh
                # lambda for the same job returns the cached result.
                ok, copied = _safe_deepcopy(cached)
                if ok:
                    return copied
                return self._receipt("failed", job_id, 0,
                                     error="result_copy_failed")
            if cached["status"] == "unavailable" and self._closed:
                ok, copied = _safe_deepcopy(cached)
                return copied if ok else self._receipt(
                    "unavailable", job_id, 0, reason="loop_closed")
            # failed/unavailable retry re-executes, replacement callable ok
        if self._closed:
            result = self._receipt("unavailable", job_id, 0,
                                   reason="loop_closed")
            self._jobs[job_id] = dict(result)
            return dict(result)
        self._in_flight.add(job_id)
        try:
            value = work()
        except Exception as exc:
            # BaseException (KeyboardInterrupt/SystemExit/GeneratorExit)
            # propagates; it is never swallowed as a failed receipt.
            result = self._receipt("failed", job_id, 1,
                                   error=type(exc).__name__)
            self._jobs[job_id] = dict(result)
            return dict(result)
        finally:
            self._in_flight.discard(job_id)
        if self._closed:
            result = self._receipt("unavailable", job_id, 1,
                                   reason="closed_during_work")
            self._jobs[job_id] = dict(result)
            return dict(result)
        ok_stored, stored_value = _safe_deepcopy(value)
        ok_returned, returned_value = _safe_deepcopy(value) if ok_stored \
            else (False, None)
        if not (ok_stored and ok_returned):
            result = self._receipt("failed", job_id, 1,
                                   error="result_copy_failed")
            self._jobs[job_id] = dict(result)
            return dict(result)
        self._jobs[job_id] = self._receipt(
            "completed", job_id, 1, value=stored_value)
        return self._receipt("completed", job_id, 1, value=returned_value)
