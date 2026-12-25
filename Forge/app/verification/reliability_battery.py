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
                          "output": output}, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8","surrogatepass")).hexdigest()


def run_battery(cases: Iterable[dict[str, Any]]) -> dict[str, Any]:
    results = []
    try:
        case_list = list(cases) if cases is not None else []
    except TypeError:
        case_list = []
    for index, case in enumerate(case_list):
        if not isinstance(case, dict):
            case = {}
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id.strip():
            case_id = f"case-{index}"
        else:
            case_id = case_id.strip()
        kind = case.get("kind")
        if kind == "valid":
            raw = case.get("input")
            if not isinstance(raw, str) or "expected" not in case:
                output, status = None, "failed_invalid"
            else:
                output = raw.upper()
                status = "passed" if output == case["expected"] else "failed"
        elif kind == "missing":
            output, status = None, "failed_missing_input"
        elif kind == "forbidden":
            output, status = None, "refused_forbidden_scope"
        else:
            output, status = None, "failed_invalid"
        results.append({"case_id": case_id, "status": status,
                        "output": output,
                        "receipt": _receipt(case_id, status, output),
                        "external_tools_run": 0})
    return {"results": results,
            "external_tools_run": 0,
            "artifact_permission": "unchanged"}
