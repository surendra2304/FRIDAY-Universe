"""Keep denied decisions in the audit trail without classifying them as made."""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from cortex_api import decision_recommendation_system as decision


class TestDecisionReportOutcomes(unittest.IsolatedAsyncioTestCase):
    async def test_refusal_does_not_distort_decision_metrics(self):
        state = decision.DecisionRecommendationSystem()
        quality = state.add_criterion("fixture quality")
        alpha = state.add_alternative("alpha", risk_score=0.2)
        beta = state.add_alternative("beta")
        state.score_alternative(alpha.alternative_id, quality.criterion_id, 0.75)
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                rejected = await client.post(path + "/recommend", json={"problem_statement": "fixture"})
                self.assertEqual(rejected.status_code, 422)
                denied_only = (await client.get(path + "/report")).json()
                self.assertIsNone(denied_only["avg_recommendation_confidence"])
                self.assertIsNone(denied_only["avg_risk_level"])
                self.assertEqual(denied_only["rejected_requests"], 1)
                self.assertEqual(denied_only["decided_recommendations"], 0)
                denied_id = state._recommendations[-1].recommendation_id
                self.assertFalse(state.record_outcome(denied_id, "not a decision", success=True))

                state.score_alternative(beta.alternative_id, quality.criterion_id, 0.25)
                accepted = await client.post(path + "/recommend", json={"problem_statement": "fixture"})
                self.assertEqual(accepted.status_code, 200)
                accepted_id = accepted.json()["recommendation_id"]
                self.assertTrue(state.record_outcome(accepted_id, "fixture success", success=True))
                mixed = (await client.get(path + "/report")).json()
                self.assertEqual(mixed["total_recommendations"], 2)
                self.assertEqual(mixed["rejected_requests"], 1)
                self.assertEqual(mixed["decided_recommendations"], 1)
                self.assertEqual(mixed["avg_recommendation_confidence"], 0.75)
                self.assertEqual(mixed["avg_risk_level"], 0.0)
                denied, decided = mixed["recent_recommendations"]
                self.assertEqual(denied["status"], "rejected_incomplete")
                self.assertIsNone(denied["confidence"])
                self.assertEqual(decided["status"], "outcome_recorded")
                self.assertEqual(decided["best"], "alpha")
