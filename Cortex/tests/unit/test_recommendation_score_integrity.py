"""Actual Cortex decision scoring route, disposable in-process ASGI."""
import socket
import unittest
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient
from cortex_api import decision_recommendation_system as decision


def deny(*args, **kwargs):
    raise AssertionError("external network disabled in this fixture")


class RecommendationScoreIntegrity(unittest.IsolatedAsyncioTestCase):
    async def test_invalid_http_score_does_not_replace_an_existing_measurement(self):
        app = FastAPI()
        app.include_router(decision.router)
        state = decision.DecisionRecommendationSystem()
        crit = state.add_criterion("fixture quality")
        a = state.add_alternative("alpha")
        b = state.add_alternative("beta")
        state.score_alternative(a.alternative_id, crit.criterion_id, 0.8)
        state.score_alternative(b.alternative_id, crit.criterion_id, 0.4)
        with patch.object(socket.socket, "connect", deny), patch.object(
            decision, "decision_system", state
        ):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                path = "/api/v1/cortex/decision"
                for invalid in ("missing", True, None, {}):
                    with self.subTest(invalid=invalid):
                        reply = await client.post(path + f"/alternatives/{a.alternative_id}/score",
                                                  json={"criterion_id": crit.criterion_id, "score": invalid})
                        self.assertEqual(reply.status_code, 400 if invalid is None else 422)
                        self.assertEqual(a.criteria_scores[crit.criterion_id], 0.8)
                result = await client.post(path + "/recommend", json={"problem_statement": "owned fixture"})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.json()["best_alternative"], "alpha")

    async def test_non_finite_inputs_cannot_become_scored_cells(self):
        state = decision.DecisionRecommendationSystem()
        crit = state.add_criterion("fixture")
        alt = state.add_alternative("alpha")
        for v in (float("nan"), float("inf"), float("-inf"), 10**400):
            with self.subTest(v=v), self.assertRaises(HTTPException) as cx:
                state.score_alternative(alt.alternative_id, crit.criterion_id, v)
            self.assertEqual(cx.exception.status_code, 422)
        self.assertEqual(alt.criteria_scores, {})

    async def test_unknown_criterion_is_refused_without_mutating_the_matrix(self):
        state = decision.DecisionRecommendationSystem()
        alt = state.add_alternative("alpha")
        with self.assertRaises(HTTPException) as cx:
            state.score_alternative(alt.alternative_id, "unknown-fixture", 0.5)
        self.assertEqual(cx.exception.status_code, 404)
        self.assertEqual(alt.criteria_scores, {})
