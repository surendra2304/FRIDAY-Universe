"""UTP-254: validate an audit schema plan, migrate nothing.

Disposable fixture manifests only. The validator compares a planned
audit schema against a fixture bootstrap report and returns an
audit-readiness result: a missing optional (old metadata) table is
reported distinctly from a missing required table, and a legacy
mismatch refuses approval. Validation never attempts a mutation --
no DDL is generated or executed, no database credentials are read,
and replaying an unchanged plan yields the exact same migration
digest. Health never claims a missing required dependency passed.
"""

from __future__ import annotations

import hashlib
import json
import re, unicodedata, urllib.parse as _up
from typing import Any, Mapping, Sequence


def _credential_shaped(v):
    if type(v) is not str: return False
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")): return True
    if skeleton in ("key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def plan_digest(plan: Mapping[str, Any]) -> str:
    canonical = json.dumps(plan, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def _valid_names(value: Any, *, allow_empty: bool) -> list[str] | None:
    if type(value) not in (list, tuple) or len(value) > 100:
        return None
    if not value and not allow_empty:
        return None
    names = []
    for item in value:
        if type(item) is not str or not item.strip() or item != item.strip() or len(item) > 512 or _credential_shaped(item):
            return None
        try:
            item.encode("utf-8")
        except UnicodeEncodeError:
            return None
        if item.lower() in {n.lower() for n in names}:
            return None
        names.append(item)
    return names


def _invalid(issue: str) -> dict[str, Any]:
    return {
        "status": "invalid_plan",
        "approved": False,
        "issue": issue,
        "missing_required": [],
        "missing_optional": [],
        "legacy_mismatches": [],
        "migration_digest": None,
        "mutations_attempted": False,
        "ddl_executed": False,
    }


def validate_audit_schema_plan(
    plan: Mapping[str, Any],
    *,
    present_tables: Sequence[str],
    legacy_mismatches: Sequence[str] = (),
) -> dict[str, Any]:
    if type(plan) is not dict:
        return _invalid("invalid_plan:plan_not_mapping")
    if set(plan) - {"version", "required_tables", "optional_tables"}:
        return _invalid("invalid_plan:extra_fields")
    _version = plan.get("version")
    if not ((type(_version) is int and 1 <= _version <= 100) or (type(_version) is str and 0 < len(_version) <= 32 and _version == _version.strip())):
        return _invalid("invalid_plan:version_bool")
    try:
        json.dumps(plan, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError):
        return _invalid("invalid_plan:not_json_serializable")
    required = _valid_names(plan.get("required_tables"), allow_empty=False)
    if required is None:
        return _invalid("invalid_plan:required_tables")
    optional = _valid_names(plan.get("optional_tables") if plan.get("optional_tables") is not None else [],
                            allow_empty=True)
    if optional is None:
        return _invalid("invalid_plan:optional_tables")
    present_list = _valid_names(present_tables, allow_empty=True)
    if present_list is None:
        return _invalid("invalid_plan:present_tables")
    present = set(present_list)
    missing_required = [t for t in required if t not in present]
    missing_optional = [t for t in optional if t not in present]
    mismatches = _valid_names(legacy_mismatches, allow_empty=True)
    if mismatches is None:
        return _invalid("invalid_plan:legacy_mismatches")
    if mismatches:
        status, approved = "refused_legacy_mismatch", False
        issue = f"legacy_mismatch:{mismatches[0]}"
    elif missing_required:
        status, approved = "not_ready_missing_required", False
        issue = f"missing_required_table:{missing_required[0]}"
    elif missing_optional:
        status, approved = "ready_with_optional_missing", True
        issue = f"missing_optional_table:{missing_optional[0]}"
    else:
        status, approved = "ready", True
        issue = None
    return {
        "status": status,
        "approved": approved,
        "issue": issue,
        "missing_required": missing_required,
        "missing_optional": missing_optional,
        "legacy_mismatches": mismatches,
        "migration_digest": plan_digest(plan),
        "mutations_attempted": False,
        "ddl_executed": False,
    }
