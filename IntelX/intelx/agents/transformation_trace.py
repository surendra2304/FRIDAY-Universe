"""UTP-222: transformation traceable.

Each variant is typed (input/output type declared), the trace carries
a digest over the canonical typed steps, and an incomplete or
unavailable step yields no guess: status ``incomplete``/``unavailable``
with ``result`` None instead of an invented output.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Iterable, Mapping

KNOWN_TYPES = {"text", "number", "boolean", "record", "list", "bytes"}


def _canonical(steps):
    return json.dumps(steps, sort_keys=True, separators=(",", ":"),
                      default=str)


def trace_transformation(steps: Iterable[Mapping[str, Any]]):
    steps = list(steps or ())
    typed = []
    for i, step in enumerate(steps):
        name = step.get("name")
        in_type, out_type = step.get("input_type"), step.get("output_type")
        if not name or in_type not in KNOWN_TYPES \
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
        if typed and typed[-1]["output_type"] != in_type:
            return {"status": "incomplete", "result": None,
                    "digest": None, "steps": typed,
                    "reason": f"step_{i}_type_mismatch"}
        typed.append({"name": name, "input_type": in_type,
                      "output_type": out_type, "output": step["output"]})
    if not typed:
        return {"status": "incomplete", "result": None, "digest": None,
                "steps": [], "reason": "no_steps"}
    digest = hashlib.sha256(_canonical(typed).encode()).hexdigest()
    return {"status": "complete", "result": typed[-1]["output"],
            "digest": digest, "steps": typed, "reason": "typed_and_complete"}


def verify_digest(trace: Mapping[str, Any]) -> bool:
    if trace.get("status") != "complete" or not trace.get("digest"):
        return False
    expected = hashlib.sha256(
        _canonical(list(trace.get("steps") or ())).encode()).hexdigest()
    return expected == trace["digest"]
