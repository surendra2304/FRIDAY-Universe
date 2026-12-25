"""UTP-157: decision sensitivity from the whole weighted matrix."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.decision_sensitivity import measure_sensitivity


def test_single_positive_weight_criterion_score_unchanged():
    result = measure_sensitivity({"a": {"c1": 7.0}, "b": {"c1": 3.0}},
                                 {"c1": 2.0})
    assert result["original_winner"] == "a"
    assert result["base_scores"] == {"a": 7.0, "b": 3.0}
    for scenario in result["scenarios"]:
        assert scenario["scores"] == {"a": 7.0, "b": 3.0}
        assert scenario["winner_changed"] is False
    assert result["largest_original_winner_shift"] == 0.0


def test_stable_two_criterion_no_winner_change():
    result = measure_sensitivity(
        {"a": {"c1": 10.0, "c2": 10.0}, "b": {"c1": 0.0, "c2": 0.0}},
        {"c1": 0.6, "c2": 0.4})
    assert result["original_winner"] == "a"
    assert len(result["scenarios"]) == 4
    assert all(not s["winner_changed"] for s in result["scenarios"])
    assert {s["scenario"] for s in result["scenarios"]} == {
        "c1_decrease", "c1_increase", "c2_decrease", "c2_increase"}


def test_flip_decrease_changes_winner_increase_does_not():
    result = measure_sensitivity(
        {"a": {"c1": 10.0, "c2": 0.0}, "b": {"c1": 0.0, "c2": 9.0}},
        {"c1": 0.6, "c2": 0.4})
    assert result["original_winner"] == "a"
    by_name = {s["scenario"]: s for s in result["scenarios"]}
    assert by_name["c1_decrease"]["winner"] == "b"
    assert by_name["c1_decrease"]["winner_changed"] is True
    assert by_name["c1_increase"]["winner"] == "a"
    assert by_name["c1_increase"]["winner_changed"] is False
    # Largest shift of original winner a: c1 decrease 6.0 -> 30/7.
    assert abs(result["largest_original_winner_shift"]
               - abs(30 / 7 - 6.0)) < 1e-9
    assert by_name["c1_decrease"]["original_winner_shift"] == \
        result["largest_original_winner_shift"]


def test_invalid_matrix_typed_value_error():
    cases = [
        ({"a": {"x": 1}}, {"x": float("nan")}),
        ({"a": {"x": float("inf")}}, {"x": 1}),
        ({"a": {"x": 10**400}}, {"x": 1}),
        ({"a": {"x": True}}, {"x": 1}),
        ({"a": {"x": "1"}}, {"x": 1}),
        ({"a": {}}, {"x": 1}),
        ([], {"x": 1}),
    ]
    for options, weights in cases:
        try:
            measure_sensitivity(options, weights)
        except ValueError:
            continue
        raise AssertionError((options, weights))


def test_m16_extreme_weights_and_scores_finite():
    import math
    result = measure_sensitivity(
        {"a": {"x": 1, "y": 0}, "b": {"x": 0, "y": 0}},
        {"x": 1e308, "y": 1e308})
    assert all(math.isfinite(v) for v in result["base_scores"].values())
    assert result["base_scores"]["a"] == 0.5
    assert measure_sensitivity({"a": {"x": 1e308}}, {"x": 1e308})["base_scores"]["a"] == 1e308
    assert measure_sensitivity({"a": {"x": 1}}, {"x": 5e-324})["base_scores"]["a"] == 1
