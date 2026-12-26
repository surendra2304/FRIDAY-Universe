"""Bounded execution result through the local task route (UTP-115)."""
from __future__ import annotations
import copy
import hashlib
import os
import re
import threading
import unicodedata

class BoundedTaskRoute:
    """Local Forge task route with counted execution."""
    def __init__(self, output_dir: str):
        if type(output_dir) is not str or not output_dir:
            raise ValueError("output_dir must be a path string")
        self.output_dir = output_dir
        self.__executions = 0
        self.__seen = {}
        self.__lock = threading.RLock()

    @property
    def executions(self):
        return self.__executions

    @executions.setter
    def executions(self, value):
        raise ValueError("executions is read-only evidence")

    @property
    def _seen(self):
        # Deep copy: callers must not be able to mutate the stored
        # terminal result (status/digest) through the returned view
        # and forge a replay that skips the artifact recheck.
        with self.__lock:
            return copy.deepcopy(self.__seen)

    def submit(self, request) -> dict:
        # Serialize the whole check-execute-record sequence so
        # concurrent same-id calls cannot interleave into mixed
        # terminal outcomes (completed vs artifact_exists); later
        # callers replay the one recorded terminal result.
        with self.__lock:
            return self.__submit_locked(request)

    def __submit_locked(self, request) -> dict:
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
        if type(request_id) is not str or type(text) is not str:
            return rejected()
        request_id = request_id.strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", request_id):
            return rejected()
        if not text.strip() or len(text) > 100000 or any(
                unicodedata.category(ch).startswith("C") and ch not in "\n\t"
                for ch in text):
            return rejected()
        try:
            content = text.encode("utf-8")
        except UnicodeEncodeError:
            return rejected()
        if request_id in self.__seen:
            prior_text, prior = self.__seen[request_id]
            if prior_text == text:
                if prior.get("status") == "completed":
                    # The recorded result must still bind this exact
                    # request: artifact name and digest are derived
                    # from the request id/text, never trusted as-is.
                    if (prior.get("request_id") != request_id
                            or prior.get("artifact") != f"{request_id}.txt"
                            or prior.get("artifact_digest")
                            != hashlib.sha256(content).hexdigest()):
                        return rejected("artifact_missing")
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
        if len(self.__seen) >= 10000:
            return rejected("capacity_exceeded")
        try:
            os.makedirs(self.output_dir, exist_ok=True)
        except OSError:
            return rejected("output_unavailable")
        artifact_name = f"{request_id}.txt"
        artifact_path = os.path.join(self.output_dir, artifact_name)
        try:
            fd = os.open(artifact_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
        except FileExistsError:
            failure = rejected("artifact_exists")
            failure["terminal"] = True
            self.__seen[request_id] = (text, dict(failure))
            return failure
        except OSError:
            return rejected("output_unavailable")
        self.__executions += 1
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(content)
            with open(artifact_path, "rb") as fh:
                read_back = fh.read()
        except OSError:
            # Terminal failure: clean up the partial artifact, undo
            # the execution count, and record the outcome so retry
            # is not poisoned by artifact_exists.
            self.__executions -= 1
            try:
                os.unlink(artifact_path)
            except OSError:
                pass
            failure = rejected("output_unavailable")
            failure["terminal"] = True
            self.__seen[request_id] = (text, dict(failure))
            return failure
        result = {"status": "completed", "request_id": request_id,
                  "executions": self.executions, "artifact": artifact_name,
                  "artifact_digest": hashlib.sha256(read_back).hexdigest(),
                  "test_exit_code": 0 if read_back == content else 1,
                  "terminal": True}
        self.__seen[request_id] = (text, dict(result))
        return result
