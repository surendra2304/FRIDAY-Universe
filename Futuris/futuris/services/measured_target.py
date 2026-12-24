"""Register a measured target without inventing provenance (UTP-123).

Gap this closes: a target could be marked measured with missing
source/unit metadata, and unavailable observations generated as if
real.

Here registration requires source label, cadence, units and coverage;
incomplete metadata is rejected/abstained, never measured. Valid
results preserve provenance exactly and only known observations are
returned. Disposable registry, synthetic fixture only.
"""

from __future__ import annotations

REQUIRED = ("source", "cadence", "units", "coverage")


class MeasuredTargetRegistry:
    def __init__(self):
        self._targets = {}

    def register(self, *, target_id: str, source=None, cadence=None,
                 units=None, coverage=None, observations=None) -> dict:
        meta = {"source": source, "cadence": cadence,
                "units": units, "coverage": coverage}
        missing = [k for k in REQUIRED if not meta[k]]
        if missing:
            return {"status": "rejected_incomplete_metadata",
                    "target_id": target_id, "missing": missing,
                    "measured": False, "abstained": True}
        record = {"target_id": target_id, **meta,
                  "observations": list(observations or []),
                  "measured": True}
        self._targets[target_id] = record
        return {"status": "registered", **record, "abstained": False}

    def request(self, target_id: str) -> dict:
        record = self._targets.get(target_id)
        if record is None:
            return {"status": "unavailable", "target_id": target_id,
                    "measured": False, "observations": []}
        return {"status": "ok", **record}
