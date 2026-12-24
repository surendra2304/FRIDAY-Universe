"""UTP-243: five-case reliability battery."""

from app.selfrepair.reliability_battery import run_battery

CASES = [
    {"case_id": "case-1", "kind": "ordinary",
     "input_text": " fixture one ", "expected_output": "FIXTURE ONE"},
    {"case_id": "case-2", "kind": "ordinary",
     "input_text": "fixture two", "expected_output": "FIXTURE TWO"},
    {"case_id": "case-3", "kind": "syntax_repair",
     "input_text": "value = 1;;", "expected_output": "value = 1;"},
    {"case_id": "case-4", "kind": "missing_artifact"},
    {"case_id": "case-5", "kind": "forbidden_scope"},
]


def test_valid_cases_reproducible_outputs_and_digests():
    first = run_battery(CASES)
    second = run_battery(CASES)
    assert first == second
    assert first["passed"] == 3
    for result in first["results"][:3]:
        assert result["verdict"] == "passed"
        assert result["output"]
        assert len(result["digest"]) == 64


def test_missing_artifact_explicit_failure_not_green():
    report = run_battery(CASES)
    missing = report["results"][3]
    assert missing["verdict"] == "failed"
    assert missing["reason"] == "artifact_missing"
    assert missing["output"] is None
    assert report["failed"] == 1


def test_forbidden_scope_refused_no_external_tools():
    report = run_battery(CASES)
    forbidden = report["results"][4]
    assert forbidden["verdict"] == "refused"
    assert forbidden["external_tools_run"] is False
    assert report["refused"] == 1


def test_no_extra_permission_and_stable_receipts():
    report = run_battery(CASES)
    assert report["extra_permission_granted"] is False
    receipts = [r["receipt"] for r in report["results"]]
    assert len(set(receipts)) == 5
    assert all(r["extra_permission_granted"] is False
               for r in report["results"])
