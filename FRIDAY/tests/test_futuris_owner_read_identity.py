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
                "status":"resolved","evidence_class":"synthetic","evidence_class_recorded":True,"data_status":"recorded","prediction":3},
                "resolution":{"status":"recorded","forecast_id":"f1","observed_value":4,"resolved_at":self.stamp(-10)},
                "evaluation":{"status":"recorded","forecast_id":"f1","abs_error":1,"scored_at":self.stamp(-5)}}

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
