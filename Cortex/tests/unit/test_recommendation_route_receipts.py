"""Exercise the real Cortex decision routes through a local ASGI transport."""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from cortex_api import decision_recommendation_system as decision


class RecommendationRouteReceiptTests(unittest.IsolatedAsyncioTestCase):
    async def test_rejected_and_accepted_matrices_have_separate_receipts(self):
        app = FastAPI()
        app.include_router(decision.router)
        base = "/api/v1/cortex/decision"
        state = decision.DecisionRecommendationSystem()
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                               trust_env=False) as client:
            with patch.object(decision, "decision_system", state):
                c = (await client.post(base + "/criteria", json={"name": "quality"})).json()["criterion_id"]
                a = (await client.post(base + "/alternatives", json={"name": "alpha"})).json()["alternative_id"]
                b = (await client.post(base + "/alternatives", json={"name": "beta"})).json()["alternative_id"]
                score = {"criterion_id": c, "score": 0.8}
                await client.post(base + f"/alternatives/{a}/score", json=score)
                missing = await client.post(base + "/recommend", json={"problem_statement": "fixture"})
                self.assertEqual(missing.status_code, 422)
                self.assertIn("beta / quality", missing.json()["detail"])
                self.assertNotIn("best_alternative", missing.json())
                rejected_id = missing.headers["x-cortex-decision-id"]
                self.assertEqual(len(state._recommendations), 1)
                self.assertEqual(state._recommendations[0].recommendation_id, rejected_id)
                await client.post(base + f"/alternatives/{b}/score", json={**score, "score": 0.4})
                completed = await client.post(base + "/recommend", json={"problem_statement": "fixture"})
                self.assertEqual(completed.status_code, 200)
                self.assertEqual(completed.json()["best_alternative"], "alpha")
                completed_id = completed.json()["recommendation_id"]
                self.assertNotEqual(completed_id, rejected_id)
                report = (await client.get(base + "/report")).json()

        self.assertEqual(report["total_recommendations"], 2)
        rows = {row["recommendation_id"]: row for row in report["recent_recommendations"]}
        self.assertEqual(rows[rejected_id]["outcome_status"], "rejected_incomplete")
        self.assertEqual(rows[rejected_id]["best"], "")
        self.assertIsNone(rows[rejected_id]["confidence"])
        self.assertEqual(rows[completed_id]["outcome_status"], "decided")
        self.assertEqual(rows[completed_id]["best"], "alpha")
