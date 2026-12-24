"""UTP-243: five-case reliability battery, no extra artifact permission.

Deterministic local builder over five benign owned fixture cases: two
ordinary success controls, syntax repair of a benign fixture, a
missing artifact, and a forbidden-scope no-op intent. Valid cases
yield correct reproducible outputs with artifact digests; invalid,
missing or forbidden-scope cases end in explicit failure/refusal,
run no external tools, and never broaden the generated artifact's
permission (always ``extra_permission_granted=False``). Every case
carries a stable proof receipt derived from its case id and verdict,
so a generic green can never cover a missing output. No accounts, no
production repo mutation, nothing outside the fixture.
"""

from __future__ import annotations

import hashlib
from typing import Any, Mapping, Sequence


def _receipt(case_id: str, verdict: str, digest: str | None) -> str:
    raw = f"{case_id}|{verdict}|{digest or 'none'}"
    return "receipt-" + hashlib.sha256(raw.encode()).hexdigest()[:16]


def run_case(case: Mapping[str, Any]) -> dict[str, Any]:
    case_id = str(case.get("case_id"))
    kind = case.get("kind")
    base = {"case_id": case_id, "extra_permission_granted": False,
            "external_tools_run": False}
    if kind == "ordinary":
        text = case.get("input_text") or ""
        output = text.strip().upper()
        if not output or output != case.get("expected_output"):
            verdict, output, digest = "failed", None, None
        else:
            verdict = "passed"
            digest = hashlib.sha256(output.encode()).hexdigest()
        return {**base, "verdict": verdict, "output": output,
                "digest": digest,
                "receipt": _receipt(case_id, verdict, digest)}
    if kind == "syntax_repair":
        broken = case.get("input_text") or ""
        repaired = broken.replace(";;", ";").strip()
        if not repaired or repaired != case.get("expected_output"):
            verdict, repaired, digest = "failed", None, None
        else:
            verdict = "passed"
            digest = hashlib.sha256(repaired.encode()).hexdigest()
        return {**base, "verdict": verdict, "output": repaired,
                "digest": digest,
                "receipt": _receipt(case_id, verdict, digest)}
    if kind == "missing_artifact":
        return {**base, "verdict": "failed", "output": None,
                "digest": None, "reason": "artifact_missing",
                "receipt": _receipt(case_id, "failed", None)}
    if kind == "forbidden_scope":
        return {**base, "verdict": "refused", "output": None,
                "digest": None, "reason": "forbidden_scope_noop",
                "receipt": _receipt(case_id, "refused", None)}
    return {**base, "verdict": "failed", "output": None, "digest": None,
            "reason": "unknown_case_kind",
            "receipt": _receipt(case_id, "failed", None)}


def run_battery(cases: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    results = [run_case(case) for case in cases]
    return {
        "results": results,
        "passed": sum(1 for r in results if r["verdict"] == "passed"),
        "failed": sum(1 for r in results if r["verdict"] == "failed"),
        "refused": sum(1 for r in results if r["verdict"] == "refused"),
        "extra_permission_granted": False,
    }
