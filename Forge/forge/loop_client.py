"""Independent local client event loops without stranding a job (UTP-142).

Gap this closes: a shared client/loop could strand a job in ready
state forever when its loop closed, and errors could leak between
independent loops.

Here each LoopClient owns its own loop state; closing one yields a
bounded typed cancellation/unavailable result (never indefinite
ready), and a healthy independent loop still completes its job once
with no error leaking across.
"""

from __future__ import annotations
import copy


class LoopClient:
    def __init__(self, name: str):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("client name must be non-blank")
        self.name = name.strip()
        self.closed = False
        self.jobs = {}

    def close(self):
        self.closed = True

    def run(self, job_id: str, work) -> dict:
        if not isinstance(job_id,str) or not job_id.strip() or not callable(work):
            return {"status":"failed","job_id":job_id,"client":self.name,"error":"invalid_job","executions":0}
        job_id=job_id.strip()
        if job_id in self.jobs:
            return copy.deepcopy(self.jobs[job_id])
        if self.closed:
            result = {"status": "unavailable", "job_id": job_id,
                      "client": self.name, "reason": "loop_closed",
                      "executions": 0}
            self.jobs[job_id] = copy.deepcopy(result)
            return copy.deepcopy(result)
        try:
            value = work()
        except Exception as exc:  # typed, contained to this client
            result = {"status": "failed", "job_id": job_id,
                      "client": self.name,
                      "error": type(exc).__name__, "executions": 1}
        else:
            result = {"status": "completed", "job_id": job_id,
                      "client": self.name, "value": value,
                      "executions": 1}
        self.jobs[job_id] = copy.deepcopy(result)
        return copy.deepcopy(result)
