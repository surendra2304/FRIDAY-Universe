"""UTP-098: comparable evidence before admitting a candidate model."""

from app.providers.candidate_evidence import assess_candidate_evidence

BASE = dict(baseline_fixture_version="fixture-v3",
            required_graded_examples=20,
            required_capabilities=["chat", "tools"])
GOOD = {"model_id": "candidate-a", "fixture_version": "fixture-v3",
        "graded_examples": 20, "serve_status": "served",
        "declared_capabilities": ["chat", "tools"]}


def test_fully_supported_candidate_eligible():
    result = assess_candidate_evidence(GOOD, **BASE)
    assert result["eligible"] is True
    assert result["status"] == "eligible_for_approval"
    assert result["model_id"] == "candidate-a"
    assert result["fixture_version"] == "fixture-v3"
    assert result["graded_examples"] == 20
    assert result["serve_status"] == "served"


def test_unsupported_and_incomplete_unqualified_catalogue_unchanged():
    unsupported = {**GOOD, "model_id": "candidate-b",
                   "declared_capabilities": ["chat"]}
    result = assess_candidate_evidence(unsupported, **BASE)
    assert result["eligible"] is False
    assert result["status"] == "unqualified"
    assert any(r.startswith("missing_capability") for r in result["reasons"])
    assert result["catalogue_unchanged"] is True

    unavailable = {**GOOD, "serve_status": None}
    result = assess_candidate_evidence(unavailable, **BASE)
    assert result["eligible"] is False
    assert "observation_unavailable" in result["reasons"]

    mismatched = {**GOOD, "fixture_version": "fixture-v2",
                  "graded_examples": 5}
    result = assess_candidate_evidence(mismatched, **BASE)
    assert result["eligible"] is False
    assert "fixture_version_mismatch" in result["reasons"]
    assert "insufficient_graded_examples" in result["reasons"]
