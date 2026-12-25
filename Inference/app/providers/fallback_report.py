"""UTP-270: report observed fallback behavior, claim nothing unavailable.

Offline fake-endpoint fixture. Each case reports its actual route,
timing and availability as observed. A missing completion yields no
compression or budget metric at all -- the metric is ``None`` with an
explicit unavailable reason, never fabricated from a passing fallback
case. Declared defaults are verified only against the exact config
revision they were pinned to; a different revision is reported as a
mismatch, not silently accepted. No real provider secrets or traffic.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence


def report_case(case: Mapping[str, Any]) -> dict[str, Any]:
    completed = bool(case.get("completed"))
    return {
        "case_id": case.get("case_id"),
        "route": case.get("route"),
        "timing_ms": case.get("timing_ms") if completed else None,
        "available": bool(case.get("available")),
        "completed": completed,
        "compression_metric": (
            case.get("compression_metric") if completed else None),
        "metric_state": "observed" if completed else "unavailable",
    }


def verify_defaults(
    manifest: Mapping[str, Any], *, config_revision: str,
) -> dict[str, Any]:
    match = manifest.get("config_revision") == config_revision
    return {
        "defaults_verified": match,
        "config_revision": config_revision,
        "manifest_revision": manifest.get("config_revision"),
        "defaults": dict(manifest.get("defaults") or {}) if match else None,
    }


def fallback_report(
    cases: Sequence[Mapping[str, Any]],
    *,
    manifest: Mapping[str, Any],
    config_revision: str,
) -> dict[str, Any]:
    return {
        "cases": [report_case(c) for c in cases],
        "defaults": verify_defaults(
            manifest, config_revision=config_revision),
        "comparison_claimed": False,
    }
