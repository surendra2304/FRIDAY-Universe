"""Exercise the actual backtest runner against an owned deterministic panel."""
from datetime import datetime, timedelta, timezone
from math import isnan
import socket
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from futuris.core.enums import ConfidenceLevel, EvidenceClass
from futuris.core.schemas import Forecast
from futuris.evaluation.backtest import BacktestEngine


START = datetime(2026, 12, 10, tzinfo=timezone.utc)
STEP = timedelta(hours=1)


class FixedObservations:
    async def fetch(self, start, end):
        return [SimpleNamespace(observed_at=START + STEP, value=16.0)]


class FixtureEngine:
    def __init__(self, models):
        self.models = models

    async def orchestrate(self, *, target, as_of, horizon, **kwargs):
        return [
            Forecast(target=target, as_of=as_of, horizon=horizon, expires_at=as_of + horizon,
                     prediction=prediction, range_lower=lower, range_upper=upper, probability=chance,
                     confidence=ConfidenceLevel.LOW, review_at=as_of + horizon,
                     model_version=f"{name}@fixture", evidence_class=EvidenceClass.DEMO)
            for name, prediction, lower, upper, chance in self.models
        ]


async def run(models, end=START + STEP):
    with patch("futuris.evaluation.backtest.SyntheticTelemetryConnector", return_value=FixedObservations()), \
         patch.object(socket.socket, "connect", side_effect=AssertionError("offline fixture")):
        return await BacktestEngine(engine=FixtureEngine(models)).run_backtest(
            "owned-demo-evaluation", START, end, stride_hours=1, horizon=STEP, capacity_threshold=10,
        )


class BacktestScoreSeparation(unittest.IsolatedAsyncioTestCase):
    async def test_coverage_and_probability_use_correct_samples_and_model(self):
        models = [("numeric-only", 16, 14, 18, None), ("risk", 12, 8, 14, 0.2), ("explicit-zero", 16, 15, 17, 0.0)]
        for report in (await run(models), await run(models)):
            h = report.metrics_by_horizon["1h"]
            self.assertEqual((report.total_forecasts, report.scored_forecasts, report.unscored_forecasts), (6, 3, 3))
            self.assertEqual((h.sample_count, h.probability_sample_count), (3, 2))
            self.assertAlmostEqual(h.interval_coverage, 0.6667)
            self.assertAlmostEqual(h.brier_score, 0.82)
            self.assertAlmostEqual(h.brier_delta_vs_uniform, 0.57)
            self.assertAlmostEqual(report.metrics_by_model["risk"]["brier_score"], 0.64)
            self.assertAlmostEqual(report.metrics_by_model["explicit-zero"]["brier_score"], 1)
            self.assertEqual(report.metrics_by_model["numeric-only"]["mae"], 0)
            self.assertTrue(isnan(report.metrics_by_model["numeric-only"]["brier_score"]))
            self.assertEqual(sum(report.calibration_curves["risk"].bin_counts), 1)
            self.assertEqual(report.calibration_curves["numeric-only"].bin_counts, [])

    async def test_numeric_only_horizon_has_no_probability_score(self):
        report = await run([("numeric-only", 16, 14, 18, None)])
        h = report.metrics_by_horizon["1h"]
        self.assertEqual((h.sample_count, h.probability_sample_count), (1, 0))
        self.assertTrue(isnan(h.brier_score))
        self.assertTrue(isnan(h.calibration_error))
        self.assertIn("probability metrics unavailable", report.summary_text.lower())
