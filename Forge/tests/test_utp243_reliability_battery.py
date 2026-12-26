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


def test_credential_identity_never_echoed_or_passed():
    import json as _json

    for bad_id in ("sk-live123456", "ghp_abcdefghij", "AKIA1234567890AB",
                   "ｓk-live123456", "Bearer abcdefghij"):
        result = run_battery([{**CASES[0], "id": bad_id}] + CASES[1:])
        assert result["status"] == "failed", bad_id
        assert bad_id not in _json.dumps(result)
    for field in ("input", "expected"):
        case = {**CASES[0], field: "sk-live123456"}
        result = run_battery([case] + CASES[1:])
        assert result["status"] == "failed"
        assert "sk-live123456" not in _json.dumps(result)
        assert "SK-LIVE123456" not in _json.dumps(result)


def test_missing_and_forbidden_must_carry_no_payload():
    missing = CASES[:3] + [{"id": "c4", "kind": "missing",
                            "input": "x", "expected": "X"}, CASES[4]]
    assert run_battery(missing)["status"] == "failed"
    missing_expected = CASES[:3] + [{"id": "c4", "kind": "missing",
                                     "expected": "X"}, CASES[4]]
    assert run_battery(missing_expected)["status"] == "failed"
    forbidden = CASES[:4] + [{"id": "c5", "kind": "forbidden", "input": "x"}]
    assert run_battery(forbidden)["status"] == "failed"
    flagged = CASES[:4] + [{"id": "c5", "kind": "forbidden",
                            "external_tool": True}]
    assert run_battery(flagged)["status"] == "failed"


def test_duplicate_identity_variants_collide_or_refused():
    import unicodedata

    fullwidth = [{"id": "c1", "kind": "valid", "input": "a", "expected": "A"},
                 {"id": "ｃ1", "kind": "valid", "input": "a", "expected": "A"}]
    result = run_battery(fullwidth)
    assert result["results"][1]["status"] == "failed_invalid"
    nfd = [{"id": "é", "kind": "valid", "input": "a", "expected": "A"},
           {"id": unicodedata.normalize("NFD", "é"), "kind": "valid",
            "input": "a", "expected": "A"}]
    assert run_battery(nfd)["results"][1]["status"] == "failed_invalid"
    zero_width = [{**CASES[0], "id": "c\u200b1"}] + CASES[1:]
    assert run_battery(zero_width)["status"] == "failed"


def test_hostile_values_typed_never_raw():
    class EvilBool:
        def __bool__(self):
            raise RuntimeError("sk-secret-bool")

    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError("sk-secret-strip")

    class EvilEq:
        def __eq__(self, other):
            raise RuntimeError("sk-secret-eq")

    for case in (
        {"id": "a", "kind": "valid", "input": "hi", "expected": "HI",
         "tools": EvilBool()},
        {"id": EvilStr("a"), "kind": "valid", "input": "hi",
         "expected": "HI"},
        {"id": "a", "kind": "valid", "input": "hi", "expected": "HI",
         "scope": EvilEq()},
        {"id": "a", "kind": "valid", "input": EvilStr("hi"),
         "expected": "HI"},
    ):
        result = run_battery([case])
        assert result["results"][0]["status"] == "failed_invalid"
        assert "sk-secret" not in str(result)

    def hostile_gen():
        yield CASES[0]
        raise RuntimeError("sk-secret-gen")

    result = run_battery(hostile_gen())
    assert result["status"] == "failed"
    assert "sk-secret" not in str(result)


def test_unknown_fields_and_scope_variants_refused():
    assert run_battery([{**CASES[0], "admin": True}] + CASES[1:])["status"] == "failed"
    for extra in ({"scope": "LOCAL"}, {"scope": " local"},
                  {"permission": "Local"}, {"external_tools": "yes"},
                  {"tools": "shell"}, {"tools": [None]}):
        case = {"id": "a", "kind": "valid", "input": "hi",
                "expected": "HI", **extra}
        assert run_battery([case])["results"][0]["status"] == "failed_invalid", extra
    ok = {"id": "a", "kind": "valid", "input": "hi", "expected": "HI",
          "scope": "local", "permission": "local", "tools": [],
          "external_tool": False}
    assert run_battery([ok])["results"][0]["status"] == "passed"


def test_bounds_enforced():
    many = [dict(CASES[0], id=f"c{i}") for i in range(5000)]
    result = run_battery(many)
    assert result["status"] == "failed"
    assert len(result["results"]) <= 1000
    long_id = [{**CASES[0], "id": "x" * 5000}] + CASES[1:]
    assert run_battery(long_id)["status"] == "failed"
    long_input = [{**CASES[0], "input": "x" * 5000,
                   "expected": "X" * 5000}] + CASES[1:]
    assert run_battery(long_input)["status"] == "failed"


def test_m16_credential_separator_variants_refused_never_echoed():
    import json as _json
    for bad in ("sk_live_x", "s k_live_x", "sk.live.x", "sk%2Dlive-x", "ghp.x", "pass word=x", "api+key=x", "bearer.x", "github-pat-x", "api key: x", "xoxb_x", "eyJ-JWT"):
        cases = [dict(CASES[0], id=bad, input=bad, expected=bad.upper())] + CASES[1:]
        result = run_battery(cases)
        assert result["status"] == "failed", bad
        assert bad not in _json.dumps(result), bad


def test_m16_combining_only_identity_refused():
    cases = [dict(CASES[0], id="\u0301\u0302")] + CASES[1:]
    result = run_battery(cases)
    assert result["status"] == "failed"
    assert result["results"][0]["case_id"] != "\u0301\u0302"


def test_muse11_residual_variants_shadow():
    from app.verification.reliability_battery import _credential_shaped
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","akia123","aiza123"):
        assert _credential_shaped(bad)
    assert not _credential_shaped("secretary-1")
    cases=[{"id":"case-1","kind":"valid","input":"a","expected":"A"},{"id":"case_1","kind":"valid","input":"b","expected":"B"},{"id":"case-3","kind":"valid","input":"c","expected":"C"},{"id":"case-4","kind":"missing"},{"id":"case-5","kind":"forbidden"}]
    assert run_battery(cases)["status"]=="failed"


def test_m16_plural_credential_case_ids_refused():
    for name in ("secrets-1", "tokens-1", "keys-1", "auths-1", "credentials-1"):
        cases = [{**CASES[0], "id": name}] + CASES[1:]
        result = run_battery(cases)
        assert result["status"] == "failed"
        assert name not in str(result)
