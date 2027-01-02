"""UTP-254: validate an audit schema plan, migrate nothing.

Disposable fixture manifests only. The validator compares a planned
audit schema against a fixture bootstrap report and returns an
audit-readiness result: a missing optional (old metadata) table is
reported distinctly from a missing required table, and a legacy
mismatch refuses approval. Validation never attempts a mutation --
no DDL is generated or executed, no database credentials are read,
and replaying an unchanged plan yields the exact same migration
digest. Health never claims a missing required dependency passed.

Identity disposition: table/mismatch names are exact ASCII identifiers
(letters, digits, ``_``, ``-``, ``.``; at most 128 chars, no padding,
whitespace, control, zero-width, surrogate, fullwidth or other
non-ASCII characters), compared case-insensitively so case variants
cannot shadow one another. Credential-shaped names (token/secret/
password/api-key/private-key markers, split or compacted, and long
token-like blobs) are refused whole and never echoed in any result,
issue string or digest input. Plans carry exactly ``version``,
``required_tables`` and optionally ``optional_tables``; extra fields
(including ddl/credentials) are refused without echoing the field
name. Required and optional tables must not overlap. Version is an
exact int 1..100 or a bounded ``v``-prefixed dotted-numeric string.
Hostile containers/subclasses are never invoked: only exact ``dict``,
``list``/``tuple`` and ``str`` values are accepted.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Mapping, Sequence

_MAX_TABLES = 100
_MAX_NAME = 128
_NAME_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_.\-]*\Z")
_VERSION_RE = re.compile(r"v?\d+(?:\.\d+){0,3}\Z")
# Credential markers on the compacted (alphanumerics only, casefolded)
# name, so split forms such as "sec ret" or "api key" cannot evade.
_CREDENTIAL_MARKERS = (
    "apikey", "privatekey", "accesstoken", "authtoken", "bearertoken",
    "password", "passwd", "credential", "secretkey", "secrettoken",
    "token", "key", "auth", "bearer", "pwd",
    "sklive", "sktest", "githubpat", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj",
)
_TOKEN_PREFIX_RE = re.compile(
    r"(?:sk|ghp|gho|ghu|ghs|ghr|githubpat|akia|xox[baprs]|aiza)"
    r"[a-z0-9]{1,}\Z")
_HEX_BLOB_RE = re.compile(r"[0-9a-f]{32,}\Z")


def _credential_shaped(name: str) -> bool:
    compact = re.sub(r"[^a-z0-9]", "", name.casefold())
    # Benign "secretary" is not a secret marker.
    compact = compact.replace("secretary", "x")
    if any(marker in compact for marker in _CREDENTIAL_MARKERS):
        return True
    if "secret" in compact:
        return True
    if _TOKEN_PREFIX_RE.match(compact):
        return True
    if _HEX_BLOB_RE.match(compact):
        return True
    # A single long mixed alphanumeric token with no identifier
    # structure is token-like, not a table name.
    if len(compact) >= 32 and any(ch.isalpha() for ch in compact) and any(ch.isdigit() for ch in compact):
        return True
    return False


def _valid_name(item: Any) -> bool:
    return (
        type(item) is str
        and 0 < len(item) <= _MAX_NAME
        and _NAME_RE.match(item) is not None
        and ".." not in item
        and not item.endswith((".", "-"))
        and not _credential_shaped(item)
    )


def _canon_key(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.casefold())


def _valid_names(value: Any, *, allow_empty: bool) -> list[str] | None:
    if type(value) not in (list, tuple) or len(value) > _MAX_TABLES:
        return None
    if not value and not allow_empty:
        return None
    names: list[str] = []
    seen: set[str] = set()
    for item in value:
        if not _valid_name(item):
            return None
        key = _canon_key(item)
        if key in seen:
            return None
        seen.add(key)
        names.append(item)
    return names


def _valid_version(value: Any) -> bool:
    if type(value) is int:
        return 1 <= value <= 100
    return (
        type(value) is str
        and 0 < len(value) <= 32
        and _VERSION_RE.match(value) is not None
    )


def _canonical_plan(plan: Any) -> dict[str, Any] | None:
    """Return the canonical plan dict, or None if the plan is invalid."""
    if type(plan) is not dict:
        return None
    if any(type(key) is not str for key in plan):
        return None
    if set(plan) - {"version", "required_tables", "optional_tables"}:
        return None
    if "version" not in plan or "required_tables" not in plan:
        return None
    if not _valid_version(plan["version"]):
        return None
    required = _valid_names(plan["required_tables"], allow_empty=False)
    if required is None:
        return None
    optional = _valid_names(plan.get("optional_tables", []),
                            allow_empty=True)
    if optional is None:
        return None
    if {_canon_key(t) for t in required} & {_canon_key(t) for t in optional}:
        return None
    return {
        "version": plan["version"],
        "required_tables": required,
        "optional_tables": optional,
    }


def plan_digest(plan: Mapping[str, Any]) -> str:
    """Digest of the canonical plan; invalid plans raise ValueError.

    The error never echoes caller text, and credential-shaped or
    otherwise invalid identities never enter the digest input.
    """
    canonical = _canonical_plan(plan)
    if canonical is None:
        raise ValueError("invalid_plan")
    encoded = json.dumps(canonical, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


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
    canonical = _canonical_plan(plan)
    if canonical is None:
        return _invalid("invalid_plan")
    required = canonical["required_tables"]
    optional = canonical["optional_tables"]
    present_list = _valid_names(present_tables, allow_empty=True)
    if present_list is None:
        return _invalid("invalid_plan:present_tables")
    present = {_canon_key(t) for t in present_list}
    mismatches = _valid_names(legacy_mismatches, allow_empty=True)
    if mismatches is None:
        return _invalid("invalid_plan:legacy_mismatches")
    missing_required = [t for t in required if _canon_key(t) not in present]
    missing_optional = [t for t in optional if _canon_key(t) not in present]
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
        "legacy_mismatches": list(mismatches),
        "migration_digest": plan_digest(canonical),
        "mutations_attempted": False,
        "ddl_executed": False,
    }
