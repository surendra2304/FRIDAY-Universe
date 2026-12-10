"""The measured resolver must not decide based on same-timestamp row order."""
from datetime import datetime, timedelta, timezone
import unittest

import pandas as pd

from futuris.core.enums import ConfidenceLevel
from futuris.core.resolution import OutcomeResolver, ResolutionNotReadyError
from futuris.core.schemas import Forecast


class MeasuredResolutionConflicts(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 10, tzinfo=timezone.utc)
        self.end = self.now + timedelta(hours=24)
        self.target = "fixture:temperature"
        self.resolver = OutcomeResolver()
        self.resolver.register_target_value_resolution(self.target)
        self.forecast = Forecast(target=self.target, as_of=self.now, horizon=self.end-self.now,
                                  expires_at=self.end, prediction=5, range_lower=1, range_upper=9,
                                  confidence=ConfidenceLevel.LOW, review_at=self.end, model_version="fixture")

    def observations(self, latest):
        return pd.DataFrame([
            {"timestamp": self.end - timedelta(hours=2), "series_id": self.target, "value": 3},
            *[{"timestamp": self.end, "series_id": self.target, "value": val} for val in latest],
            {"timestamp": self.end + timedelta(hours=2), "series_id": self.target, "value": 99},
            {"timestamp": self.end, "series_id": "fixture:other", "value": 100},
        ])

    def test_conflicting_latest_values_defer_in_both_orders(self):
        for readings in ([2, 8], [8, 2]):
            with self.subTest(readings=readings), self.assertRaises(ResolutionNotReadyError):
                self.resolver.resolve_forecast(self.forecast, self.observations(readings))

    def test_agreeing_latest_observations_still_resolve(self):
        outcome = self.resolver.resolve_forecast(self.forecast, self.observations([5, 5]))
        self.assertEqual(outcome.observed_value, 5)
        self.assertEqual(outcome.forecast_id, self.forecast.forecast_id)

    def test_invalid_latest_does_not_fall_back_or_score(self):
        for value in (float("nan"), float("inf"), "unknown"):
            with self.subTest(value=value), self.assertRaises(ResolutionNotReadyError):
                self.resolver.resolve_forecast(self.forecast, self.observations([value]))

    def test_unregistered_fixture_target_is_not_enabled(self):
        with self.assertRaises(ValueError):
            OutcomeResolver().resolve_forecast(self.forecast, self.observations([5]))
