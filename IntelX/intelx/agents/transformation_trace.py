"""UTP-222: transformation traceable.

Each variant is typed (input/output type declared), the trace carries
a digest over the canonical typed steps, and an incomplete or
unavailable step yields no guess: status ``incomplete``/``unavailable``
with ``result`` None instead of an invented output.
"""

from __future__ import annotations

import hashlib
import json
import re, unicodedata, urllib.parse as _up
from typing import Any, Iterable, Mapping

KNOWN_TYPES = {"text", "number", "boolean", "record", "list", "bytes"}

def _credential_shaped(v):
    if type(v) is not str: return False
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")): return True
    if skeleton in ("key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)


def _canonical(steps):
    return json.dumps(steps, sort_keys=True, separators=(",", ":"),
                      default=str, allow_nan=False)


def _value_matches_type(value: Any, declared: str) -> bool:
    if declared == "text":
        return isinstance(value, str)
    if declared == "number":
        import math
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return False
        try:
            return math.isfinite(float(value))
        except (OverflowError, ValueError):
            return False
    if declared == "boolean":
        return isinstance(value, bool)
    if declared == "record":
        return isinstance(value, dict)
    if declared == "list":
        return isinstance(value, list)
    if declared == "bytes":
        return isinstance(value, (bytes, bytearray))
    return False


def trace_transformation(steps: Iterable[Mapping[str, Any]]):
    if isinstance(steps, (str, bytes, Mapping)) or steps is None:
        return {"status": "incomplete", "result": None, "digest": None,
                "steps": [], "reason": "steps_not_a_sequence"}
    try:
        steps = list(steps)
    except TypeError:
        return {"status": "incomplete", "result": None, "digest": None,
                "steps": [], "reason": "steps_not_a_sequence"}
    typed = []
    for i, step in enumerate(steps):
        if not isinstance(step, Mapping):
            return {"status": "incomplete", "result": None,
                    "digest": None, "steps": typed,
                    "reason": f"step_{i}_not_a_mapping"}
        name = step.get("name")
        if not isinstance(name, str):
            name = ""
        else:
            name = name.strip()
        in_type, out_type = step.get("input_type"), step.get("output_type")
        if not name or _credential_shaped(name) or (type(step.get("output")) is str and _credential_shaped(step["output"])) or in_type not in KNOWN_TYPES \
                or out_type not in KNOWN_TYPES:
            return {"status": "incomplete", "result": None,
                    "digest": None, "steps": typed,
                    "reason": f"step_{i}_untyped_or_unnamed"}
        if step.get("available") is False:
            return {"status": "unavailable", "result": None,
                    "digest": None, "steps": typed,
                    "reason": f"step_{i}_unavailable"}
        if "output" not in step:
            return {"status": "incomplete", "result": None,
                    "digest": None, "steps": typed,
                    "reason": f"step_{i}_missing_output"}
        if not _value_matches_type(step["output"], out_type):
            return {"status": "incomplete", "result": None,
                    "digest": None, "steps": typed,
                    "reason": f"step_{i}_output_value_type_mismatch"}
        if typed and typed[-1]["output_type"] != in_type:
            return {"status": "incomplete", "result": None,
                    "digest": None, "steps": typed,
                    "reason": f"step_{i}_type_mismatch"}
        typed.append({"name": name, "input_type": in_type,
                      "output_type": out_type, "output": step["output"]})
    if not typed:
        return {"status": "incomplete", "result": None, "digest": None,
                "steps": [], "reason": "no_steps"}
    try:
        digest = hashlib.sha256(_canonical(typed).encode()).hexdigest()
    except (TypeError, ValueError):
        return {"status": "incomplete", "result": None, "digest": None,
                "steps": [], "reason": "non_finite_or_unserializable_output"}
    return {"status": "complete", "result": typed[-1]["output"],
            "digest": digest, "steps": typed, "reason": "typed_and_complete"}


def verify_digest(trace: Mapping[str, Any]) -> bool:
    if not isinstance(trace, Mapping):
        return False
    if trace.get("status") != "complete" or not trace.get("digest"):
        return False
    expected = hashlib.sha256(
        _canonical(list(trace.get("steps") or ())).encode()).hexdigest()
    return expected == trace["digest"]
