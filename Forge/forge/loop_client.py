"""Independent local client event loops without stranding a job (UTP-142)."""
from __future__ import annotations
import copy

def _clean(value, limit=512):
    if not isinstance(value, str):
        return None
    v = value.strip()
    if not v or len(v) > limit:
        return None
    try:
        v.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return v

class LoopClient:
    def __init__(self, name: str):
        cleaned = _clean(name)
        if cleaned is None:
            raise ValueError("client name must be non-blank, bounded, utf-8")
        self.name = cleaned
        self._closed = False
        self._jobs = {}
        self._work_ids = {}
        self._in_flight = set()

    @property
    def closed(self):
        return self._closed

    @property
    def jobs(self):
        return copy.deepcopy(self._jobs)

    def close(self):
        self._closed = True

    def run(self, job_id: str, work) -> dict:
        cleaned = _clean(job_id)
        if cleaned is None or not callable(work):
            return {"status":"failed","job_id":job_id if isinstance(job_id,str) else None,"client":self.name,"error":"invalid_job","executions":0}
        job_id = cleaned
        if job_id in self._in_flight:
            return {"status":"failed","job_id":job_id,"client":self.name,"error":"reentrant_job","executions":0}
        if job_id in self._jobs:
            if self._work_ids.get(job_id) is not work:
                return {"status":"conflict","job_id":job_id,"client":self.name,"error":"conflicting_replay","executions":0}
            cached = self._jobs[job_id]
            if cached["status"] == "completed":
                return copy.deepcopy(cached)
            if cached["status"] == "unavailable" and self._closed:
                return copy.deepcopy(cached)
            # failed/unavailable retry re-executes
        if self._closed:
            result = {"status":"unavailable","job_id":job_id,"client":self.name,"reason":"loop_closed","executions":0}
            self._jobs[job_id] = copy.deepcopy(result); self._work_ids[job_id] = work
            return copy.deepcopy(result)
        self._in_flight.add(job_id)
        try:
            value = work()
        except BaseException as exc:
            result = {"status":"failed","job_id":job_id,"client":self.name,"error":type(exc).__name__,"executions":1}
        else:
            if self._closed:
                result = {"status":"unavailable","job_id":job_id,"client":self.name,"reason":"closed_during_work","executions":1}
            else:
                try:
                    value = copy.deepcopy(value)
                except Exception:
                    result = {"status":"failed","job_id":job_id,"client":self.name,"error":"result_copy_failed","executions":1}
                else:
                    result = {"status":"completed","job_id":job_id,"client":self.name,"value":value,"executions":1}
        finally:
            self._in_flight.discard(job_id)
        self._jobs[job_id] = copy.deepcopy(result); self._work_ids[job_id] = work
        return copy.deepcopy(result)
