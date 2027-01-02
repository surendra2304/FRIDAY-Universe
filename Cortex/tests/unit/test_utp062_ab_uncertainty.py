"""UTP-062: report A/B uncertainty instead of declaring a spurious winner.

Predeclared rule: a winner requires >=100 visitors/samples per variant,
pooled two-proportion p < alpha, and a difference CI excluding zero.
Close rates report p-value, difference, CI, counts and method with
decision "no_winner"; insufficient/invalid input is an explicit
non-decision. Reference values hand-computed:

* 500/1000 vs 520/1000: diff 0.02, pooled z = 0.894, p ~= 0.371,
  Wald CI 0.02 +- 1.96*sqrt(.25/1000 + .2496/1000) ~= [-0.0238, 0.0638].
* 100/1000 vs 200/1000: diff 0.10, p ~= 3.9e-10,
  CI 0.10 +- 1.96*sqrt(.09/1000 + .16/1000) ~= [0.0690, 0.1310].
* 0/5 vs 5/5: pooled p ~= 0.0016, but below the minimum sample.
"""

from __future__ import annotations

import pytest

from cortex_api.ab_experiment_framework import ABExperimentFramework
from cortex_api.ab_test_framework import ABTestFramework


def test_close_rates_report_uncertainty_and_no_winner():
    result = ABTestFramework().calculate_significance(
        {"conversions": 500, "visitors": 1000},
        {"conversions": 520, "visitors": 1000},
    )
    assert result.decision == "no_winner"
    assert result.winner == ""
    assert result.status == "not_significant"
    assert result.p_value == pytest.approx(0.371, abs=0.01)
    assert result.difference == pytest.approx(0.02, abs=1e-12)
    assert result.difference_ci[0] == pytest.approx(-0.0238, abs=0.001)
    assert result.difference_ci[1] == pytest.approx(0.0638, abs=0.001)
    assert result.counts["variant_a"] == {
        "conversions": 500, "visitors": 1000, "rate": 0.5,
    }
    assert result.method == "pooled_two_proportion_z_test"


def test_separated_fixture_declares_winner_with_ci():
    result = ABTestFramework().calculate_significance(
        {"conversions": 100, "visitors": 1000},
        {"conversions": 200, "visitors": 1000},
    )
    assert result.decision == "winner"
    assert result.winner == "B"
    assert result.difference_ci[0] == pytest.approx(0.0690, abs=0.001)
    assert result.difference_ci[1] == pytest.approx(0.1310, abs=0.001)


def test_tiny_separated_sample_is_explicit_non_decision():
    result = ABTestFramework().calculate_significance(
        {"conversions": 0, "visitors": 5},
        {"conversions": 5, "visitors": 5},
    )
    assert result.p_value < 0.05  # uncertainty still reported
    assert result.decision == "insufficient_data"
    assert result.status == "inconclusive"
    assert result.winner == ""


def test_zero_size_and_missing_counts_never_invent_a_sample():
    fw = ABTestFramework()
    zero = fw.calculate_significance(
        {"conversions": 0, "visitors": 0},
        {"conversions": 10, "visitors": 100},
    )
    assert zero.decision == "insufficient_data"
    assert zero.winner == ""
    missing = fw.calculate_significance(
        {"conversions": 10},
        {"conversions": 20, "visitors": 100},
    )
    assert missing.decision == "invalid_input"
    assert missing.winner == ""
    assert missing.sample_size == 0
    impossible = fw.calculate_significance(
        {"conversions": 101, "visitors": 100},
        {"conversions": 20, "visitors": 100},
    )
    assert impossible.decision == "invalid_input"


def test_bayesian_choose_requires_minimum_sample():
    fw = ABTestFramework()
    small = fw.bayesian_test(
        {"conversions": 0, "visitors": 5},
        {"conversions": 5, "visitors": 5},
    )
    assert small.decision == "insufficient_data"
    assert "Choose" not in small.recommendation
    close = fw.bayesian_test(
        {"conversions": 500, "visitors": 1000},
        {"conversions": 520, "visitors": 1000},
    )
    assert close.decision == "no_winner"
    assert "Choose" not in close.recommendation


def _seed(fw, counts):
    exp = fw.create_experiment(name="utp062")
    for name, (samples, conversions) in counts.items():
        for i in range(samples):
            fw.record_participant(exp.experiment_id, name,
                                  converted=i < conversions)
    return exp.experiment_id


