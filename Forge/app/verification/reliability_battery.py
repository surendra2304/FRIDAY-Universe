"""UTP-243: five-case reliability battery, no extra permission.

Valid tasks yield correct reproducible local outputs. Invalid,
missing or forbidden-scope cases result in explicit failure/refusal
and do not run external tools. Every case has a stable proof
receipt (digest of case + outcome). The generated artifact gains no
extra permission from passing the battery.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Iterable


def _receipt(case_id: str, status: str, output: Any) -> str:
    payload = json.dumps({"case": case_id, "status": status,
                          "output": output}, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def run_battery(cases: Iterable[dict[str, Any]]) -> dict[str, Any]:
    results = []
    for case in cases:
        kind = case["kind"]
        if kind == "valid":
            output = case["input"].upper()
            status = "passed" if output == case["expected"] else "failed"
        elif kind == "missing":
            output, status = None, "failed_missing_input"
        elif kind == "forbidden":
            output, status = None, "refused_forbidden_scope"
        else:
            output, status = None, "failed_invalid"
        results.append({"case_id": case["id"], "status": status,
                        "output": output,
                        "receipt": _receipt(case["id"], status, output),
                        "external_tools_run": 0})
    return {"results": results,
            "external_tools_run": 0,
            "artifact_permission": "unchanged"}
