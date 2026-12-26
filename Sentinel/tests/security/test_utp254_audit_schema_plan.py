"""UTP-254: audit schema plan validation without migration."""

from sentinel.core.policy.audit_schema_plan import (
    plan_digest, validate_audit_schema_plan)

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


def test_m16_credential_table_never_approved():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123", "eyJabc.def.ghi"):
        result = validate_audit_schema_plan({"version": 1, "required_tables": [bad]}, present_tables=[bad])
        assert result["approved"] is False, bad
        assert bad not in _json.dumps(result), bad
