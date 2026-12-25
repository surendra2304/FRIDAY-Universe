"""Bounded execution result through the local task route (UTP-115).

Gap this closes: a malformed request could receive a fake success, or
a result could be reported without a real artifact/test receipt tied
to the same bounded request.

Here the local route validates shape first: malformed requests get a
typed rejection with zero executions. A valid fixture executes once,
produces a real artifact in the sandboxed output directory, runs its
test, and returns one terminal result binding request id, artifact
digest and test exit code. Disposable/local only.
"""

from __future__ import annotations

import hashlib
import os


class BoundedTaskRoute:
    """Local Forge task route with counted execution."""

    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self.executions = 0

    def submit(self, request) -> dict:
        if (not isinstance(request, dict)
                or not isinstance(request.get("request_id"), str)
                or not request["request_id"].strip() or "/" in request["request_id"] or "\\" in request["request_id"] or ".." in request["request_id"]
                or not isinstance(request.get("text"), str)
                or not request["text"].strip()):
            return {
                "status": "rejected",
                "error_type": "malformed_request",
                "executions": self.executions,
                "artifact": None,
            }
        self.executions += 1
        os.makedirs(self.output_dir, exist_ok=True)
        artifact_name = f"{request['request_id']}.txt"
        artifact_path = os.path.join(self.output_dir, artifact_name)
        content = request["text"].encode(errors="surrogatepass")
        with open(artifact_path, "wb") as fh:
            fh.write(content)
        with open(artifact_path, "rb") as fh:
            read_back = fh.read()
        test_exit_code = 0 if read_back == content else 1
        return {
            "status": "completed",
            "request_id": request["request_id"],
            "executions": self.executions,
            "artifact": artifact_name,
            "artifact_digest": hashlib.sha256(read_back).hexdigest(),
            "test_exit_code": test_exit_code,
            "terminal": True,
        }
