"""UTP-064: interval coverage from observed outcomes only.

Coverage is computed exclusively from records that carry an observed
outcome. Unresolved records (observed is None) are excluded and never
scored; the forecast value is never substituted as its own observed
outcome. With zero eligible observations the report is
``insufficient_data`` — unknown coverage is never labelled as zero
observed misses or 0% coverage.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping


def interval_coverage_report(
    records: Iterable[Mapping[str, Any]],
    *,
    interval_level_pct: float = 90,
    provenance: str = "observed_outcomes_only",
) -> dict[str, Any]:
    """Coverage report over forecast records.

    Each record: ``lower``, ``upper``, optional ``prediction``, and
    ``observed`` (None/missing = unresolved, excluded). Replay of the
    same inputs yields an identical report (pure function).
    """
    eligible = 0
    covered = 0
    unresolved = 0
    for record in records or []:
        observed = record.get("observed", record.get("observed_value"))
        if observed is None:
            unresolved += 1
            continue
        lower = record.get("lower", record.get("range_lower"))
        upper = record.get("upper", record.get("range_upper"))
        if lower is None or upper is None:
            unresolved += 1
            continue
        eligible += 1
        if float(lower) <= float(observed) <= float(upper):
            covered += 1
    if eligible == 0:
        return {
            "status": "insufficient_data",
            "eligible_observed": 0,
            "covered": 0,
            "unresolved": unresolved,
            "coverage_fraction": None,
            "coverage_pct": None,
            "interval_level_pct": interval_level_pct,
            "provenance": provenance,
            "summary": (
                "Insufficient data: no eligible observed outcomes, so "
                f"{interval_level_pct}% interval coverage is unknown "
                "(not zero observed misses)."
            ),
        }
    fraction = covered / eligible
    return {
        "status": "measured",
        "eligible_observed": eligible,
        "covered": covered,
        "unresolved": unresolved,
        "coverage_fraction": fraction,
        "coverage_pct": fraction * 100,
        "interval_level_pct": interval_level_pct,
        "provenance": provenance,
        "summary": (
            f"{covered} of {eligible} observed outcomes fell inside the "
            f"{interval_level_pct}% interval ({fraction * 100:.4g}% "
            f"coverage, provenance: {provenance})."
        ),
    }