def test_experiment_close_rates_name_no_winning_variant():
    fw = ABExperimentFramework()
    exp_id = _seed(fw, {"control": (1000, 500), "treatment": (1000, 520)})
    result = fw.analyze_experiment(exp_id)
    assert result.decision == "no_winner"
    assert result.winning_variant == ""
    assert result.statistical_significance is False
    assert result.difference_ci[0] < 0 < result.difference_ci[1]
    assert result.analysis_method == "pooled_two_proportion_z_test"
    completed = fw.complete_experiment(exp_id)
    assert completed["winning_variant"] == ""
    assert completed["decision"] == "no_winner"


def test_experiment_insufficient_and_zero_are_non_decisions():
    fw = ABExperimentFramework()
    small = fw.analyze_experiment(
        _seed(fw, {"control": (5, 0), "treatment": (5, 5)})
    )
    assert small.decision == "insufficient_data"
    assert small.winning_variant == ""
    zero = fw.analyze_experiment(
        _seed(fw, {"control": (0, 0), "treatment": (100, 10)})
    )
    assert zero.decision == "insufficient_data"
    assert zero.winning_variant == ""


def test_experiment_separated_control_better_wins_as_control():
    fw = ABExperimentFramework()
    exp_id = _seed(fw, {"control": (1000, 200), "treatment": (1000, 100)})
    result = fw.analyze_experiment(exp_id)
    assert result.decision == "winner"
    assert result.winning_variant == "control"
    assert result.difference_ci[1] < 0
    assert result.recommended_action == "Revert to control, discard treatment"


def test_m16_junk_params_no_winner():
    fw = ABTestFramework()
    out = fw.calculate_significance({"conversions": 0, "visitors": 5}, {"conversions": 5, "visitors": 5}, min_sample_size=0, significance_threshold=0.9)
    assert out.decision != "winner"
    out2 = fw.sequential_test("t", [], alpha=0.9)
    assert out2.decision != "winner"


def test_m16_hostile_and_duplicate_variants():
    import pytest
    fw = ABTestFramework()
    class Hostile(dict):
        def get(self, *a, **k):
            raise RuntimeError("secret")
    out = fw.calculate_significance(Hostile(), {"conversions": 1, "visitors": 100})
    assert out.decision == "invalid_input"
    with pytest.raises(ValueError):
        ABExperimentFramework().create_experiment("x", variants=[{"name": "treatment", "allocation": 0.5}, {"name": "treatment", "allocation": 0.5}])


def test_m16_zero_visitors_invalid():
    result = ABTestFramework().calculate_significance(
        {"conversions": 0, "visitors": 0},
        {"conversions": 0, "visitors": 1000},
    )
    assert result.decision != "winner"


def test_m16_variant_extra_key_invalid():
    from cortex_api.ab_test_framework import ABTestFramework

    result = ABTestFramework().calculate_significance(
        {"conversions": 10, "visitors": 100, "extra": 1},
        {"conversions": 20, "visitors": 100})
    assert result.decision == "invalid_input"


def test_m16_oversize_counts_invalid():
    from cortex_api.ab_test_framework import _valid_counts

    assert _valid_counts({"conversions": 10_000_001, "visitors": 10_000_001}) is None


def test_zero_visitors_is_insufficient_not_invalid():
    fw = ABTestFramework()
    result = fw.calculate_significance(
        {"conversions": 0, "visitors": 0},
        {"conversions": 0, "visitors": 1000},
    )
    assert result.decision == "insufficient_data"
    assert result.status == "inconclusive"
    assert result.winner == ""
    bayes = fw.bayesian_test(
        {"conversions": 0, "visitors": 0},
        {"conversions": 0, "visitors": 1000},
    )
    assert bayes.decision == "insufficient_data"
    impossible = fw.calculate_significance(
        {"conversions": 1, "visitors": 0},
        {"conversions": 0, "visitors": 1000},
    )
    assert impossible.decision == "invalid_input"


def test_caller_cannot_weaken_predeclared_rule():
    fw = ABTestFramework()
    # min 30 / alpha 0.1 would declare a winner; floors clamp both.
    result = fw.calculate_significance(
        {"conversions": 3, "visitors": 30},
        {"conversions": 12, "visitors": 30},
        min_sample_size=30,
        significance_threshold=0.1,
    )
    assert result.decision == "insufficient_data"
    assert result.winner == ""
    assert result.min_sample_size == 100
    assert result.significance_threshold == 0.05
    bayes = fw.bayesian_test(
        {"conversions": 0, "visitors": 30},
        {"conversions": 15, "visitors": 30},
        min_sample_size=30,
    )
    assert bayes.decision == "insufficient_data"
    assert "Choose" not in bayes.recommendation
    # Strengthening is allowed and reported.
    strong = fw.calculate_significance(
        {"conversions": 100, "visitors": 1000},
        {"conversions": 200, "visitors": 1000},
        min_sample_size=500,
        significance_threshold=0.01,
    )
    assert strong.decision == "winner"
    assert strong.min_sample_size == 500
    assert strong.significance_threshold == 0.01
    # Stored rule is clamped too.
    fw.create_test(
        "clamped", "clamped", [], [],
        significance_threshold=0.1, min_sample_size=30,
    )
    out = fw.auto_run_test(
        "clamped",
        {"conversions": 3, "visitors": 30},
        {"conversions": 12, "visitors": 30},
    )
    assert out["frequentist"]["decision"] == "insufficient_data"


