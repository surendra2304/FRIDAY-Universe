"""UTP-254: audit schema plan validation without migration."""

from sentinel.core.policy.audit_schema_plan import (
    plan_digest, validate_audit_schema_plan)

CRED = "sk-" + "A" * 16

PLAN = {"required_tables": ["fixture_audit_events"],
        "optional_tables": ["fixture_old_metadata"],
        "version": "v1"}


def test_missing_optional_distinct_from_missing_required():
    result = validate_audit_schema_plan(
        PLAN, present_tables=["fixture_audit_events"])
    assert result["status"] == "ready_with_optional_missing"
    assert result["approved"] is True
    assert result["missing_optional"] == ["fixture_old_metadata"]
    assert result["missing_required"] == []
    assert result["mutations_attempted"] is False


def test_missing_required_not_ready_exact_issue():
    result = validate_audit_schema_plan(
        PLAN, present_tables=["fixture_old_metadata"])
    assert result["status"] == "not_ready_missing_required"
    assert result["approved"] is False
    assert result["issue"] == "missing_required_table:fixture_audit_events"


def test_legacy_mismatch_refuses_without_mutation():
    result = validate_audit_schema_plan(
        PLAN,
        present_tables=["fixture_audit_events", "fixture_old_metadata"],
        legacy_mismatches=["fixture_audit_events.column_type"])
    assert result["status"] == "refused_legacy_mismatch"
    assert result["approved"] is False
    assert result["ddl_executed"] is False
    assert result["mutations_attempted"] is False


def test_replay_unchanged_plan_exact_digest():
    first = validate_audit_schema_plan(
        PLAN, present_tables=["fixture_audit_events"])
    second = validate_audit_schema_plan(
        dict(PLAN), present_tables=["fixture_audit_events"])
    assert first["migration_digest"] == second["migration_digest"]
    assert first["migration_digest"] == plan_digest(PLAN)


def test_invalid_plans_never_approved_no_crash():
    cases = [
        ({}, ["fixture_audit_events"]),
        ({"required_tables": "audit_events"}, ["audit_events"]),
        ({"required_tables": ["   "]}, ["   "]),
        ("plan", ["fixture_audit_events"]),
        ({"required_tables": [["audit"]]}, ["audit"]),
        ({"required_tables": ["audit"]}, [["audit"]]),
        ({"required_tables": ["audit"]}, "audit"),
    ]
    for plan, present in cases:
        result = validate_audit_schema_plan(plan, present_tables=present)
        assert result["status"] == "invalid_plan"
        assert result["approved"] is False
        assert result["mutations_attempted"] is False


def test_non_json_plan_invalid_no_crash():
    plan = {"required_tables": ["a"], "version": object()}
    result = validate_audit_schema_plan(plan, present_tables=["a"])
    assert result["status"] == "invalid_plan"
    assert result["approved"] is False


def test_non_finite_plan_invalid_no_crash():
    for version in (float("nan"), float("inf"), float("-inf")):
        plan = {"required_tables": ["a"], "version": version}
        result = validate_audit_schema_plan(plan, present_tables=["a"])
        assert result["status"] == "invalid_plan"
        assert result["approved"] is False


def test_bool_version_invalid():
    for version in (True, False):
        plan = {"required_tables": ["a"], "version": version}
        result = validate_audit_schema_plan(plan, present_tables=["a"])
        assert result["status"] == "invalid_plan"


def test_falsey_optional_invalid():
    for opt in (False, 0, "", {}):
        plan = {"required_tables": ["a"], "optional_tables": opt, "version": 1}
        assert validate_audit_schema_plan(plan, present_tables=["a"])["status"] == "invalid_plan"


def test_m16_surrogate_and_extra_field_invalid():
    assert validate_audit_schema_plan({"version": 1, "required_tables": ["a\ud800"]}, present_tables=[])["approved"] is False
    assert validate_audit_schema_plan({**PLAN, "ddl": "x"}, present_tables=["fixture_audit_events"])["approved"] is False
    assert validate_audit_schema_plan({"version": None, "required_tables": ["a"]}, present_tables=["a"])["approved"] is False


def test_credential_shaped_names_refused_never_echoed():
    names = [
        CRED, "ghp_" + "A" * 16,
        "AKIA" + "A" * 16, "api_key_table", "private_key_table",
        "password_table", "bearer_token_table", "sec_ret",
        "secret_table", "credential_store", "a" * 40,
        "0123456789abcdef0123456789abcdef",
    ]
    for name in names:
        result = validate_audit_schema_plan(
            {"version": 1, "required_tables": [name]}, present_tables=[])
        assert result["status"] == "invalid_plan", name
        assert result["approved"] is False
        assert name not in repr(result)
    # Credential-shaped mismatch / present names likewise.
    result = validate_audit_schema_plan(
        PLAN, present_tables=["fixture_audit_events"],
        legacy_mismatches=[CRED])
    assert result["status"] == "invalid_plan"
    assert CRED not in repr(result)
    # Benign lookalike still validates.
    ok = validate_audit_schema_plan(
        {"version": 1, "required_tables": ["secretary_table"]},
        present_tables=["secretary_table"])
    assert ok["status"] == "ready" and ok["approved"] is True


