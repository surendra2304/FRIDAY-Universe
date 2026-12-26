"""Private owner read credential, timestamp and chronology acceptance; mocked HTTP only."""
import copy
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from friday.agent import specialist_result_reads as reads


class TestOwnerReadIdentity(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.now = datetime.now(timezone.utc)
        self.fleet = SimpleNamespace(futuris_url="https://futuris.invalid", futuris_key="generic-fixture",
                                     futuris_owner_read_key="dedicated-fixture",
                                     intelx_url="https://intelx.invalid", intelx_key="generic-fixture",
                                     intelx_owner_read_key="dedicated-intel-fixture")
        self.calls = []

    def stamp(self, minutes):
        return (self.now + timedelta(minutes=minutes)).isoformat()

    def forecast(self):
        return {"status":"found","selection":"latest_produced_by_as_of","prediction_is_not_authorization":True,
                "executable_commands":[], "forecast":{"forecast_id":"f1","target":"fixture","as_of":self.stamp(-60),
                "status":"resolved","evidence_class":"synthetic","evidence_class_recorded":True,"data_status":"recorded","prediction":3,
                "range_lower":2,"range_upper":4,"probability":0.75,"horizon_seconds":3600,"expires_at":self.stamp(0)},
                "resolution":{"status":"recorded","forecast_id":"f1","observed_value":4,"event_occurred":True,"resolved_at":self.stamp(-10)},
                "evaluation":{"status":"recorded","forecast_id":"f1","abs_error":1,"interval_hit":True,"scored_at":self.stamp(-5)}}

    def report(self):
        # Match the newer consumer's exact stored/provenance envelope; the
        # timestamp test must not pass/fail merely because unrelated fields
        # are absent in an obsolete fixture.
        return {"status":"ok","fresh_research":False,"run_id":"r1","objective":"fixture","completed_at":self.stamp(-10),
                "stale":False,"age_seconds":600,"outcome":"ANSWERED","reasons":[],"truncated":False,
                "findings":[{"claim_id":"claim","report_ids":["report"],"statement":"Fixture claim",
                             "statement_truncated":False,"status":"stored_extracted_claim","citation_status":"stored_span_verified",
                             "citations":[{"source_id":"src","title":"Fixture","url":"https://example.org/claim",
                                           "quote":"Synthetic support","quote_truncated":False}]}],
                "sources":[{"id":"src","title":"Fixture","url":"https://example.org/claim","trust_tier":"STANDARD"}]}

    async def invoke(self, peer, payload):
        real = httpx.AsyncClient
        def handle(request):
            self.calls.append((request.method, request.url.path, request.headers.get("X-API-Key"), request.headers.get("Authorization")))
            return httpx.Response(200, json=payload)
        with patch.object(reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handle), **kw)):
            return await reads.reply_single_read(self.fleet, peer, True)

    async def test_futuris_dedicated_key_only(self):
        result = await self.invoke("futuris", self.forecast())
        self.assertTrue(result["metadata"]["success"], result)
        self.assertEqual(self.calls, [("GET","/v1/friday/forecasts/latest","dedicated-fixture",None)])
        self.assertNotIn("dedicated-fixture", result["reply"])

    async def test_futuris_generic_fallback_never_calls_peer(self):
        self.fleet.futuris_owner_read_key = ""
        result = await self.invoke("futuris", self.forecast())
        self.assertFalse(result["metadata"]["success"], result)
        self.assertIn("dedicated FRIDAY Futuris", result["reply"])
        self.assertEqual(self.calls, [])

    async def test_futuris_observation_and_chronology(self):
        for group, field, bad in (
            ("forecast", "as_of", self.now.replace(tzinfo=None).isoformat()),
            ("forecast", "as_of", self.stamp(10)),
            ("resolution", "resolved_at", None),
            ("resolution", "resolved_at", self.now.replace(tzinfo=None).isoformat()),
            ("resolution", "resolved_at", self.stamp(10)),
            ("resolution", "resolved_at", self.stamp(-120)),
            ("evaluation", "scored_at", None),
            ("evaluation", "scored_at", self.now.replace(tzinfo=None).isoformat()),
            ("evaluation", "scored_at", self.stamp(10)),
            ("evaluation", "scored_at", self.stamp(-20)),
        ):
            with self.subTest(group=group, field=field, value=bad):
                payload = copy.deepcopy(self.forecast())
                payload[group][field] = bad
                result = await self.invoke("futuris", payload)
                self.assertFalse(result["metadata"]["success"], result)
                self.assertIn("No new task was dispatched", result["reply"])
        self.assertEqual(len(self.calls), 10)
        self.assertTrue(all(call[0] == "GET" for call in self.calls))

    async def test_intelx_observation_must_be_past_and_timezone_aware(self):
        for stamp in (self.now.replace(tzinfo=None).isoformat(), self.stamp(10), "nonsense", None):
            with self.subTest(stamp=stamp):
                result = await self.invoke("intelx", dict(self.report(), completed_at=stamp))
                self.assertFalse(result["metadata"]["success"], result)
        result = await self.invoke("intelx", self.report())
        self.assertTrue(result["metadata"]["success"], result)
        self.assertEqual(len(self.calls), 5)
        self.assertTrue(all(call[0] == "GET" for call in self.calls))


    async def test_futuris_typed_numerical_and_boolean_evidence(self):
        for group, field, bad in (
            ("forecast", "prediction", 5),
            ("forecast", "prediction", 1),
            ("forecast", "prediction", True),
            ("forecast", "prediction", "3"),
            ("forecast", "prediction", None),
            ("forecast", "range_lower", 4),
            ("forecast", "range_upper", 2),
            ("forecast", "range_upper", False),
            ("forecast", "probability", -0.01),
            ("forecast", "probability", 1.01),
            ("forecast", "probability", True),
            ("forecast", "horizon_seconds", 0),
            ("forecast", "horizon_seconds", "3600"),
            ("forecast", "horizon_seconds", 1800),
            ("forecast", "horizon_seconds", 7200),
            ("forecast", "expires_at", self.stamp(30)),
            ("forecast", "expires_at", self.stamp(-30)),
            ("forecast", "expires_at", self.stamp(-61)),
            ("forecast", "evidence_class_recorded", "true"),
            ("resolution", "observed_value", True),
            ("resolution", "event_occurred", 1),
            ("evaluation", "abs_error", -1),
            ("evaluation", "abs_error", 2),
            ("evaluation", "abs_error", False),
            ("evaluation", "interval_hit", 1),
            ("evaluation", "interval_hit", False),
        ):
            with self.subTest(group=group, field=field, value=bad):
                payload = self.forecast()
                payload[group][field] = bad
                result = await self.invoke("futuris", payload)
                self.assertFalse(result["metadata"]["success"], result)
                self.assertIn("No new task was dispatched", result["reply"])
                self.assertNotIn("Latest stored Futuris forecast", result["reply"])
        self.assertEqual(len(self.calls), 26)
        self.assertTrue(all(call[0] == "GET" for call in self.calls))

    async def test_futuris_valid_nullable_probability_and_event_only_outcome(self):
        payload = self.forecast()
        payload["forecast"]["probability"] = None
        payload["resolution"]["observed_value"] = None
        payload["evaluation"] = {"status":"not_applicable"}
        result = await self.invoke("futuris", payload)
        self.assertTrue(result["metadata"]["success"], result)
        self.assertIn("event occurred: True", result["reply"])
        self.assertIn("Evaluation: not_applicable", result["reply"])

    async def test_futuris_valid_numeric_outcome_outside_interval(self):
        payload = self.forecast()
        payload["resolution"].update(observed_value=5, event_occurred=None)
        payload["evaluation"].update(abs_error=2, interval_hit=False)
        result = await self.invoke("futuris", payload)
        self.assertTrue(result["metadata"]["success"], result)
        self.assertIn("Absolute error: 2", result["reply"])


    async def test_futuris_horizon_expiry_is_exact_across_offsets_and_historical_state(self):
        payload = self.forecast()
        payload["forecast"].update(status="active",
            as_of=(self.now-timedelta(hours=2)).astimezone(timezone(timedelta(hours=5,minutes=30))).isoformat(),
            expires_at=(self.now-timedelta(hours=1)).isoformat(),
            horizon_seconds=3600)
        payload["resolution"] = {"status":"pending"}
        payload["evaluation"] = {"status":"not_evaluated"}
        result = await self.invoke("futuris", payload)
        self.assertTrue(result["metadata"]["success"], result)
        self.assertIn("Stored lifecycle status: active", result["reply"])
        self.assertIn("forecast window has elapsed", result["reply"])
        self.assertIn("not evidence of a currently active prediction", result["reply"])
        self.assertIn("Forecast horizon: 3600 seconds", result["reply"])
        payload["forecast"].update(as_of=self.stamp(-30),expires_at=self.stamp(30))
        fresh = await self.invoke("futuris", payload)
        self.assertTrue(fresh["metadata"]["success"], fresh)
        self.assertIn("not an independently verified live prediction", fresh["reply"])
        self.assertNotIn("forecast window has elapsed", fresh["reply"])

    async def test_futuris_explicit_horizon_and_receipt_boundary(self):
        # Exercise actual read entry point; no live peer or database.
        cases = (
            ("active", -30, 30, None, "pending", True, "pending"),
            ("active", -120, -60, None, "pending", True, "unresolved"),
            ("active", -30, 30, "within_horizon", "pending", True, "pending"),
            ("active", -120, -60, "past_horizon", "unresolved", True, "unresolved"),
            ("active", -60, 0, "within_horizon", "pending", True, "unresolved"),
            ("active", -60, 0, "past_horizon", "unresolved", True, "unresolved"),
            ("expired", -120, -60, "past_horizon", "unresolved", True, "unresolved"),
            ("expired", -120, -60, None, "unresolved", True, "unresolved"),
            ("active", -30, 30, "past_horizon", "unresolved", False, None),
            ("active", -120, -60, "past_horizon", "pending", False, None),
            ("active", -30, 30, "within_horizon", "unresolved", False, None),
            ("expired", -30, 30, None, "unresolved", False, None),
            ("expired", -120, -60, "within_horizon", "unresolved", False, None),
            ("expired", -120, -60, "past_horizon", "pending", False, None),
            ("active", -120, -60, "inconsistent", "unresolved", False, None),
            ("active", -30, 30, "unknown", "pending", False, None),
            ("active", -30, 30, [], "pending", False, None),
        )
        for lifecycle, start, expiry, freshness, rst, success, display in cases:
            with self.subTest(lifecycle=lifecycle, freshness=freshness, rst=rst, expiry=expiry):
                payload = self.forecast()
                payload["forecast"].update(status=lifecycle, as_of=self.stamp(start),
                                           expires_at=self.stamp(expiry))
                if freshness is not None:
                    payload["forecast"]["horizon_status"] = freshness
                payload["resolution"] = {"status": rst}
                payload["evaluation"] = {"status": "not_evaluated"}
                result = await self.invoke("futuris", payload)
                self.assertEqual(result["metadata"]["success"], success, result)
                if success:
                    self.assertIn(f"Resolution: {display}.", result["reply"])
                    self.assertIn(f"Stored lifecycle status: {lifecycle}", result["reply"])
                else:
                    self.assertIn("No new task was dispatched", result["reply"])
                    self.assertNotIn("Latest stored Futuris forecast", result["reply"])
        self.assertEqual(len(self.calls), len(cases))
        self.assertTrue(all(call[0] == "GET" for call in self.calls))

    async def test_futuris_resolved_horizon_does_not_erase_outcome(self):
        for start, expiry, freshness in ((-50, 10, "within_horizon"),
                                         (-60, 0, "past_horizon")):
            payload = self.forecast()
            payload["forecast"].update(as_of=self.stamp(start), expires_at=self.stamp(expiry),
                                       horizon_status=freshness)
            result = await self.invoke("futuris", payload)
            self.assertTrue(result["metadata"]["success"], result)
            self.assertIn("Resolution: recorded.", result["reply"])
            self.assertIn("Recorded outcome:", result["reply"])
            self.assertIn("Evaluation: recorded.", result["reply"])

    async def test_futuris_partial_resolution_or_score_is_not_confirmed(self):
        cases = (
            ("inconsistent", "inconsistent", True),
            ("missing", "not_evaluated", True),
            ("recorded", "inconsistent", True),
            ("recorded", "recorded", False),
            ("recorded", "not_evaluated", False),
        )
        for rst, est, partial in cases:
            with self.subTest(resolution=rst, evaluation=est):
                payload = self.forecast()
                payload["forecast"]["horizon_status"] = "past_horizon"
                if rst != "recorded":
                    payload["resolution"] = {"status": rst}
                if est != "recorded":
                    payload["evaluation"] = {"status": est}
                result = await self.invoke("futuris", payload)
                meta = result["metadata"]
                assert meta["success"] is (not partial), result
                assert meta["specialist_result_confirmed"] is (not partial), result
                assert meta["partial_evidence"] is partial, result
                assert "Latest stored Futuris forecast" in result["reply"]
                assert ("Recorded outcome:" in result["reply"]) is (rst == "recorded")
                assert ("Absolute error:" in result["reply"]) is (est == "recorded")
                if rst != "recorded":
                    assert "no recorded outcome is asserted" in result["reply"]
                if est == "inconsistent":
                    assert "no verified score is asserted" in result["reply"]
        assert len(self.calls) == len(cases)
        assert all(call[0] == "GET" for call in self.calls)

    async def test_futuris_ambiguous_resolution_is_not_confirmed_ground_truth(self):
        # The producer preserves an actual stored resolution row marked
        # ambiguous, but neither a numeric actual nor event is ground truth.
        # A conforming producer never records a score for that method.
        cases = (
            ("ambiguous", 4, True, "not_applicable", True, "not_applicable"),
            ("ambiguous", None, True, "not_applicable", True, "not_applicable"),
            ("ambiguous", None, None, "not_applicable", True, "not_applicable"),
            ("ambiguous", 4, True, "inconsistent", True, "inconsistent"),
            ("ambiguous", 4, True, "recorded", True, "inconsistent"),
            ("human", 4, True, "not_evaluated", False, "not_evaluated"),
            ("human", None, True, "not_applicable", False, "not_applicable"),
            ("human", 4, True, "recorded", False, "recorded"),
            ("automatic", 4, True, "not_evaluated", False, "not_evaluated"),
            (None, 4, True, "recorded", False, "recorded"),  # legacy envelope
        )
        for method, actual, event, est, partial, displayed_est in cases:
            with self.subTest(method=method, actual=actual, est=est):
                payload = self.forecast()
                payload["forecast"]["horizon_status"] = "past_horizon"
                payload["resolution"].update(observed_value=actual, event_occurred=event)
                if method is not None:
                    payload["resolution"]["resolution_method"] = method
                if est != "recorded":
                    payload["evaluation"] = {"status": est}
                result = await self.invoke("futuris", payload)
                metadata = result["metadata"]
                assert metadata["partial_evidence"] is partial, result
                assert metadata["success"] is (not partial), result
                assert metadata["specialist_result_confirmed"] is (not partial), result
                assert "Latest stored Futuris forecast" in result["reply"]
                assert f"Evaluation: {displayed_est}." in result["reply"]
                assert ("Recorded outcome:" in result["reply"]) is (method != "ambiguous")
                assert ("Absolute error:" in result["reply"]) is (displayed_est == "recorded")
                if method == "ambiguous":
                    assert "resolution method is ambiguous" in result["reply"]
                    assert "ground truth are not established" in result["reply"]
                    assert "event occurred:" not in result["reply"]
        assert len(self.calls) == len(cases)
        assert all(call[0] == "GET" for call in self.calls)