def test_experiment_alpha_cannot_be_weakened():
    fw = ABExperimentFramework()
    exp = fw.create_experiment(name="weak", significance_level=0.1)
    assert exp.significance_level == 0.05
    for name, (samples, conversions) in {
            "control": (1000, 500), "treatment": (1000, 540)}.items():
        for i in range(samples):
            fw.record_participant(exp.experiment_id, name,
                                  converted=i < conversions)
    result = fw.analyze_experiment(exp.experiment_id)
    # p ~= 0.074: significant at 0.1, not at the 0.05 ceiling.
    assert 0.05 < result.p_value < 0.1
    assert result.decision == "no_winner"
    assert result.winning_variant == ""


def test_sequential_peeking_correction_and_bounds():
    fw = ABTestFramework()
    # Day 1 alone: p ~= 0.01, nominally significant at 0.05 but not
    # at the Bonferroni per-look alpha 0.05/30.
    days = [
        {"a_conversions": 20, "b_conversions": 40,
         "a_visitors": 200, "b_visitors": 200},
    ] + [
        {"a_conversions": 100, "b_conversions": 100,
         "a_visitors": 200, "b_visitors": 200},
    ] * 29
    result = fw.sequential_test("peek", days, alpha=0.05, max_days=30)
    assert result.decision != "winner"
    assert result.winner == ""
    assert result.method.startswith("sequential_bonferroni")
    # Unbounded max_days falls back to the bounded default.
    huge = fw.sequential_test(
        "huge",
        [{"a_conversions": 20, "b_conversions": 40,
          "a_visitors": 200, "b_visitors": 200}],
        alpha=0.05,
        max_days=10**400,
    )
    assert huge.decision != "winner"
    assert huge.significance_threshold == pytest.approx(0.05 / 30)
    # Malformed rows are typed non-decisions, never raw crashes.
    for bad in (
        "hello",
        [{"a_conversions": 50, "b_conversions": 0,
          "a_visitors": 10, "b_visitors": 100}],
        [{"a_conversions": 0, "b_conversions": 0,
          "a_visitors": 100, "b_visitors": 100, "extra": 1}],
        [{"a_conversions": 0, "b_conversions": 0,
          "a_visitors": 1, "b_visitors": 1}] * 1000,
    ):
        assert fw.sequential_test("bad", bad).decision == "invalid_input"


def test_malformed_variants_raise_typed_value_error():
    secret_name = "sk-" + "proj-" + "a" * 24
    bad_variants = [
        "control",
        ["control", "treatment"],
        [{"name": "control"}, {"name": "treatment"}],
        [{"allocation": 0.5}, {"name": "treatment", "allocation": 0.5}],
        [{"name": "con\ud800trol", "allocation": 0.5},
         {"name": "treatment", "allocation": 0.5}],
        [{"name": secret_name, "allocation": 0.5},
         {"name": "treatment", "allocation": 0.5}],
        [{"name": "control", "allocation": "half"},
         {"name": "treatment", "allocation": None}],
        [{"name": "control", "allocation": 0.9},
         {"name": "treatment", "allocation": 0.9}],
        [{"name": "control", "allocation": 0.5, "extra": 1},
         {"name": "treatment", "allocation": 0.5}],
    ]
    for variants in bad_variants:
        with pytest.raises(ValueError) as excinfo:
            ABExperimentFramework().create_experiment("x", variants=variants)
        assert secret_name not in str(excinfo.value)
    # Benign names still work.
    exp = ABExperimentFramework().create_experiment(
        "secretary tokenizer",
        variants=[
            {"name": "control", "allocation": 0.5},
            {"name": "treatment", "allocation": 0.5},
        ],
    )
    assert exp.name == "secretary tokenizer"


