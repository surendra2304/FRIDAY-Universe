"""Leave an unsupported finding unverified (UTP-155).

Gap this closes: a finding could receive a verified label from
incomplete or simulated evidence.

Here only a complete eligible mock record gets the fixture
verification label; incomplete/simulated evidence stays
unverified/simulated with explicit missing reasons.
"""

from __future__ import annotations

REQUIRED = ("id", "evidence", "source", "observed_at")


def assess_finding(record: dict) -> dict:
    missing = [k for k in REQUIRED if not record.get(k)]
    if record.get("simulated"):
        return {"id": record.get("id"), "status": "simulated",
                "verified": False,
                "missing": missing + ["non_simulated_evidence"]}
    if missing or not record.get("eligible"):
        reasons = list(missing)
        if not record.get("eligible"):
            reasons.append("eligibility")
        return {"id": record.get("id"), "status": "unverified",
                "verified": False, "missing": reasons}
    return {"id": record["id"], "status": "fixture_verified",
            "verified": True, "missing": []}
