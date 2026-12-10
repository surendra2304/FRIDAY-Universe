"""Futuris' real admission and refit path with counted local model adapters."""

from datetime import datetime, timezone
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import pandas as pd

from futuris.models import selection
from futuris.models.fit_cost import (
    FitMemoryBudgetExceeded,
    final_fit_within_budget,
    resolve_fit_memory_budget,
    shortlist_candidates,
)


class OfflineFitMemoryAdmission(unittest.TestCase):
    def setUp(self):
        self.fit_calls = []
        self.as_of = datetime(2026, 12, 10, tzinfo=timezone.utc)
        self.train_x = pd.DataFrame(0.0, index=range(2500), columns=list("abcd"))
        self.train_y = pd.Series(0.0, index=self.train_x.index)

    def adapter(self, name):
        return SimpleNamespace(
            name=name,
            fit=lambda x, y, *, as_of: self.fit_calls.append((name, len(y), as_of)),
            predict=lambda steps: SimpleNamespace(point_forecast=[0.0] * steps),
        )

    def select(self, budget):
        return selection.select_best_adapter(
            ["auto_ets", "naive"],
            x_train=self.train_x,
            y_train=self.train_y,
            y_val=pd.Series([0.0, 0.0]).to_numpy(),
            as_of=self.as_of,
            val_steps=2,
            step_minutes=5,
            memory_budget_mb=budget,
        )

    def test_over_cap_candidate_is_never_constructed_and_clear_receipt_replays(self):
        with patch.object(selection, "STATSFORECAST_AVAILABLE", True), patch.object(
            selection.model_registry, "get_adapter", side_effect=self.adapter,
        ) as registry:
            first = self.select(1.0)
            second = self.select(1.0)
        self.assertEqual([call.args for call in registry.call_args_list], [("naive",), ("naive",)])
        self.assertEqual([fit[:2] for fit in self.fit_calls], [("naive", 2500), ("naive", 2500)])
        for result in (first, second):
            self.assertEqual(result.adapter.name, "naive")
            meta = result.metadata()
            self.assertEqual(meta["fit_memory_kept_total_mb"], 0.7)
            self.assertEqual(meta["candidates_dropped_by_fit_cost_cap"], ["auto_ets"])
            self.assertTrue(meta["fit_cost_capped"])
        self.assertEqual(first.fit_cost_estimates_mb, second.fit_cost_estimates_mb)

    def test_zero_eligible_fit_defers_without_touching_registry(self):
        with patch.object(selection, "STATSFORECAST_AVAILABLE", True), patch.object(
            selection.model_registry, "get_adapter", side_effect=AssertionError("over cap"),
        ) as registry:
            with self.assertRaises(FitMemoryBudgetExceeded) as denied:
                self.select(0.6)
            registry.assert_not_called()
        self.assertEqual(denied.exception.estimates_mb, {"auto_ets": 1.7, "naive": 0.7})
        self.assertEqual(self.fit_calls, [])

    def test_full_data_fallback_is_checked_and_receipt_names_actual_fit(self):
        features = pd.DataFrame(0.0, index=range(3000), columns=list("abcd"))
        target = pd.Series(0.0, index=features.index)
        winner = self.adapter("auto_ets")
        with patch.object(selection.model_registry, "get_adapter", side_effect=self.adapter) as registry:
            adapter, plan = selection.fit_final_adapter(
                winner, features, target, as_of=self.as_of, memory_budget_mb=1.0,
            )
            self.assertEqual(adapter.name, "naive")
            self.assertEqual(plan.as_metadata(), {
                "final_fit_estimate_mb": 0.74,
                "final_fit_cost_capped": True,
                "final_fit_rejected_estimate_mb": 1.94,
                "final_fit_fallback_adapter": "naive",
            })
            with self.assertRaises(FitMemoryBudgetExceeded):
                selection.fit_final_adapter(
                    winner, features, target, as_of=self.as_of, memory_budget_mb=0.7,
                )
            registry.assert_called_once_with("naive")
        self.assertEqual(self.fit_calls, [("naive", 3000, self.as_of)])

    def test_exact_cap_passes_and_invalid_configuration_fails_closed(self):
        self.assertEqual(final_fit_within_budget("naive", 2500, 4, 0.7), (True, 0.7))
        self.assertEqual(final_fit_within_budget("naive", 2500, 4, 0.69), (False, 0.7))
        for budget in (float("nan"), float("inf"), -1, 0, True):
            with self.subTest(budget=budget):
                with self.assertRaises(ValueError):
                    resolve_fit_memory_budget(budget)
                with self.assertRaises(ValueError):
                    shortlist_candidates(["naive"], n_rows=2500, n_features=4, budget_mb=budget)