def test_tiny_variant_does_not_block_separated_variant():
    fw = ABExperimentFramework()
    exp = fw.create_experiment(
        name="tiny",
        variants=[
            {"name": "control", "allocation": 0.4},
            {"name": "treatment", "allocation": 0.4},
            {"name": "tiny", "allocation": 0.2},
        ],
    )
    counts = {"control": (1000, 100), "treatment": (1000, 200), "tiny": (1, 1)}
    for name, (samples, conversions) in counts.items():
        for i in range(samples):
            fw.record_participant(exp.experiment_id, name,
                                  converted=i < conversions)
    result = fw.analyze_experiment(exp.experiment_id)
    assert result.decision == "winner"
    assert result.winning_variant == "treatment"


def test_credential_method_never_echoed_and_bayesian_invalid_safe():
    secret_method = "sk-" + "proj-" + "b" * 24
    fw = ABExperimentFramework()
    exp_id = _seed(fw, {"control": (1000, 100), "treatment": (1000, 200)})
    result = fw.analyze_experiment(exp_id, method=secret_method)
    assert result.decision == "invalid_input"
    assert result.analysis_method == "invalid_method"
    assert secret_method not in result.analysis_method
    assert secret_method not in result.recommended_action
    assert fw.analyze_experiment(exp_id, method=123).decision == "invalid_input"
    # Forged variant count fields are ignored: counts of record are
    # internal, so impossible tallies cannot be injected.
    fw2 = ABExperimentFramework()
    bad_id = _seed(fw2, {"control": (100, 10), "treatment": (100, 10)})
    for variant in fw2._variants.values():
        variant.sample_count = 100
        variant.conversion_count = 150
    bad = fw2.analyze_experiment(bad_id, method="bayesian")
    assert bad.decision == "no_winner"
    assert fw2._bayesian[bad_id].decision == "no_winner"
    assert fw2._bayesian[bad_id].map_estimate == ""


def test_m16_credential_variant_identities_refused():
    fw = ABExperimentFramework()
    for bad in ("secret-1", "s.e.c.r.e.t-1", "%73ecret-1",
                "s\u0435cret-1", "auth-1", "key-1", "pwd-1",
                "\u0301\u0301"):
        with pytest.raises(ValueError):
            fw.create_experiment(name="x", variants=[
                {"name": bad, "allocation": 0.5},
                {"name": "treatment", "allocation": 0.5}])
    ok = fw.create_experiment(name="secretary tokenizer", variants=[
        {"name": "token-1", "allocation": 0.5},
        {"name": "password-1", "allocation": 0.5}])
    assert ok.name == "secretary tokenizer"


def test_m16_shadow_variants_and_config_and_forged_counts():
    fw = ABExperimentFramework()
    with pytest.raises(ValueError):
        fw.create_experiment(name="x", variants=[
            {"name": "a.", "allocation": 0.5},
            {"name": "A", "allocation": 0.5}])
    with pytest.raises(ValueError):
        fw.create_experiment(name="x", variants=[
            {"name": "control", "allocation": 0.5,
             "config": {"note": "s.e.c.r.e.t-1"}},
            {"name": "treatment", "allocation": 0.5}])
    exp = fw.create_experiment(name="forge")
    for variant in fw._variants.values():
        variant.sample_count = 1000
        variant.conversion_count = 900
    result = fw.analyze_experiment(exp.experiment_id)
    assert result.decision == "insufficient_data"
    assert result.total_participants == 0


def test_m16_create_test_shadow_and_zero_allocation():
    from cortex_api.ab_test_framework import TestMetric, TestVariant
    fw = ABTestFramework()
    with pytest.raises(ValueError):
        fw.create_test("t1", "x",
                       [TestVariant("A", "a", allocation=0.5),
                        TestVariant("a", "b", allocation=0.5)],
                       [TestMetric("m", "metric")])
    with pytest.raises(ValueError):
        fw.create_test("t2", "x",
                       [TestVariant("a", "a", allocation=0),
                        TestVariant("b", "b", allocation=1)],
                       [TestMetric("m", "metric")])


def test_m16_split_and_31char_opaque_identities_refused():
    fw = ABExperimentFramework()
    for bad in ("a1b2c3d4e5f6g7h8.i9j0k1l2m3n4o5p6",
                "a1b2c3d4e5f6g7h8:i9j0k1l2m3n4o5p6",
                "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p"):
        with pytest.raises(ValueError):
            fw.create_experiment(name="x", variants=[
                {"name": bad, "allocation": 0.5},
                {"name": "treatment", "allocation": 0.5}])


def test_muse11_residual_variants():
    from cortex_api.ab_experiment_framework import _credential_shaped as _a
    from cortex_api.ab_test_framework import _credential_shaped as _b
    for bad in ("akia123", "aiza123", "sk-ab1"):
        assert _a(bad) is True and _b(bad) is True
    assert _a("secretary-1") is False and _b("secretary-1") is False
