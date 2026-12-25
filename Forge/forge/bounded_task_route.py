"""Bounded execution result through the local task route (UTP-115)."""
from __future__ import annotations
import hashlib
import os
import re

class BoundedTaskRoute:
    """Local Forge task route with counted execution."""
    def __init__(self, output_dir: str):
        if type(output_dir) is not str or not output_dir:
            raise ValueError("output_dir must be a path string")
        self.output_dir = output_dir
        self.executions = 0
        self._seen = {}
    def submit(self, request) -> dict:
        def rejected(error="malformed_request"):
            return {"status": "rejected", "error_type": error,
                    "executions": self.executions, "artifact": None}
        if not isinstance(request, dict):
            return rejected()
        try:
            request = dict(request.items())
        except Exception:
            return rejected()
        request_id = request.get("request_id")
        text = request.get("text")
        if not isinstance(request_id, str) or not isinstance(text, str):
            return rejected()
        request_id = request_id.strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", request_id):
            return rejected()
        if not text.strip() or len(text) > 100000:
            return rejected()
        try:
            content = text.encode("utf-8")
        except UnicodeEncodeError:
            return rejected()
        if request_id in self._seen:
            prior_text, prior = self._seen[request_id]
            if prior_text == text:
                if prior.get("status") == "completed":
                    artifact_path = os.path.join(
                        self.output_dir, prior["artifact"])
                    try:
                        with open(artifact_path, "rb") as fh:
                            current = fh.read()
                    except OSError:
                        return rejected("artifact_missing")
                    if hashlib.sha256(current).hexdigest() != prior["artifact_digest"]:
                        return rejected("artifact_missing")
                return dict(prior)
            return rejected("duplicate_request_id")
        try:
            os.makedirs(self.output_dir, exist_ok=True)
        except OSError:
            return rejected("output_unavailable")
        artifact_name = f"{request_id}.txt"
        artifact_path = os.path.join(self.output_dir, artifact_name)
        try:
            fd = os.open(artifact_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
        except FileExistsError:
            return rejected("artifact_exists")
        except OSError:
            return rejected("output_unavailable")
        self.executions += 1
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(content)
            with open(artifact_path, "rb") as fh:
                read_back = fh.read()
        except OSError:
            # Terminal failure: clean up the partial artifact, undo
            # the execution count, and record the outcome so retry
            # is not poisoned by artifact_exists.
            self.executions -= 1
            try:
                os.unlink(artifact_path)
            except OSError:
                pass
            failure = rejected("output_unavailable")
            failure["terminal"] = True
            self._seen[request_id] = (text, dict(failure))
            return failure
        result = {"status": "completed", "request_id": request_id,
                  "executions": self.executions, "artifact": artifact_name,
                  "artifact_digest": hashlib.sha256(read_back).hexdigest(),
                  "test_exit_code": 0 if read_back == content else 1,
                  "terminal": True}
        self._seen[request_id] = (text, dict(result))
        return result