def test_overlap_and_shadow_duplicates_invalid():
    cases = [
        {"version": 1, "required_tables": ["a"], "optional_tables": ["a"]},
        {"version": 1, "required_tables": ["Audit"],
         "optional_tables": ["audit"]},
        {"version": 1, "required_tables": ["audit", "\uff41\uff55\uff44\uff49\uff54"]},
        {"version": 1, "required_tables": ["caf\u00e9", "cafe\u0301"]},
        {"version": 1, "required_tables": ["a", " a"]},
        {"version": 1, "required_tables": ["aud​it"]},
        {"version": 1, "required_tables": ["aud\x01it"]},
        {"version": 1, "required_tables": ["a\ud800"]},
        {"version": 1, "required_tables": ["a" * 129]},
        {"version": 1, "required_tables": [f"t{i}" for i in range(101)]},
    ]
    for plan in cases:
        result = validate_audit_schema_plan(plan, present_tables=[])
        assert result["status"] == "invalid_plan", plan
        assert result["approved"] is False


def test_case_insensitive_present_match():
    result = validate_audit_schema_plan(
        {"version": 1, "required_tables": ["Audit_Events"]},
        present_tables=["audit_events"])
    assert result["status"] == "ready" and result["approved"] is True
    dup = validate_audit_schema_plan(
        {"version": 1, "required_tables": ["a"]},
        present_tables=["a", "A"])
    assert dup["status"] == "invalid_plan"


def test_hostile_inputs_typed_no_echo():
    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("caller-secret-text")

    class HostileDict(dict):
        def get(self, *args):
            raise RuntimeError("caller-secret-text")

    for plan, present in [
        ({"version": 1, "required_tables": [HostileStr("a")]}, []),
        (HostileDict(version=1, required_tables=["a"]), ["a"]),
        ({"version": 1, "required_tables": ["a"]}, [HostileStr("a")]),
    ]:
        result = validate_audit_schema_plan(plan, present_tables=present)
        assert result["status"] == "invalid_plan"
        assert "caller-secret-text" not in repr(result)


def test_version_strictly_typed():
    for version in (None, 1.5, [], {}, "", " ", 10 ** 400, 0, 101,
                    CRED, "v\ud800", "\uff56\uff11", "v1 "):
        result = validate_audit_schema_plan(
            {"version": version, "required_tables": ["a"]},
            present_tables=["a"])
        assert result["status"] == "invalid_plan", version
        assert result["approved"] is False
    for version in (1, 100, "v1", "1.2.3"):
        result = validate_audit_schema_plan(
            {"version": version, "required_tables": ["a"]},
            present_tables=["a"])
        assert result["status"] == "ready", version


def test_extra_fields_refused_name_not_echoed():
    for extra in ("ddl", "credentials", CRED):
        plan = {**PLAN, extra: "x"}
        result = validate_audit_schema_plan(
            plan, present_tables=["fixture_audit_events"])
        assert result["status"] == "invalid_plan"
        assert extra not in (result["issue"] or "")
        assert extra not in repr(result["missing_required"])
    none_optional = validate_audit_schema_plan(
        {"version": 1, "required_tables": ["a"], "optional_tables": None},
        present_tables=["a"])
    assert none_optional["status"] == "invalid_plan"


def test_plan_digest_typed_failure_no_echo():
    import pytest

    for bad in ({1: "a", "b": 2}, {"version": 1,
                "required_tables": [CRED]},
                {"version": object(), "required_tables": ["a"]},
                "not-a-plan"):
        with pytest.raises(ValueError) as excinfo:
            plan_digest(bad)
        assert CRED not in str(excinfo.value)
    # Omitted optional and explicit empty optional digest identically.
    assert plan_digest({"version": 1, "required_tables": ["a"]}) == \
        plan_digest({"version": 1, "required_tables": ["a"],
                     "optional_tables": []})


def test_m16_long_split_and_bare_credential_names_refused():
    import json as _json
    from sentinel.core.policy.audit_schema_plan import plan_digest
    for bad in ("a1" * 16 + "_x", "a1" * 16 + ".x", "token", "key", "auth", "bearer", "pwd"):
        plan = {"version": 1, "required_tables": [bad]}
        result = validate_audit_schema_plan(plan, present_tables=[])
        assert result["status"] == "invalid_plan", bad
        assert bad not in _json.dumps(result), bad
        try:
            plan_digest(plan)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)


def test_m16_short_credential_names_refused_never_echoed():
    import json as _json
    from sentinel.core.policy.audit_schema_plan import plan_digest
    for bad in ("sk_live_abc123", "sk.live_abc123", "ghp_abc123", "xoxb_abc123", "github-pat-abc123", "eyJabc.def.ghi"):
        plan = {"version": 1, "required_tables": [bad]}
        result = validate_audit_schema_plan(plan, present_tables=[])
        assert result["status"] == "invalid_plan", bad
        assert bad not in _json.dumps(result), bad
        try:
            plan_digest(plan)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)


def test_m16_short_shaped_names_refused_unechoed():
    for name in ("sk-ab1", "sk_ab1", "ghp-ab1", "gho-ab1", "akia123", "aiza123", "sk-123"):
        plan = {"required_tables": [name], "version": "v1"}
        result = validate_audit_schema_plan(plan, present_tables=[])
        assert result["approved"] is False
        assert name not in str(result)


def test_muse11_shadow_table_canonical():
    out=validate_audit_schema_plan({"version":1,"required_tables":["audit-1"]},present_tables=["audit_1"])
    assert out["status"]=="ready"
