"""Register a measured target without inventing provenance (UTP-123)."""
from __future__ import annotations
import copy, math, re, unicodedata
REQUIRED = ("source", "cadence", "units", "coverage")
def _s(v):
    if type(v) is not str:
        return None
    if v != v.strip():
        return None
    v = v.strip()
    if not v or len(v) > 512 or not v.isascii():
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in v):
        return None
    return v


_SOURCE = re.compile(r"^[a-z0-9][a-z0-9._/-]{0,127}$")
_CADENCES = {"hourly", "daily", "weekly", "monthly"}
class MeasuredTargetRegistry:
    def __init__(self):
        self._targets = {}
    def register(self, *, target_id: str, source=None, cadence=None,
                 units=None, coverage=None, observations=None) -> dict:
        tid = _s(target_id)
        meta = {k: _s(v) for k, v in {"source": source, "cadence": cadence, "units": units, "coverage": coverage}.items()}
        missing = [k for k in REQUIRED if not meta[k]]
        if meta["source"] and not _SOURCE.match(meta["source"]):
            missing.append("source")
        if meta["cadence"] and meta["cadence"] not in _CADENCES:
            missing.append("cadence")
        if tid is None or missing:
            return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": missing or ["target_id"], "measured": False, "abstained": True}
        if tid in self._targets:
            return {"status": "rejected_duplicate", "target_id": tid, "measured": False, "abstained": True}
        if not observations or not isinstance(observations, (list, tuple)):
            return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
        obs = []
        for v in observations or []:
            if type(v) not in (int, float) or v < 0:
                return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
            try:
                if not math.isfinite(float(v)):
                    return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
            except OverflowError:
                return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
            obs.append(v)
        record = {"target_id": tid, **meta, "observations": obs, "measured": True}
        self._targets[tid] = record
        return {"status": "registered", **copy.deepcopy(record), "abstained": False}
    def request(self, target_id: str) -> dict:
        tid = _s(target_id)
        record = self._targets.get(tid) if tid else None
        if record is None:
            return {"status": "unavailable", "target_id": tid, "measured": False, "observations": []}
        return {"status": "ok", **copy.deepcopy(record)}
