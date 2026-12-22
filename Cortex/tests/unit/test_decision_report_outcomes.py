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


    async def test_bad_criterion_and_alternative_settings_do_not_change_state(self):
        state = decision.DecisionRecommendationSystem()
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        bad = [
            ("/criteria", {"weight": "NaN"}),
            ("/criteria", {"weight": True}),
            ("/criteria", {"weight": 0}),
            ("/criteria", {"direction": "unspecified"}),
            ("/alternatives", {"risk_score": -0.1}),
            ("/alternatives", {"risk_score": True}),
            ("/alternatives", {"return_projection": "Infinity"}),
        ]
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                for route, invalid in bad:
                    with self.subTest(route=route, invalid=invalid):
                        response = await client.post(path + route, json={"name": "fixture", **invalid})
                        self.assertEqual(response.status_code, 422)
                report = (await client.get(path + "/report")).json()
                self.assertEqual(report["total_criteria"], 0)
                self.assertEqual(report["total_alternatives"], 0)

                valid = await client.post(path + "/criteria", json={
                    "name": "fixture", "weight": 2, "direction": "minimize",
                })
                self.assertEqual(valid.status_code, 200)
                alt = await client.post(path + "/alternatives", json={
                    "name": "fixture", "risk_score": 1, "return_projection": -0.1,
                })
                self.assertEqual(alt.status_code, 200)
                scored = await client.post(
                    path + "/alternatives/" + alt.json()["alternative_id"] + "/score",
                    json={"criterion_id": valid.json()["criterion_id"], "score": 0.2},
                )
                self.assertEqual(scored.status_code, 200)
                rec = await client.post(path + "/recommend", json={"problem_statement": "fixture"})
                self.assertEqual(rec.status_code, 200)
                self.assertEqual(rec.json()["expected_value"], -0.1)

        from fastapi import HTTPException

        with self.assertRaises(HTTPException):
            state.add_alternative("fixture", risk_score=float("nan"))
        self.assertEqual(state.get_report()["total_alternatives"], 1)


    async def test_outcome_replay_preserves_first_snapshot_and_rejects_conflicts(self):
        state = decision.DecisionRecommendationSystem()
        quality = state.add_criterion("fixture quality")
        alpha = state.add_alternative("alpha")
        state.score_alternative(alpha.alternative_id, quality.criterion_id, 0.8)
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                decided = await client.post(path + "/recommend", json={"problem_statement": "Replay fixture"})
                self.assertEqual(decided.status_code, 200)
                rec_id = decided.json()["recommendation_id"]
                rec = state._recommendations[-1]
                self.assertFalse(state.record_outcome(rec_id, {"value": float("nan")}, success=True))
                self.assertFalse(state.record_outcome(rec_id, "invalid flag", success="yes"))
                self.assertEqual(rec.outcome["status"], "decided")

                observed = {"summary": "done", "items": [1, 2]}
                self.assertTrue(state.record_outcome(rec_id, observed, success=True))
                first = rec.outcome.copy()
                observed["items"].append(3)
                self.assertEqual(rec.outcome["observed_result"]["items"], [1, 2])

                with patch.object(decision.time, "time", return_value=first["recorded_at"] + 60):
                    self.assertTrue(state.record_outcome(rec_id, {"items": [1, 2], "summary": "done"}, success=True))
                    self.assertFalse(state.record_outcome(rec_id, {"items": [1, 2], "summary": "done"}, success=False))
                    self.assertFalse(state.record_outcome(rec_id, {"items": [1, 9], "summary": "done"}, success=True))
                self.assertEqual(rec.outcome, first)
                self.assertFalse(state.record_outcome("not-found", "ignored", success=True))
                report = (await client.get(path + "/report")).json()
                self.assertEqual(report["decided_recommendations"], 1)
                self.assertEqual(report["recent_recommendations"][0]["status"], "outcome_recorded")


    async def test_sensitivity_reweights_the_full_matrix_both_directions(self):
        path = "/api/v1/cortex/decision"
        async def response_for(weight):
            state = decision.DecisionRecommendationSystem()
            quality = state.add_criterion("quality", weight)
            cost = state.add_criterion("cost", weight)
            a = state.add_alternative("alpha")
            b = state.add_alternative("beta")
            for alt, x, y in [(a, 0.9, 0.4), (b, 0.4, 0.87)]:
                state.score_alternative(alt.alternative_id, quality.criterion_id, x)
                state.score_alternative(alt.alternative_id, cost.criterion_id, y)
            app = FastAPI()
            app.include_router(decision.router)
            with patch.object(decision, "decision_system", state):
                async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                       trust_env=False) as client:
                    rec = await client.post(path + "/recommend", json={"problem_statement": "weights"})
                    self.assertEqual(rec.status_code, 200)
                    return rec.json()
        below_one = await response_for(0.1)
        enormous = await response_for(1e308)
        self.assertEqual(below_one["alternatives_ranking"], [
            {"name": "alpha", "score": 0.65}, {"name": "beta", "score": 0.635},
        ])
        self.assertEqual(enormous["alternatives_ranking"], below_one["alternatives_ranking"])
        for criterion in ("quality", "cost"):
            delta = below_one["sensitivity_analysis"][criterion]
            self.assertTrue(delta["ranking_change"])
            self.assertAlmostEqual(delta["impact"], 0.04273504)

    async def test_single_weight_has_no_uncertainty_and_bad_scores_leave_no_cells(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("single", 0.2)
        alt = state.add_alternative("alpha")
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                score_endpoint = path + "/alternatives/" + alt.alternative_id + "/score"
                for score in (-0.1, 1.1, "0.7", True):
                    reject = await client.post(score_endpoint, json={"criterion_id": criterion.criterion_id, "score": score})
                    self.assertEqual(reject.status_code, 422)
                self.assertEqual(alt.criteria_scores, {})
                ok = await client.post(score_endpoint, json={"criterion_id": criterion.criterion_id, "score": 0.7})
                self.assertEqual(ok.status_code, 200)
                rec = await client.post(path + "/recommend", json={"problem_statement": "single"})
                self.assertEqual(rec.json()["sensitivity_analysis"]["single"], {"ranking_change": False, "impact": 0.0})


    async def test_only_nonempty_text_becomes_a_recommendation_record(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("quality")
        option = state.add_alternative("option")
        state.score_alternative(option.alternative_id, criterion.criterion_id, 0.75)
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                for value in (17, True, ["text"], {"text": "fixture"}, "", "   "):
                    response = await client.post(path + "/recommend", json={"problem_statement": value})
                    self.assertEqual(response.status_code, 422)
                    self.assertIn("problem_statement", response.json()["detail"])
                report = (await client.get(path + "/report")).json()
                self.assertEqual(report["total_recommendations"], 0)

                response = await client.post(path + "/recommend", json={"problem_statement": "fixture decision"})
                self.assertEqual(response.status_code, 200)
                report = (await client.get(path + "/report")).json()
                self.assertEqual(report["total_recommendations"], 1)
                self.assertEqual(report["recent_recommendations"][0]["problem"], "fixture decision")
                self.assertEqual(report["avg_recommendation_confidence"], response.json()["confidence"])

    async def test_report_labels_are_nonblank_and_unique_within_each_kind(self):
        state = decision.DecisionRecommendationSystem()
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                for route in ("/criteria", "/alternatives"):
                    for bad in (123, True, ["Quality"], "  "):
                        result = await client.post(path + route, json={"name": bad})
                        self.assertEqual(result.status_code, 422)
                    first = await client.post(path + route, json={"name": " Quality "})
                    self.assertEqual(first.status_code, 200)
                    self.assertEqual(first.json()["name"], "Quality")
                    duplicate = await client.post(path + route, json={"name": "quality"})
                    self.assertEqual(duplicate.status_code, 422)

                criterion_id = next(iter(state._criteria))
                alternative_id = next(iter(state._alternatives))
                score = await client.post(path + "/alternatives/" + alternative_id + "/score",
                                          json={"criterion_id": criterion_id, "score": 0.8})
                self.assertEqual(score.status_code, 200)
                recommendation = await client.post(path + "/recommend", json={"problem_statement": "fixture"})
                self.assertEqual(recommendation.status_code, 200)
                self.assertEqual(recommendation.json()["best_alternative"], "Quality")
                self.assertEqual(set(recommendation.json()["sensitivity_analysis"]), {"Quality"})
                report = (await client.get(path + "/report")).json()
                self.assertEqual(report["total_criteria"], 1)
                self.assertEqual(report["total_alternatives"], 1)

    async def test_report_distinguishes_recorded_outcomes_from_pending_decisions(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("Quality")
        first = state.add_alternative("First")
        second = state.add_alternative("Second")
        state.score_alternative(first.alternative_id, criterion.criterion_id, 0.8)
        app = FastAPI()
        app.include_router(decision.router)
        prefix = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                refused = await client.post(prefix + "/recommend", json={"problem_statement": "missing score"})
                self.assertEqual(refused.status_code, 422)
                state.score_alternative(second.alternative_id, criterion.criterion_id, 0.3)
                decided_ids = [
                    (await client.post(prefix + "/recommend", json={"problem_statement": f"decision {i}"}))
                    .json()["recommendation_id"]
                    for i in range(2)
                ]
                rid = decided_ids[0]
                self.assertTrue(state.record_outcome(rid, "private observation fixture", success=True))
                self.assertTrue(state.record_outcome(rid, "private observation fixture", success=True))
                self.assertFalse(state.record_outcome(rid, "different observation", success=False))
                response = await client.get(prefix + "/report")
                self.assertEqual(response.status_code, 200)
                report = response.json()
                self.assertEqual(report["history_scope"], "current_process")
                self.assertEqual(report["recorded_outcomes"], 1)
                self.assertEqual(report["pending_outcomes"], 1)
                self.assertEqual(report["rejected_requests"], 1)
                rows = {row["recommendation_id"]: row for row in report["recent_recommendations"]}
                self.assertEqual(len(rows), 3)
                self.assertEqual(rows[rid]["status"], "outcome_recorded")
                self.assertEqual(rows[decided_ids[1]]["status"], "decided")
                self.assertNotIn("private observation fixture", response.text)

                with patch.object(decision, "decision_system", decision.DecisionRecommendationSystem()):
                    fresh = (await client.get(prefix + "/report")).json()
                    self.assertEqual(fresh["history_scope"], "current_process")
                    self.assertEqual(fresh["recorded_outcomes"], 0)
                    self.assertEqual(fresh["pending_outcomes"], 0)
                    self.assertEqual(fresh["recent_recommendations"], [])

    async def test_same_clock_tick_does_not_alias_refusal_and_decision_outcomes(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("Quality")
        option = state.add_alternative("Option")
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                with patch.object(decision.time, "time", return_value=1234.5):
                    body = {"problem_statement": "Repeat the same decision"}
                    refusal = await client.post(path + "/recommend", json=body)
                    self.assertEqual(refusal.status_code, 422)
                    state.score_alternative(option.alternative_id, criterion.criterion_id, 0.8)
                    first = await client.post(path + "/recommend", json=body)
                    second = await client.post(path + "/recommend", json=body)
                    self.assertEqual(first.status_code, 200)
                    self.assertEqual(second.status_code, 200)
                first_id = first.json()["recommendation_id"]
                second_id = second.json()["recommendation_id"]
                self.assertNotEqual(first_id, second_id)
                self.assertTrue(state.record_outcome(second_id, "observed", success=True))
                self.assertTrue(state.record_outcome(second_id, "observed", success=True))
                report = (await client.get(path + "/report")).json()
                rows = {item["recommendation_id"]: item["status"] for item in report["recent_recommendations"]}
                self.assertEqual(len(rows), 3)
                self.assertEqual(rows[first_id], "decided")
                self.assertEqual(rows[second_id], "outcome_recorded")
                self.assertEqual(report["pending_outcomes"], 1)
                self.assertEqual(report["recorded_outcomes"], 1)
                self.assertEqual(report["rejected_requests"], 1)

    async def test_blank_outcomes_do_not_close_pending_decisions(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("Quality")
        option = state.add_alternative("Option")
        state.score_alternative(option.alternative_id, criterion.criterion_id, 0.8)
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                first = await client.post(path + "/recommend", json={"problem_statement": "Observe count"})
                self.assertEqual(first.status_code, 200)
                rid = first.json()["recommendation_id"]
                for missing in (None, "", " \t\n", [], {}, ()):
                    with self.subTest(missing=missing):
                        self.assertFalse(state.record_outcome(rid, missing, success=True))
                pending = (await client.get(path + "/report")).json()
                self.assertEqual((pending["pending_outcomes"], pending["recorded_outcomes"]), (1, 0))
                self.assertTrue(state.record_outcome(rid, 0, success=False))
                self.assertTrue(state.record_outcome(rid, 0, success=False))
                self.assertFalse(state.record_outcome(rid, False, success=False))

                second = await client.post(path + "/recommend", json={"problem_statement": "Observe condition"})
                self.assertEqual(second.status_code, 200)
                self.assertTrue(state.record_outcome(second.json()["recommendation_id"], False))
                recorded = (await client.get(path + "/report")).json()
                self.assertEqual((recorded["pending_outcomes"], recorded["recorded_outcomes"]), (0, 2))

    async def test_nested_placeholders_do_not_count_as_observed_outcomes(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("Quality")
        option = state.add_alternative("Option")
        state.score_alternative(option.alternative_id, criterion.criterion_id, 0.8)
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                rec = await client.post(path + "/recommend", json={"problem_statement": "Check outcome"})
                rid = rec.json()["recommendation_id"]
                for placeholder in ({"value": None}, [None, " "], {"detail": {"value": []}}, {"value": [{}]}):
                    self.assertFalse(state.record_outcome(rid, placeholder, success=True))
                report = (await client.get(path + "/report")).json()
                self.assertEqual((report["pending_outcomes"], report["recorded_outcomes"]), (1, 0))
                observed = {"stats": {"success_count": 0, "flag": False}}
                self.assertTrue(state.record_outcome(rid, observed, success=False))
                self.assertTrue(state.record_outcome(rid, observed, success=False))
                report = (await client.get(path + "/report")).json()
                self.assertEqual((report["pending_outcomes"], report["recorded_outcomes"]), (0, 1))

    async def test_non_text_observation_keys_cannot_alias_a_valid_outcome(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("Quality")
        option = state.add_alternative("Option")
        state.score_alternative(option.alternative_id, criterion.criterion_id, 0.8)
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                response = await client.post(path + "/recommend", json={"problem_statement": "Observe fixture"})
                self.assertEqual(response.status_code, 200)
                rid = response.json()["recommendation_id"]
                for bad in ({1: "observed"}, {"nested": [{False: 0}]}, {None: "observed"}):
                    self.assertFalse(state.record_outcome(rid, bad, success=True))
                report = (await client.get(path + "/report")).json()
                self.assertEqual((report["pending_outcomes"], report["recorded_outcomes"]), (1, 0))
                self.assertTrue(state.record_outcome(rid, {"1": "observed"}, success=True))
                self.assertTrue(state.record_outcome(rid, {"1": "observed"}, success=True))
                self.assertFalse(state.record_outcome(rid, {1: "observed"}, success=True))
                report = (await client.get(path + "/report")).json()
                self.assertEqual((report["pending_outcomes"], report["recorded_outcomes"]), (0, 1))

    async def test_malformed_score_identifier_does_not_mutate_matrix(self):
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("Quality")
        option = state.add_alternative("Option")
        app = FastAPI()
        app.include_router(decision.router)
        path = "/api/v1/cortex/decision"
        endpoint = path + "/alternatives/" + option.alternative_id + "/score"
        with patch.object(decision, "decision_system", state):
            async with AsyncClient(transport=ASGITransport(app=app, raise_app_exceptions=False), base_url="http://fixture.invalid",
                                   trust_env=False) as client:
                for malformed in ([], {}, True, 10, "", "  ", f" {criterion.criterion_id} "):
                    result = await client.post(endpoint, json={"criterion_id": malformed, "score": 0.8})
                    self.assertEqual(result.status_code, 422, malformed)
                    self.assertEqual(option.criteria_scores, {})
                unknown = await client.post(endpoint, json={"criterion_id": "unknown", "score": 0.8})
                self.assertEqual(unknown.status_code, 404)
                valid = await client.post(endpoint, json={"criterion_id": criterion.criterion_id, "score": 0.8})
                self.assertEqual(valid.status_code, 200)
                recommendation = await client.post(path + "/recommend", json={"problem_statement": "fixture"})
                self.assertEqual(recommendation.status_code, 200)
                self.assertEqual(recommendation.json()["best_alternative"], "Option")
