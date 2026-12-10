"""Deterministic decision fixtures for actual whole-matrix perturbations."""
import unittest

from cortex_api.decision_recommendation_system import DecisionRecommendationSystem


class SensitivityWeightEvidenceTests(unittest.TestCase):
    def test_one_criterion_cannot_change_a_normalized_score(self):
        engine = DecisionRecommendationSystem()
        k = engine.add_criterion("quality", 0.5)
        a = engine.add_alternative("alpha")
        b = engine.add_alternative("beta")
        engine.score_alternative(a.alternative_id, k.criterion_id, 0.8)
        engine.score_alternative(b.alternative_id, k.criterion_id, 0.3)
        rec = engine.recommend("fixture")
        self.assertEqual(rec.alternatives_ranking[0]["score"], 0.8)
        self.assertFalse(rec.sensitivity_analysis["quality"]["ranking_change"])
        self.assertAlmostEqual(rec.sensitivity_analysis["quality"]["impact"], 0.0)

    def test_other_criteria_stay_in_matrix_when_each_weight_moves(self):
        engine = DecisionRecommendationSystem()
        quality = engine.add_criterion("quality", 1)
        cost = engine.add_criterion("cost", 1, direction="minimize")
        alpha = engine.add_alternative("alpha")
        beta = engine.add_alternative("beta")
        for alt, quality_score, cost_score in ((alpha, 0.9, 0.25), (beta, 0.7, 0.2)):
            engine.score_alternative(alt.alternative_id, quality.criterion_id, quality_score)
            engine.score_alternative(alt.alternative_id, cost.criterion_id, cost_score)
        rec = engine.recommend("fixture")
        self.assertEqual(rec.best_alternative, "alpha")
        self.assertFalse(rec.sensitivity_analysis["cost"]["ranking_change"])
        self.assertGreater(rec.sensitivity_analysis["cost"]["impact"], 0)

    def test_decreasing_weight_can_change_winner_with_other_inputs_fixed(self):
        engine = DecisionRecommendationSystem()
        quality = engine.add_criterion("quality", 1)
        cost = engine.add_criterion("cost", 1, direction="minimize")
        alpha = engine.add_alternative("alpha")
        beta = engine.add_alternative("beta")
        for alt, quality_score, cost_score in ((alpha, 0.9, 0.4), (beta, 0.7, 0.22)):
            engine.score_alternative(alt.alternative_id, quality.criterion_id, quality_score)
            engine.score_alternative(alt.alternative_id, cost.criterion_id, cost_score)
        rec = engine.recommend("fixture")
        self.assertEqual(rec.best_alternative, "alpha")
        sensitivity = rec.sensitivity_analysis["quality"]
        self.assertTrue(sensitivity["ranking_change"])
        self.assertEqual(sensitivity["scenarios"]["minus_20_percent"]["winner"], "beta")
        self.assertEqual(sensitivity["scenarios"]["plus_20_percent"]["winner"], "alpha")
