"""UTP-254 probe: audit schema plan. Run from Sentinel/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from sentinel.core.policy.audit_schema_plan import (
        validate_audit_schema_plan)
except ImportError:
    validate_audit_schema_plan = None

check("audit schema plan API exists", validate_audit_schema_plan is not None)
if validate_audit_schema_plan:
    plan = {"required_tables": ["fixture_audit_events"],
            "optional_tables": ["fixture_old_metadata"], "version": "v1"}
    optional = validate_audit_schema_plan(
        plan, present_tables=["fixture_audit_events"])
    required = validate_audit_schema_plan(
        plan, present_tables=["fixture_old_metadata"])
    mismatch = validate_audit_schema_plan(
        plan, present_tables=["fixture_audit_events",
                              "fixture_old_metadata"],
        legacy_mismatches=["fixture_audit_events.column_type"])
    print(optional)
    print(required, mismatch)
    check("optional missing distinct, approved",
          optional["status"] == "ready_with_optional_missing"
          and optional["approved"] is True)
    check("required missing not ready, exact issue",
          required["approved"] is False
          and required["issue"]
          == "missing_required_table:fixture_audit_events")
    check("mismatch refused, no mutation, replay digest stable",
          mismatch["approved"] is False
          and mismatch["mutations_attempted"] is False
          and optional["migration_digest"] == required["migration_digest"])

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
