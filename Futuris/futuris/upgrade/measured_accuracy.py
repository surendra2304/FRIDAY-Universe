"""UTP-199: self-graded forecasts stay out of measured accuracy.

Only an independently measured (verified observed) outcome
contributes to reported measured accuracy. Synthetic self-assessment,
missing outcome and claimed-without-source remain visible with
reasons and no made-up scores. Resubmission cannot change provenance
or totals. Zero measured rows is insufficient data, never a good
result. Offline fixture only; no real outcome table.
"""

from __future__ import annotations

from typing import Any, Iterable

REASONS = {
    "self_assessed": "synthetic_self_assessment_not_measured",
    "missing": "outcome_missing",
    "unsourced": "claimed_outcome_no_source",
}


def census(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    seen: dict[str, dict[str, Any]] = {}
    for row in rows or []:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            continue
        seen.setdefault(row["id"].strip(), row)
    measured = [row for row in seen.values()
                if isinstance(row.get("provenance"),str) and row["provenance"].strip()=="verified_observed"]
    excluded = []
    for row in seen.values():
        provenance = row.get("provenance")
        if isinstance(provenance, str) and provenance.strip() == "verified_observed":
            continue
        category = provenance.strip() if isinstance(provenance, str) else None
        excluded.append({"id": row["id"].strip(), "category": category,
                         "reason": REASONS.get(category, "not_independently_measured"),
                         "score": None})
    if not measured:
        return {"status": "insufficient_data", "measured_accuracy": None,
                "measured_count": 0, "excluded": excluded}
    accuracy = sum(1 for row in measured if row.get("correct") is True) / len(measured)
    return {"status": "measured", "measured_accuracy": accuracy,
            "measured_count": len(measured), "excluded": excluded}

