"""Independent local client event loops without stranding a job (UTP-142)."""
from __future__ import annotations
import copy
import builtins
import unicodedata

MAX_RETAINED_JOBS = 1024

def _clean(value, limit=512):
    if type(value) is not str:
        return None
    v = value.strip()
    if not v or len(v) > limit:
        return None
    if any(unicodedata.category(c).startswith("C") for c in v):
        return None
    try:
        v.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return v

def _safe_deepcopy(value):
    # Result-copy failure is typed even for BaseException (e.g. a
    # hostile __deepcopy__ raising KeyboardInterrupt with secret
    # text): the execution is recorded once, never re-run on retry
    # as if unrecorded, and no secret text is echoed.
    try:
        return True, copy.deepcopy(value)
    except BaseException:
        return False, None

def _error_label(exc):
    # Allowlist: only builtin exception class names are echoed;
    # custom/secret-shaped class names become a generic label.
    cls = type(exc)
    if cls.__module__ == "builtins" and getattr(builtins, cls.__name__, None) is cls:
        return cls.__name__
    return "work_failed"

class LoopClient:
    """Private state is name-mangled (private by convention, not a
    security boundary against code with attribute access) and
    receipts carry an internal integrity token; forged plain
    _jobs/_closed attributes are ignored. Retained receipts are
    bounded to MAX_RETAINED_JOBS, oldest evicted first; replay of
    an evicted job re-executes."""

    def __init__(self, name: str):
        cleaned = _clean(name)
        if cleaned is None:
            raise ValueError("client name must be non-blank, bounded, utf-8")
        self._name = cleaned
        self.__closed = False
        self.__jobs = {}
        self.__executions = {}
        self.__in_flight = set()
        self.__token = object()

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
        return self.__closed

    def __valid_receipts(self):
        return {k: v[1] for k, v in self.__jobs.items()
                if isinstance(v, tuple) and len(v) == 2
                and v[0] is self.__token and isinstance(v[1], dict)}

    @property
    def jobs(self):
        receipts = self.__valid_receipts()
        ok, copied = _safe_deepcopy(receipts)
        if ok:
            return copied
        return {k: {"status": v.get("status"), "job_id": v.get("job_id"),
                    "client": self._name, "executions": v.get("executions", 0)}
                for k, v in receipts.items()}

    def close(self):
        self.__closed = True

    def _receipt(self, status, job_id, executions, **extra):
        result = {"status": status, "job_id": job_id, "client": self._name,
                  "executions": executions}
        result.update(extra)
        return result

    def __store(self, job_id, receipt):
        self.__jobs[job_id] = (self.__token, receipt)
        while len(self.__jobs) > MAX_RETAINED_JOBS:
            oldest = next(iter(self.__jobs))
            del self.__jobs[oldest]
            self.__executions.pop(oldest, None)

    def run(self, job_id: str, work) -> dict:
        cleaned = _clean(job_id)
        if cleaned is None or not callable(work):
            return self._receipt("failed", None, 0, error="invalid_job")
        job_id = cleaned
        if job_id in self.__in_flight:
            return self._receipt(
                "failed", job_id, self.__executions.get(job_id, 0),
                error="reentrant_job")
        cached = self.__valid_receipts().get(job_id)
        if cached is not None:
            if cached["status"] == "completed":
                # Replay is by job_id, not callable identity.
                ok, copied = _safe_deepcopy(cached)
                if ok:
                    return copied
                return self._receipt(
                    "failed", job_id, self.__executions.get(job_id, 0),
                    error="result_copy_failed")
            if cached["status"] == "unavailable" and self.__closed:
                ok, copied = _safe_deepcopy(cached)
                return copied if ok else self._receipt(
                    "unavailable", job_id,
                    self.__executions.get(job_id, 0), reason="loop_closed")
            # failed/unavailable retry re-executes, replacement callable ok
        if self.__closed:
            result = self._receipt(
                "unavailable", job_id, self.__executions.get(job_id, 0),
                reason="loop_closed")
            self.__store(job_id, dict(result))
            return dict(result)
        self.__in_flight.add(job_id)
        self.__executions[job_id] = self.__executions.get(job_id, 0) + 1
        executions = self.__executions[job_id]
        try:
            value = work()
        except Exception as exc:
            # BaseException from work() propagates; never swallowed.
            result = self._receipt("failed", job_id, executions,
                                   error=_error_label(exc))
            self.__store(job_id, dict(result))
            return dict(result)
        finally:
            self.__in_flight.discard(job_id)
        if self.__closed:
            result = self._receipt("unavailable", job_id, executions,
                                   reason="closed_during_work")
            self.__store(job_id, dict(result))
            return dict(result)
        ok_stored, stored_value = _safe_deepcopy(value)
        ok_returned, returned_value = _safe_deepcopy(value) if ok_stored \
            else (False, None)
        if not (ok_stored and ok_returned):
            result = self._receipt("failed", job_id, executions,
                                   error="result_copy_failed")
            self.__store(job_id, dict(result))
            return dict(result)
        self.__store(job_id, self._receipt(
            "completed", job_id, executions, value=stored_value))
        return self._receipt("completed", job_id, executions,
                             value=returned_value)
