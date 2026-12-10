"""Actual Gemini adapter + gateway with an isolated daily quota and no network."""
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
import socket
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch

import httpx

import app.providers
from app.providers import gateway, gemini, quota_ledger as ledger_module
from app.providers.base import ProviderMessage, ProviderRequest
from app.providers.errors import GeminiAdmissionDenied


class FixtureClient:
    def __init__(self):
        self.calls = []
        self.reply = self.ok
        self.before_reply = None

    @staticmethod
    def ok(_):
        return httpx.Response(200, json={
            "candidates": [{"content": {"parts": [{"text": "fixture answer"}]}}],
            "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 4},
        })

    async def post(self, url, *, headers, **kw):
        self.calls.append(("post", url, headers["x-goog-api-key"]))
        if self.before_reply:
            await self.before_reply()
        return self.reply(url)

    @asynccontextmanager
    async def stream(self, method, url, *, headers, **kw):
        self.calls.append(("stream", url, headers["x-goog-api-key"]))

        async def lines():
            yield 'data: {"candidates":[{"content":{"parts":[{"text":"fixture chunk"}]}}]}'
            yield 'data: [DONE]'

        yield SimpleNamespace(status_code=200, aiter_lines=lines)


class OfflineGeminiDailyAdmission(unittest.IsolatedAsyncioTestCase):
    key = "owned-fixture-key-a"
    other_key = "owned-fixture-key-b"
    model = "owned-fixture-model"

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.ledger = ledger_module.QuotaLedger(ledger_dir=self.directory)
        self.http = FixtureClient()
        for override in (
            patch.object(ledger_module, "GEMINI_DAILY_REQUEST_LIMIT", 5),
            patch.object(ledger_module, "WARN_FRACTION", 0.8),
            patch.object(gemini, "quota_ledger", self.ledger),
            patch.object(gateway, "quota_ledger", self.ledger),
            patch.object(gemini, "get_shared_client", AsyncMock(return_value=self.http)),
            patch.object(gemini, "settings", SimpleNamespace(get_provider_keys=lambda _: [], GEMINI_FLASH_THINKING_BUDGET=0)),
            patch.object(socket.socket, "connect", side_effect=AssertionError("offline fixture")),
        ):
            override.start()
            self.addCleanup(override.stop)

    def request(self, model=None):
        return ProviderRequest(messages=[ProviderMessage(role="user", content="fixture")], model=model or self.model)

    def seed(self, n, model=None, key=None):
        for _ in range(n):
            self.ledger.record(provider="gemini", model=model or self.model,
                               api_key=key or self.key, outcome="success")

    def bucket(self, model=None, key=None, ledger=None):
        rows = (ledger or self.ledger).snapshot()["providers"]["gemini"]["daily_buckets"]
        fp = ledger_module.key_fingerprint(key or self.key)
        return next(r for r in rows if r["key_fingerprint"] == fp and r["model"] == (model or self.model))

    def bus(self):
        bus = gateway.ModelGateway.__new__(gateway.ModelGateway)
        bus.key_pools = {"gemini": gateway.KeyPool("gemini", [self.key])}
        bus.rate_limiters = {"gemini": SimpleNamespace(
            acquire=AsyncMock(return_value=None), release=Mock(),
        )}
        bus.health_tracker = Mock()

        async def no_fallback(**kw):
            raise kw["last_error"]

        bus._execute_dynamic_fallback = no_fallback
        return bus

    def route_fixtures(self):
        from contextlib import ExitStack
        stack = ExitStack()
        stack.enter_context(patch.object(gateway, "provider_has_credentials", return_value=True))
        stack.enter_context(patch.object(gateway.settings, "LOCAL_PREFERRED", False))
        stack.enter_context(patch.object(gateway.settings, "LOCAL_ENABLED", False))
        stack.enter_context(patch.object(
            app.providers, "get_provider", side_effect=lambda provider, api_key=None:
            gemini.GeminiProvider(api_key=api_key or self.key),
        ))
        return stack

    async def test_real_gateway_stops_sixth_call_and_only_counts_fifth_once(self):
        self.seed(4)
        self.assertEqual(self.bucket()["state"], "warning")
        bus = self.bus()
        with self.route_fixtures():
            response = await bus.execute("gemini", self.request())
            self.assertEqual(response.content, "fixture answer")
            with self.assertRaises(GeminiAdmissionDenied) as refused:
                await bus.execute("gemini", self.request())
        self.assertEqual(refused.exception.reason, "exhausted")
        self.assertEqual(len(self.http.calls), 1)
        row = self.bucket()
        self.assertEqual((row["requests"], row["successes"], row["total_tokens"]), (5, 5, 14))
        self.assertEqual(row["state"], "exhausted")
        self.assertEqual(row["admitted_unsettled"], 0)
        self.assertEqual(bus.health_tracker.record_failure.call_count, 0)
        self.assertEqual(gateway.routing_receipts(1)[0]["fallback_reason"], "gemini_local_quota_exhausted")

    async def test_only_one_last_slot_while_in_flight_and_reopen_keeps_it_charged(self):
        self.seed(4)
        started, release = asyncio.Event(), asyncio.Event()

        async def block():
            started.set()
            await release.wait()

        self.http.before_reply = block
        provider = gemini.GeminiProvider(api_key=self.key)
        active = asyncio.create_task(provider.generate(self.request()))
        try:
            await asyncio.wait_for(started.wait(), 2)
            with self.assertRaises(GeminiAdmissionDenied):
                await provider.generate(self.request())
            reopened = ledger_module.QuotaLedger(ledger_dir=self.directory)
            row = self.bucket(ledger=reopened)
            self.assertEqual((row["requests"], row["admitted_unsettled"]), (5, 1))
            self.assertEqual(len(self.http.calls), 1)
        finally:
            release.set()
            await active
        reopened = ledger_module.QuotaLedger(ledger_dir=self.directory)
        self.assertEqual((self.bucket(ledger=reopened)["requests"],
                          self.bucket(ledger=reopened)["admitted_unsettled"]), (5, 0))
        journal = next(self.directory.glob("*.jsonl"))
        evidence = journal.read_text()
        self.assertNotIn(self.key, evidence)
        phase_records = [line for line in evidence.splitlines() if '"attempt_id"' in line]
        with journal.open("a") as duplicate_delivery:
            for line in phase_records:
                duplicate_delivery.write(line + "\n")
        replayed = ledger_module.QuotaLedger(ledger_dir=self.directory)
        self.assertEqual((self.bucket(ledger=replayed)["requests"],
                          self.bucket(ledger=replayed)["successes"]), (5, 5))

    async def test_internal_model_fallback_must_get_its_own_admission(self):
        fallback = "gemini-3.6-flash"
        self.seed(5, model=fallback)
        self.http.reply = lambda url: httpx.Response(503, text="synthetic unavailable")
        with self.assertRaises(GeminiAdmissionDenied) as denied:
            await gemini.GeminiProvider(api_key=self.key).generate(self.request())
        self.assertEqual(denied.exception.model, fallback)
        self.assertEqual(len(self.http.calls), 1)
        self.assertNotIn(fallback, self.http.calls[0][1])
        self.assertEqual(self.bucket()["unavailable"], 1)
        self.assertEqual(self.bucket(model=fallback)["requests"], 5)

    async def test_waterfall_does_not_bypass_the_adapter_admission(self):
        self.seed(5)
        bus = self.bus()
        original_error = RuntimeError("owned fixture primary did not answer")
        route = SimpleNamespace(fallback_provider="gemini", fallback_model=self.model)
        policy = SimpleNamespace(
            get_waterfall_sequence=lambda p: [("gemini", self.model)],
            get_fallback_provider=lambda *a, **kw: route,
        )
        with self.route_fixtures(), patch.object(
            gateway, "provider_has_credentials", side_effect=lambda provider: provider == "gemini",
        ), patch.object(gateway, "ProviderSwitchingPolicy", policy), patch.object(
            gateway, "SwitchReason", SimpleNamespace(TIMEOUT="fixture-timeout"),
        ):
            with self.assertRaises(RuntimeError) as refused:
                await gateway.ModelGateway._execute_dynamic_fallback(
                    bus, "groq", self.request(), "general", "fixture",
                    original_error, time.monotonic() + 2,
                )
        self.assertIs(refused.exception, original_error)
        self.assertEqual(self.http.calls, [])
        self.assertEqual(self.bucket()["requests"], 5)

    async def test_gateway_stream_close_does_not_refund_or_double_count(self):
        self.seed(4)
        bus = self.bus()
        with self.route_fixtures():
            live = bus.stream("gemini", self.request())
            self.assertEqual(await anext(live), "fixture chunk")
            await live.aclose()
            blocked = bus.stream("gemini", self.request())
            with self.assertRaises(GeminiAdmissionDenied):
                await anext(blocked)
        row = self.bucket()
        self.assertEqual((row["requests"], row["cancelled"], row["admitted_unsettled"]), (5, 1, 0))
        self.assertEqual([call[0] for call in self.http.calls], ["stream"])

    async def test_explicit_provider_429_blocks_same_key_before_configured_count(self):
        self.http.reply = lambda url: httpx.Response(429, text="synthetic daily limit")
        one = gemini.GeminiProvider(api_key=self.key)
        with self.assertRaisesRegex(RuntimeError, "rate limit"):
            await one.generate(self.request())
        with self.assertRaises(GeminiAdmissionDenied):
            await one.generate(self.request())
        self.assertEqual(len(self.http.calls), 1)
        self.assertTrue(self.bucket()["exhausted_by_provider_429"])
        self.http.reply = self.http.ok
        other = gemini.GeminiProvider(api_key=self.other_key)
        self.assertEqual((await other.generate(self.request())).content, "fixture answer")
        self.assertEqual(self.bucket(key=self.other_key)["requests"], 1)

    async def test_pacific_reset_and_delayed_outcome_do_not_spend_new_day(self):
        stamp = datetime(2026, 12, 10, 7, 59, 59, tzinfo=timezone.utc).timestamp()
        clock = SimpleNamespace(now=stamp)
        with patch.object(ledger_module, "time", SimpleNamespace(time=lambda: clock.now)):
            ledger = ledger_module.QuotaLedger(ledger_dir=self.directory)
            with patch.object(ledger_module, "GEMINI_DAILY_REQUEST_LIMIT", 1):
                yesterday, reason = ledger.start_gemini_attempt(self.model, self.key)
                self.assertIsNone(reason)
                self.assertEqual(ledger.start_gemini_attempt(self.model, self.key), (None, "exhausted"))
                clock.now += 1
                today, reason = ledger.start_gemini_attempt(self.model, self.key)
                self.assertIsNone(reason)
                ledger.finish_gemini_attempt(yesterday, "success")
                ledger.finish_gemini_attempt(today, "success")
                ledger.finish_gemini_attempt(today, "error")
                row = self.bucket(ledger=ledger_module.QuotaLedger(ledger_dir=self.directory))
                self.assertEqual((row["requests"], row["successes"], row["errors"]), (1, 1, 0))

    async def test_damaged_or_unwritable_ledger_refuses_before_transport(self):
        damaged = self.directory / f"quota_ledger-{ledger_module.pacific_date(ledger_module.time.time())}.jsonl"
        damaged.write_text('{"unfinished"')
        ledger = ledger_module.QuotaLedger(ledger_dir=self.directory)
        with patch.object(gemini, "quota_ledger", ledger):
            with self.assertRaises(GeminiAdmissionDenied) as refused:
                await gemini.GeminiProvider(api_key=self.key).generate(self.request())
            self.assertEqual(refused.exception.reason, "ledger_unavailable")
        with patch.object(self.ledger, "_persist", return_value=False):
            with self.assertRaises(GeminiAdmissionDenied):
                await gemini.GeminiProvider(api_key=self.key).generate(self.request())
        self.assertEqual(self.http.calls, [])
