"""Sentinel Fail-Closed Security Readiness Health Check.

UTP-066: liveness, readiness and simulated results are separate classes.
A process that answers is alive; it is ready only when every required
dependency is available, and each absent dependency carries a typed
reason. Neither a healthy response nor a simulated finding is security
assurance, and a simulated finding contributes zero verified findings.
"""

from __future__ import annotations

import re, time, unicodedata
from dataclasses import dataclass, field
from typing import Any

#: A healthy/readiness response never claims security assurance.
SECURITY_ASSURANCE_NOT_CLAIMED = "not_claimed"
ASSURANCE_NOTE = (
    "Liveness/readiness only; this response is not security assurance "
    "and does not verify any finding."
)

_SIMULATED_ORIGINS = frozenset({"simulated", "synthetic", "simulated_demo_dataset", "demo", "demo_dataset", "simulated-demo", "simulated demo", "synthetic_dataset", "mock", "fixture", "test", "sample", "seeded", "synthetic-dataset"})
_SECRET = re.compile(r"(secret|token|password|api[_-]?key)", re.I)

def _clean_name(name):
    if type(name) is not str or len(name) > 512:
        return None
    if name != name.strip() or name != name.lower():
        return None
    cleaned = unicodedata.normalize("NFKC", name).strip()
    if not cleaned or len(cleaned) > 512 or _SECRET.search(cleaned) or any(marker in cleaned.lower() for marker in ("sk_live_", "eyj")) or any(unicodedata.category(ch).startswith("C") for ch in cleaned):
        return None
    import urllib.parse
    skeleton = re.sub(r"[^a-z0-9]+", "", urllib.parse.unquote(cleaned).lower())
    if any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj")):
        return None
    if skeleton in ("token", "key", "auth", "pwd"):
        return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in cleaned):
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return cleaned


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
    try:
        items = list(checks.items()) if type(checks) is dict and len(checks) <= 1000 else None
    except Exception:
        items = None
    if not items:
        return {"invalid": {"state": "unavailable", "required": True,
                "reason_code": "invalid_checks", "reason": "checks must be a non-empty mapping"}}
    try:
        reasons = dict(reasons.items()) if type(reasons) is dict else {}
    except Exception:
        reasons = {}
    report: dict[str, dict[str, Any]] = {}
    for name, ok in items:
        cleaned = _clean_name(name)
        if cleaned is None:
            report["invalid"] = {"state": "unavailable", "required": True,
                "reason_code": "invalid_dependency_name", "reason": "invalid dependency name"}
            continue
        name = cleaned
        if name in report:
            report[name] = {"state": "unavailable", "required": True,
                "reason_code": "duplicate_dependency", "reason": "duplicate dependency name"}
            continue
        if ok is True:
            report[name] = {
                "state": "available",
                "required": True,
                "reason_code": "ok",
                "reason": "dependency probe passed",
            }
        else:
            report[name] = {
                "state": "unavailable",
                "required": True,
                "reason_code": "dependency_unavailable",
                "reason": f"required dependency '{name}' is unavailable",
            }
    return report


def _finding_field(finding: Any, name: str) -> Any:
    try:
        if isinstance(finding, dict):
            return dict(finding.items()).get(name)
        return getattr(finding, name, None)
    except Exception:
        return None


def finding_evidence_class(finding: Any) -> str:
    """Classify one finding: simulated | verified | recorded_unverified.

    Simulated/synthetic origin wins over every other label, including a
    ``verified`` status: a simulated finding stays simulated. Verified
    requires BOTH an observed origin and a verified status; anything
    else (including unclassified origin) is recorded but unverified.
    """
    def _txt(v):
        return v.strip().lower() if type(v) is str else ""
    origin = _txt(_finding_field(finding, "evidence_origin"))
    data_source = _txt(_finding_field(finding, "data_source"))
    if (
        origin in _SIMULATED_ORIGINS
        or data_source in _SIMULATED_ORIGINS
        or _finding_field(finding, "simulated") not in (None, False, 0, "false", "False", "")
    ):
        return "simulated"
    status = _finding_field(finding, "status")
    raw_status = getattr(status, "value", status)
    status_value = raw_status.strip().lower() if type(raw_status) is str else ""
    if origin == "observed" and status_value == "verified":
        return "verified"
    return "recorded_unverified"


def finding_counts(findings: Any) -> dict[str, int]:
    """Status-level counts with simulated findings kept out of verified."""
    counts = {"total": 0, "verified": 0, "simulated": 0, "recorded_unverified": 0}
    if type(findings) not in (list, tuple) or len(findings) > 100000:
        return counts
    items = findings
    for finding in items:
        counts["total"] += 1
        counts[finding_evidence_class(finding)] += 1
    return counts


@dataclass(frozen=True, slots=True)
class HealthReport:
    def __post_init__(self):
        object.__setattr__(self, "security_assurance", SECURITY_ASSURANCE_NOT_CLAIMED)
        object.__setattr__(self, "ok", type(self.checks) is dict and bool(self.checks) and all(v is True for v in self.checks.values()))
    ok: bool
    checks: dict[str, bool]
    generated_at: float
    dependency_reasons: dict[str, dict[str, Any]] = field(default_factory=dict)
    evidence_class: str = "local_readiness_checks"
    security_assurance: str = SECURITY_ASSURANCE_NOT_CLAIMED


class FailClosedHealth:
    __slots__ = ()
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
            all(v is True for v in checks.values()),
            checks,
            time.time(),
            dependency_reasons=dependency_report(checks),
        )
