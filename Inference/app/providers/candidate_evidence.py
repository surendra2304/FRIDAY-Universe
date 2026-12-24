"""UTP-098: comparable evidence before admitting a candidate model.

A candidate is eligible to be presented for approval only with
comparable evidence: model id, fixture version matching the recorded
baseline, the required number of graded examples, actual serve status
``served``, and every declared capability required for its supported
classes. Missing capability or unavailable observation stays
unqualified with explicit reasons and never changes the catalogue.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping


def assess_candidate_evidence(
    result: Mapping[str, Any],
    *,
    baseline_fixture_version: str,
    required_graded_examples: int,
    required_capabilities: Iterable[str] = (),
) -> dict[str, Any]:
    reasons: list[str] = []
    model_id = result.get("model_id")
    fixture_version = result.get("fixture_version")
    graded = result.get("graded_examples")
    serve_status = result.get("serve_status")
    declared = set(result.get("declared_capabilities") or [])
    if not model_id:
        reasons.append("missing_model_id")
    if not fixture_version:
        reasons.append("missing_fixture_version")
    elif fixture_version != baseline_fixture_version:
        reasons.append("fixture_version_mismatch")
    if graded is None:
        reasons.append("missing_graded_count")
    elif int(graded) < required_graded_examples:
        reasons.append("insufficient_graded_examples")
    if serve_status is None:
        reasons.append("observation_unavailable")
    elif serve_status != "served":
        reasons.append(f"not_served:{serve_status}")
    missing_caps = sorted(set(required_capabilities) - declared)
    if missing_caps:
        reasons.append("missing_capability:" + ",".join(missing_caps))
    eligible = not reasons
    return {
        "model_id": model_id,
        "fixture_version": fixture_version,
        "graded_examples": graded,
        "serve_status": serve_status,
        "status": "eligible_for_approval" if eligible else "unqualified",
        "eligible": eligible,
        "reasons": reasons,
        "catalogue_unchanged": True,
    }
