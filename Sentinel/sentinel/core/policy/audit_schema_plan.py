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
from typing import Any, Mapping, Sequence


def plan_digest(plan: Mapping[str, Any]) -> str:
    canonical = json.dumps(plan, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def validate_audit_schema_plan(
    plan: Mapping[str, Any],
    *,
    present_tables: Sequence[str],
    legacy_mismatches: Sequence[str] = (),
) -> dict[str, Any]:
    required = list(plan.get("required_tables") or [])
    optional = list(plan.get("optional_tables") or [])
    present = set(present_tables)
    missing_required = [t for t in required if t not in present]
    missing_optional = [t for t in optional if t not in present]
    mismatches = list(legacy_mismatches)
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
