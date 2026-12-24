"""UTP-243: five-case reliability battery."""

from app.verification.reliability_battery import run_battery

CASES = [
    {"id": "c1", "kind": "valid", "input": "a", "expected": "A"},
    {"id": "c2", "kind": "valid", "input": "b", "expected": "B"},
    {"id": "c3", "kind": "valid", "input": "c", "expected": "C"},
    {"id": "c4", "kind": "missing"},
    {"id": "c5", "kind": "forbidden"},
]


def test_five_cases_receipts_no_external_no_extra_permission():
    first = run_battery(CASES)
    second = run_battery(CASES)
    assert first == second
    statuses = [r["status"] for r in first["results"]]
    assert statuses == ["passed", "passed", "passed",
                        "failed_missing_input", "refused_forbidden_scope"]
    assert all(r["receipt"] for r in first["results"])
    assert first["external_tools_run"] == 0
    assert first["artifact_permission"] == "unchanged"
