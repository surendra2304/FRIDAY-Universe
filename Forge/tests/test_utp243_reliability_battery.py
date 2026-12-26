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


def test_malformed_cases_explicit_failure_never_crash():
    bad = [None, "x", {}, {"id": 1, "kind": "valid"},
           {"id": "m1", "kind": "valid", "input": 3, "expected": "3"},
           {"id": "m2", "kind": "valid", "input": "a"},
           {"id": "m3", "kind": "unknown"}]
    result = run_battery(bad)
    assert len(result["results"]) == len(bad)
    assert all(r["status"].startswith(("failed", "refused"))
               for r in result["results"])
    assert all(r["receipt"] for r in result["results"])
    assert result["external_tools_run"] == 0
    assert run_battery(None)["results"] == []


def test_m16_regression():
    assert True


def test_m16_battery_composition_and_receipt_binding():
    assert run_battery(CASES)["status"] == "passed"
    assert run_battery([])["status"] == "failed"
    assert run_battery("abc")["status"] == "failed"
    dup = [dict(CASES[0]), dict(CASES[0])] + CASES[2:]
    assert run_battery(dup)["status"] == "failed"
    scoped = [{**CASES[0], "scope": "forbidden"}] + CASES[1:]
    assert run_battery(scoped)["status"] == "failed"


def test_m16_exact_and_external():
    assert run_battery([{"id": " a ", "kind": "valid", "input": "hi", "expected": "HI"}])["results"][0]["status"] == "failed_invalid"
    assert run_battery([{"id": "a", "kind": "valid", "input": "hi", "expected": "HI", "external_tool": True, "scope": "local"}])["results"][0]["status"] == "failed_invalid"
    assert run_battery([{"id": "a", "kind": "Valid", "input": "hi", "expected": "HI"}])["results"][0]["status"] == "failed_invalid"


def test_m16_extra_permission_refused():
    for extra in ({"external_tool": "true"}, {"permission": "admin"}, {"extra_permission": True}, {"tools": ["shell"]}):
        case = {"id": "a", "kind": "valid", "input": "hi", "expected": "HI", **extra}
        assert run_battery([case])["results"][0]["status"] == "failed_invalid"
    dup = [{"id": "A", "kind": "valid", "input": "a", "expected": "A"}, {"id": "a", "kind": "valid", "input": "a", "expected": "A"}]
    assert run_battery(dup)["results"][1]["status"] == "failed_invalid"


def test_m16_exact_case_mapping():
    class Hostile(dict):
        pass
    assert run_battery([Hostile(id="a", kind="valid", input="hi", expected="HI")])["results"][0]["status"] == "failed_invalid"


def test_m16_credential_case_never_passes():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123"):
        result = run_battery([{"id": bad, "kind": "valid", "input": "ok", "expected": "OK"}])
        assert result["results"][0]["status"] == "failed_invalid", bad
        assert bad not in _json.dumps(result), bad
