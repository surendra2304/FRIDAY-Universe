"""UTP-214: explain fixture routing from actual evaluated inputs.

Every record reports request class, selected or rejected model,
version and an evidence-backed reason code derived only from the
candidate inputs. Same inputs yield same ordering and reason codes.
Missing capability abstains. Quality counts are separate from
routing counts; a model is never credited just for being selected,
and omitted cases never become successes. Malformed candidates are
typed-rejected, never crash; capabilities require exact membership
in a real collection (a string never substring-matches); non-finite
or non-numeric scores are rejected, never selected.
"""

from __future__ import annotations

import math
from typing import Any, Iterable, Mapping


def _valid_score(score: Any) -> bool:
    return (isinstance(score, (int, float))
            and not isinstance(score, bool)
            and math.isfinite(score))


def explain(request_class: str, required_capability: str,
            candidates: Iterable[dict[str, Any]]) -> dict[str, Any]:
    if isinstance(candidates, (str, bytes, Mapping)) or candidates is None:
        candidates = [candidates]
    try:
        candidates = list(candidates)
    except TypeError:
        candidates = [candidates]
    evaluated = []
    for candidate in candidates:
        if not isinstance(candidate, Mapping):
            evaluated.append({
                "request_class": request_class, "model": None,
                "version": None, "score": None,
                "evidence": {"capabilities": [], "healthy": False},
                "reason": "malformed_candidate", "selected": False})
            continue
        model = candidate.get("model")
        version = candidate.get("version")
        caps = candidate.get("capabilities")
        if isinstance(caps, (list, tuple, set, frozenset)):
            cap_list = sorted({c.strip() for c in caps
                               if isinstance(c, str) and c.strip()})
        else:
            cap_list = []
        healthy = candidate.get("healthy") is True
        if not isinstance(model, str) or not model.strip() \
                or not isinstance(version, str) or not version.strip():
            reason = "malformed_candidate"
        elif required_capability not in cap_list:
            reason = "missing_capability"
        elif not healthy:
            reason = "unhealthy"
        elif not _valid_score(candidate.get("score")):
            reason = "invalid_score"
        else:
            reason = "eligible"
        evaluated.append({
            "request_class": request_class,
            "model": model.strip() if isinstance(model, str) else None,
            "version": version.strip() if isinstance(version, str) else None,
            "score": candidate.get("score") if reason == "eligible" else None,
            "evidence": {"capabilities": cap_list, "healthy": healthy},
            "reason": reason,
            "selected": False,
        })
    eligible = [row for row in evaluated if row["reason"] == "eligible"]
    eligible.sort(key=lambda row: (-row["score"], row["model"]))
    if eligible:
        eligible[0]["selected"] = True
        eligible[0]["reason"] = "highest_score_eligible"
        for row in eligible[1:]:
            row["reason"] = "lower_score_eligible"
    ordering = [row["model"] for row in eligible] + [
        row["model"] for row in evaluated if row["reason"] not in
        ("highest_score_eligible", "lower_score_eligible")]
    return {"request_class": request_class,
            "abstained": not eligible,
            "selected_model": eligible[0]["model"] if eligible else None,
            "ordering": ordering,
            "records": evaluated,
            "routing_counts": {"evaluated": len(evaluated),
                               "selected": 1 if eligible else 0},
            "quality_counts": {"credited": 0}}
