"""UTP-275: malformed decision scores refused pre-mutation."""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from cortex.decision.score_guard import DecisionMatrix


def _matrix():
    matrix = DecisionMatrix(choices=["fixture-a", "fixture-b"],
                            criteria=["quality"])
    matrix.set_score(choice="fixture-a", criterion="quality", value=8)
    matrix.set_score(choice="fixture-b", criterion="quality", value=5)
    return matrix


def test_finite_matrix_recommends_expected():
    result = _matrix().recommend()
    assert result["status"] == "recommended"
    assert result["choice"] == "fixture-a"


def test_malformed_refused_good_value_unchanged():
    matrix = _matrix()
    for bad in ("8", True, None, [8]):
        result = matrix.set_score(choice="fixture-a",
                                  criterion="quality", value=bad)
        assert result["accepted"] is False
        assert result["reason"] == "malformed_score"
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_non_finite_and_unknown_refused():
    matrix = _matrix()
    for bad in (math.inf, -math.inf, math.nan):
        result = matrix.set_score(choice="fixture-a",
                                  criterion="quality", value=bad)
        assert result["reason"] == "non_finite_score"
    unknown = matrix.set_score(choice="fixture-a",
                               criterion="nope", value=1)
    assert unknown["reason"] == "unknown_criterion"
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_missing_cell_remains_missing():
    matrix = DecisionMatrix(choices=["fixture-a", "fixture-b"],
                            criteria=["quality"])
    matrix.set_score(choice="fixture-a", criterion="quality", value=8)
    result = matrix.recommend()
    assert result["status"] == "incomplete"
    assert result["missing"] == [("fixture-b", "quality")]
    assert matrix.get_score("fixture-b", "quality") is None


def test_huge_int_refused_not_raised():
    matrix = _matrix()
    result = matrix.set_score(choice="fixture-a",
                              criterion="quality", value=10 ** 400)
    assert result["accepted"] is False
    assert result["reason"] == "non_finite_score"
    assert matrix.get_score("fixture-a", "quality") == 8.0


def test_large_finite_scores_total_overflow_refused():
    matrix = DecisionMatrix(choices=["a"], criteria=["x", "y"])
    matrix.set_score(choice="a", criterion="x", value=1e308)
    matrix.set_score(choice="a", criterion="y", value=1e308)
    out = matrix.recommend()
    assert out["status"] == "incomplete"
    assert out["choice"] is None
    assert out["reason"] == "non_finite_total"



def test_m16_nan_score():
    from cortex.decision.score_guard import DecisionMatrix
    m=DecisionMatrix(choices=["a"],criteria=["k"])
    assert m.set_score(choice="a",criterion="k",value=float("nan"))["accepted"] is False


def test_m16_blank_choice_and_bare_string_rejected():
    import pytest
    for kwargs in ({"choices": "ab", "criteria": ["k"]},
                   {"choices": [" "], "criteria": ["k"]},
                   {"choices": ["a"], "criteria": "k"}):
        with pytest.raises(ValueError):
            DecisionMatrix(**kwargs)
    matrix = DecisionMatrix(choices=[" a "], criteria=[" k "])
    assert matrix.set_score(choice="a", criterion="k", value=1)["accepted"]
