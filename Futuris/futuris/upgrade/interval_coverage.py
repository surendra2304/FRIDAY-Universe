"""UTP-064: interval coverage from observed outcomes only.

Coverage is computed exclusively from records that carry an observed
outcome. Unresolved records (observed is None) are excluded and never
scored; the forecast value is never substituted as its own observed
outcome. With zero eligible observations the report is
``insufficient_data`` — unknown coverage is never labelled as zero
observed misses or 0% coverage.

Validation (TP3 fix): lower/upper/observed must be finite real
numbers. Bool, NaN, inf, malformed (str/list/dict/etc.) and
oversized values are invalid: the record is unresolved/excluded,
never eligible, and never crashes the report.
"""

from __future__ import annotations

import math, re, unicodedata
from decimal import Decimal
from fractions import Fraction
from typing import Any, Iterable, Mapping

_MAX_ABS = 1e308


def _finite_real(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal, Fraction)):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    if not math.isfinite(number) or abs(number) > _MAX_ABS:
        return None
    return number


def interval_coverage_report(
    records: Iterable[Mapping[str, Any]],
    *,
    interval_level_pct: float = 90,
    provenance: str = "observed_outcomes_only",
) -> dict[str, Any]:
    """Coverage report over forecast records.

    Each record: ``lower``, ``upper``, optional ``prediction``, and
    ``observed`` (None/missing = unresolved, excluded). Replay of the
    same inputs yields an identical report (pure function). Invalid
    records are unresolved/excluded and never crash the report.
    """
    level = _finite_real(interval_level_pct)
    prov_ok = type(provenance) is str and provenance == provenance.strip() and provenance.strip() and len(provenance) <= 512 and not any(marker in provenance.lower() for marker in ("sk_live_", "eyj")) and not re.search(r"(secret|token|password|api[_-]?key)", provenance, re.I) and not any(unicodedata.category(ch).startswith("C") for ch in provenance)
    if prov_ok:
        try:
            provenance.encode("utf-8")
        except UnicodeEncodeError:
            prov_ok = False
    if level is None or not 0 < level < 100 or not prov_ok:
        return {"status": "invalid_request", "eligible_observed": 0,
                "covered": 0, "unresolved": 0, "coverage_fraction": None,
                "coverage_pct": None, "interval_level_pct": None,
                "provenance": None,
                "summary": "Invalid interval level or provenance."}
    interval_level_pct = level
    provenance = provenance.strip()
    eligible = 0
    covered = 0
    unresolved = 0
    if type(records) not in (list, tuple) or len(records) > 100000:
        return {"status": "invalid_request", "eligible_observed": 0,
                "covered": 0, "unresolved": 0, "coverage_fraction": None,
                "coverage_pct": None, "interval_level_pct": None,
                "provenance": None, "summary": "Invalid records."}
    for record in records:
        if type(record) is not dict:
            unresolved += 1
            continue
        try:
            record = dict(record.items())
        except Exception:
            unresolved += 1
            continue
        observed = _finite_real(
            record.get("observed", record.get("observed_value")))
        lower = _finite_real(record.get("lower", record.get("range_lower")))
        upper = _finite_real(record.get("upper", record.get("range_upper")))
        if observed is None or lower is None or upper is None or lower > upper:
            unresolved += 1
            continue
        eligible += 1
        if lower <= observed <= upper:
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
