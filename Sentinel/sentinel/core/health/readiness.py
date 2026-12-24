"""Sentinel Fail-Closed Security Readiness Health Check.

UTP-066: liveness, readiness and simulated results are separate classes.
A process that answers is alive; it is ready only when every required
dependency is available, and each absent dependency carries a typed
reason. Neither a healthy response nor a simulated finding is security
assurance, and a simulated finding contributes zero verified findings.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

#: A healthy/readiness response never claims security assurance.
SECURITY_ASSURANCE_NOT_CLAIMED = "not_claimed"
ASSURANCE_NOTE = (
    "Liveness/readiness only; this response is not security assurance "
    "and does not verify any finding."
)

_SIMULATED_ORIGINS = frozenset({"simulated", "synthetic", "simulated_demo_dataset", "demo"})


def dependency_report(
    checks: dict[str, bool],
    *,
    reasons: dict[str, str] | None = None,
) -> dict[str, dict[str, Any]]:
    """Typed per-dependency state for a readiness payload.

    Every check is a required dependency: available only when its probe
    passed, otherwise unavailable with a typed ``reason_code`` (never a
    bare ``False`` a consumer could read as merely informational).
    """
    if not isinstance(checks, dict):
        return {"invalid": {"state": "unavailable", "required": True,
                "reason_code": "invalid_checks", "reason": "checks must be a mapping"}}
    if not isinstance(reasons, dict):
        reasons = {}
    report: dict[str, dict[str, Any]] = {}
    for name, ok in checks.items():
        if not isinstance(name, str) or not name.strip():
            report[str(name)] = {"state": "unavailable", "required": True,
                "reason_code": "invalid_dependency_name", "reason": "blank dependency name"}
            continue
        name = name.strip()
        if ok is True:
            report[name] = {
                "state": "available",
                "required": True,
                "reason_code": "ok",
                "reason": reasons.get(name, "dependency probe passed"),
            }
        else:
            report[name] = {
                "state": "unavailable",
                "required": True,
                "reason_code": "dependency_unavailable",
                "reason": reasons.get(name, f"required dependency '{name}' is unavailable"),
            }
    return report


def _finding_field(finding: Any, name: str) -> Any:
    if isinstance(finding, dict):
        return finding.get(name)
    return getattr(finding, name, None)


def finding_evidence_class(finding: Any) -> str:
    """Classify one finding: simulated | verified | recorded_unverified.

    Simulated/synthetic origin wins over every other label, including a
    ``verified`` status: a simulated finding stays simulated. Verified
    requires BOTH an observed origin and a verified status; anything
    else (including unclassified origin) is recorded but unverified.
    """
    origin = str(_finding_field(finding, "evidence_origin") or "").strip().lower()
    data_source = str(_finding_field(finding, "data_source") or "").strip().lower()
    if (
        origin in _SIMULATED_ORIGINS
        or data_source in _SIMULATED_ORIGINS
        or _finding_field(finding, "simulated") not in (None, False, 0, "false", "False", "")
    ):
        return "simulated"
    status = _finding_field(finding, "status")
    status_value = str(getattr(status, "value", status) or "").strip().lower()
    if origin == "observed" and status_value == "verified":
        return "verified"
    return "recorded_unverified"


def finding_counts(findings: Any) -> dict[str, int]:
    """Status-level counts with simulated findings kept out of verified."""
    counts = {"total": 0, "verified": 0, "simulated": 0, "recorded_unverified": 0}
    if isinstance(findings, (str, bytes, dict)) or findings is None:
        return counts
    try:
        items = list(findings)
    except TypeError:
        return counts
    for finding in items:
        counts["total"] += 1
        counts[finding_evidence_class(finding)] += 1
    return counts


@dataclass(frozen=True, slots=True)
class HealthReport:
    ok: bool
    checks: dict[str, bool]
    generated_at: float
    dependency_reasons: dict[str, dict[str, Any]] = field(default_factory=dict)
    evidence_class: str = "local_readiness_checks"
    security_assurance: str = SECURITY_ASSURANCE_NOT_CLAIMED


class FailClosedHealth:
    def check(
        self,
        *,
        audit_ok: bool,
        persistence_ok: bool,
        signing_key_ok: bool,
        policy_loaded: bool,
    ) -> HealthReport:
        checks = {
            "audit_integrity": audit_ok,
            "persistence": persistence_ok,
            "signing_key": signing_key_ok,
            "policy": policy_loaded,
        }
        return HealthReport(
            all(checks.values()),
            checks,
            time.time(),
            dependency_reasons=dependency_report(checks),
        )
