"""Regression for paper-report drawdown evidence, not trading or market data."""
from types import SimpleNamespace
from unittest import TestCase

from paper_engine.statistical_report import evaluate_against_acceptance_criteria


def report(equity):
    cfg = SimpleNamespace(
        planned_duration_days=30,
        min_required_trades=30,
        required_profit_factor=1.1,
        max_acceptable_drawdown_pct=0.20,
    )
    returns = [0.02 if i % 5 else -0.005 for i in range(50)]
    return evaluate_against_acceptance_criteria(
        cfg, returns, equity, {"fraction_beating_strategy": 0.1}, elapsed_days=31
    )


class TestPaperEquityEvidence(TestCase):
    def test_invalid_equity_never_classifies_as_pass(self):
        for equity in (
            [], [100.0], [100.0, float("nan"), 120.0], [0.0, 0.0],
            [-100.0, 120.0], [100.0, float("inf")], [100.0, True],
            [100.0, "120"], [100.0, None], [100.0, [120.0]],
        ):
            with self.subTest(equity=equity):
                result = report(equity)
                self.assertEqual(result["overall_verdict"], "INCONCLUSIVE")
                criterion = result["criteria"]["max_drawdown"]
                self.assertEqual(criterion["verdict"], "INCONCLUSIVE")
                self.assertIsNone(criterion["actual"])
                self.assertEqual(criterion["reason"], "INSUFFICIENT_OR_INVALID_EQUITY_EVIDENCE")
                self.assertIsNone(result["max_drawdown"])

    def test_healthy_equity_keeps_observed_percentage(self):
        result = report([100.0, 105.0, 104.0, 110.0])
        self.assertEqual(result["overall_verdict"], "PASS")
        self.assertEqual(result["criteria"]["max_drawdown"]["verdict"], "PASS")
        self.assertAlmostEqual(result["max_drawdown"], 1 / 105, places=6)

    def test_observed_adverse_equity_remains_failure(self):
        for equity, expected in (([100.0, 60.0], 0.4), ([100.0, 0.0], 1.0), ([100.0, -10.0], 1.1)):
            with self.subTest(equity=equity):
                result = report(equity)
                self.assertEqual(result["overall_verdict"], "FAIL")
                self.assertEqual(result["criteria"]["max_drawdown"]["verdict"], "FAIL")
                self.assertAlmostEqual(result["max_drawdown"], expected, places=6)
