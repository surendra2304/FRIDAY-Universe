"""Leave an unsupported finding unverified (UTP-155)."""
from __future__ import annotations
from datetime import datetime, timezone

REQUIRED = ("id", "evidence", "source", "observed_at")


def assess_finding(record: dict) -> dict:
    if not isinstance(record, dict):
        return {"id": None, "status": "unverified", "verified": False,
                "missing": list(REQUIRED) + ["non_mapping_record"]}
    record_id = record.get("id").strip() if isinstance(record.get("id"), str) and record.get("id").strip() else None
    missing = [k for k in REQUIRED if not isinstance(record.get(k), str) or not record.get(k).strip()]
    simulated = record.get("simulated", False)
    if simulated is True:
        return {"id": record_id, "status": "simulated", "verified": False,
                "missing": missing + ["non_simulated_evidence"]}
    reasons = list(missing)
    if simulated is not False:
        reasons.append("non_simulated_evidence")
    if record.get("eligible") is not True:
        reasons.append("eligibility")
    if "observed_at" not in missing:
        try:
            observed = datetime.fromisoformat(record["observed_at"].strip().replace("Z", "+00:00"))
            if observed.tzinfo is None or observed.utcoffset() is None:
                reasons.append("observed_at_naive")
            elif observed > datetime.now(timezone.utc):
                reasons.append("observed_at_future")
        except ValueError:
            reasons.append("observed_at_invalid")
    if reasons:
        return {"id": record_id, "status": "unverified", "verified": False,
                "missing": reasons}
    return {"id": record_id, "status": "fixture_verified", "verified": True,
            "missing": []}
