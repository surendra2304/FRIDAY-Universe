"""Deterministic, offline checks for reported calibration evidence."""

import unittest

from futuris.evaluation.calibration import update_calibration_metrics


class CalibrationInputIntegrityTests(unittest.TestCase):
    def assert_unmeasured(self, probabilities, outcomes):
        metrics = update_calibration_metrics(probabilities, outcomes)
        self.assertEqual(metrics["calibration_status"], "uncalibrated")
        self.assertEqual(metrics["n_resolved_outcomes"], 0)
        for field in ("is_calibrated", "brier_score", "ece", "reliability_curve"):
            self.assertNotIn(field, metrics)

    def test_no_outcomes_are_not_measured(self):
        self.assert_unmeasured([0.2], [])

    def test_predictions_and_outcomes_cannot_be_broadcast(self):
        self.assert_unmeasured([0.2, 0.8], [True])
        self.assert_unmeasured([0.2], [False, True])

    def test_out_of_range_and_non_finite_probabilities_are_not_measured(self):
        for invalid in (-0.1, 1.1, float("nan"), float("inf"), None, "0.8", True):
            with self.subTest(probability=invalid):
                self.assert_unmeasured([0.2, invalid], [False, True])

    def test_non_binary_outcomes_are_not_measured(self):
        for invalid in (2, -1, None, "false", 0.4, float("nan")):
            with self.subTest(outcome=invalid):
                self.assert_unmeasured([0.2, 0.8], [True, invalid])

    def test_valid_boundary_probabilities_and_mixed_binary_outcomes(self):
        metrics = update_calibration_metrics([0.0, 0.8, 1.0], [0, True, 1])
        self.assertEqual(metrics["calibration_status"], "measured")
        self.assertEqual(metrics["n_resolved_outcomes"], 3)
        self.assertEqual(metrics["brier_score"], 0.0133)
        self.assertEqual(sum(metrics["reliability_curve"]["bin_counts"]), 3)
