"""UTP-214: deterministic routing explanation."""

import math

from app.providers.routing_explanation import explain

CANDIDATES = [
    {"model": "model-a", "version": "v1", "score": 10,
     "capabilities": ["chat"], "healthy": True},
    {"model": "model-b", "version": "v2", "score": 20,
     "capabilities": ["chat"], "healthy": True},
    {"model": "model-c", "version": "v1", "score": 99,
     "capabilities": ["vision"], "healthy": True},
]


def test_explanation_deterministic_and_separate_counts():
    first = explain("chat", "chat", CANDIDATES)
    second = explain("chat", "chat", CANDIDATES)
    assert first == second
    assert first["selected_model"] == "model-b"
    assert first["ordering"][:2] == ["model-b", "model-a"]
    records = {r["model"]: r for r in first["records"]}
    assert records["model-c"]["reason"] == "missing_capability"
    assert records["model-b"]["version"] == "v2"
    assert records["model-b"]["evidence"]["healthy"] is True
    assert first["quality_counts"] == {"credited": 0}
    assert first["routing_counts"] == {"evaluated": 3, "selected": 1}


def test_missing_capability_abstains():
    result = explain("audio", "audio", CANDIDATES)
    assert result["abstained"] is True
    assert result["selected_model"] is None


def test_malformed_candidates_typed_rejected_no_crash():
    bad = [None, "x", 42, {}, {"model": "m"},
           {"model": "m", "version": "v", "score": 1,
            "capabilities": ["chat"], "healthy": True}]
    result = explain("chat", "chat", bad)
    assert result["selected_model"] == "m"
    reasons = [r["reason"] for r in result["records"]]
    assert reasons.count("malformed_candidate") == 5


def test_string_capabilities_never_substring_match():
    cand = [{"model": "m", "version": "v", "score": 5,
             "capabilities": "chat", "healthy": True}]
    result = explain("chat", "chat", cand)
    assert result["abstained"] is True
    assert result["records"][0]["reason"] == "missing_capability"
    cand[0]["capabilities"] = ["chatty"]
    assert explain("chat", "chat", cand)["abstained"] is True


def test_non_finite_scores_rejected_never_selected():
    for score in (math.nan, math.inf, -math.inf, "9", True, None):
        cand = [{"model": "m", "version": "v", "score": score,
                 "capabilities": ["chat"], "healthy": True}]
        result = explain("chat", "chat", cand)
        assert result["abstained"] is True, score
        assert result["records"][0]["reason"] == "invalid_score", score
