"""Offline strict free-probe transport tests. No real credentials or networking."""
import asyncio
import json
import unittest
from unittest.mock import patch

import httpx
from strict_free_probe import MODEL, ENDPOINT, run_probe


class Body(httpx.AsyncByteStream):
    def __init__(self, b):
        self.b = b

    async def __aiter__(self):
        yield self.b


def success():
    return {
        "model": MODEL, "provider": "NVIDIA",
        "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": "42"}}],
        "usage": {"cost": 0, "is_byok": False, "prompt_tokens": 12, "completion_tokens": 2, "total_tokens": 14},
    }


class ProbeTests(unittest.IsolatedAsyncioTestCase):
    async def call(self, data=None, *, raw=None, status=200, headers=None):
        requests = []
        def handler(req):
            requests.append(req)
            self.assertEqual(str(req.url), ENDPOINT)
            self.assertEqual(req.method, "POST")
            self.assertEqual(req.headers["authorization"], "Bearer synthetic-test-key")
            payload = json.loads(req.content)
            self.assertEqual(payload["model"], MODEL)
            self.assertEqual(payload["provider"], {"only": ["nvidia"], "allow_fallbacks": False,
                                                  "max_price": {"prompt": 0, "completion": 0, "request": 0}})
            self.assertNotIn("models", payload)
            self.assertNotIn("tools", payload)
            self.assertEqual(payload["plugins"], [])
            self.assertFalse(payload["stream"])
            self.assertEqual(payload["max_tokens"], 256)
            return httpx.Response(status, headers=headers or {"content-type": "application/json"},
                                  stream=Body(raw if raw is not None else json.dumps(data).encode()))
        got = await run_probe("synthetic-test-key", shared_capacity_policy_verified=True,
                              transport=httpx.MockTransport(handler))
        self.assertEqual(len(requests), 1)
        return got

    async def test_known_answer_and_actual_usage(self):
        got = await self.call(success())
        self.assertEqual(got.status, "VERIFIED")
        self.assertEqual(got.served_model, MODEL)
        self.assertEqual(got.served_provider, "NVIDIA")
        self.assertTrue(got.answer_verified)
        self.assertEqual((got.cost_credits, got.prompt_tokens, got.completion_tokens), (0, 12, 2))

    async def test_dated_alias(self):
        value = success()
        value["model"] = "nvidia/nemotron-3.5-lightning-20260807:free"
        self.assertEqual((await self.call(value)).status, "VERIFIED")

    async def test_paid_or_other_model_rejected(self):
        for model in (MODEL.removesuffix(":free"), "openrouter/free", "different:free"):
            with self.subTest(model=model):
                value = success()
                value["model"] = model
                self.assertEqual((await self.call(value)).status, "MODEL_UNVERIFIED")

    async def test_other_provider_rejected(self):
        value = success()
        value["provider"] = "Someone Else"
        self.assertEqual((await self.call(value)).status, "PROVIDER_UNVERIFIED")

    async def test_invalid_cost_rejected(self):
        for cost in (None, False, "0", 0.01, -1):
            with self.subTest(cost=cost):
                value = success()
                value["usage"]["cost"] = cost
                got = await self.call(value)
                self.assertEqual(got.status, "COST_UNVERIFIED")
                self.assertIsNone(got.cost_credits)

    async def test_missing_cost_rejected(self):
        value = success()
        del value["usage"]["cost"]
        self.assertEqual((await self.call(value)).status, "COST_UNVERIFIED")

    async def test_byok_unknown_or_true_rejected(self):
        for flag in (None, True, 0, "false"):
            with self.subTest(flag=flag):
                value = success()
                value["usage"]["is_byok"] = flag
                self.assertEqual((await self.call(value)).status, "SHARED_CAPACITY_UNVERIFIED")

    async def test_bad_usage_rejected(self):
        for value_set in ((12, 0, 12), (True, 2, 3), (12, 2, 15), (12, 257, 269)):
            with self.subTest(value_set=value_set):
                value = success()
                value["usage"].update(zip(("prompt_tokens", "completion_tokens", "total_tokens"), value_set))
                self.assertEqual((await self.call(value)).status, "USAGE_UNVERIFIED")

    async def test_wrong_answer_does_not_leak_text(self):
        value = success()
        value["choices"][0]["message"]["content"] = "MARKED_PRIVATE_CONTENT"
        got = await self.call(value)
        self.assertEqual(got.status, "WRONG_ANSWER")
        self.assertFalse(got.answer_verified)
        self.assertNotIn("MARKED_PRIVATE_CONTENT", repr(got))

    async def test_truncated_or_empty_no_fake_success(self):
        value = success()
        value["choices"][0]["finish_reason"] = "length"
        self.assertEqual((await self.call(value)).status, "INCOMPLETE")
        value = success()
        value["choices"] = []
        self.assertEqual((await self.call(value)).status, "MALFORMED")
        value = success()
        value["choices"][0]["message"]["content"] = None
        self.assertEqual((await self.call(value)).status, "INCOMPLETE")

    async def test_redirect_and_rate_limit_never_retry(self):
        for status in (301, 307, 402, 429, 503):
            with self.subTest(status=status):
                got = await self.call(raw=b"MARKED_PRIVATE_CONTENT", status=status,
                                      headers={"location": "https://other.invalid/", "content-type": "text/plain"})
                self.assertEqual(got.status, "HTTP_REJECTED")
                self.assertEqual(got.http_status, status)

    async def test_bad_json_and_duplicate(self):
        for raw in (b"{", b'{"x":1,"x":2}', b'{"x":NaN}', b'[]'):
            self.assertEqual((await self.call(raw=raw)).status, "MALFORMED")

    async def test_oversize_and_encoded(self):
        self.assertEqual((await self.call(raw=b"x"*65537)).status, "OVERSIZE")
        self.assertEqual((await self.call(raw=b"x",headers={"content-type":"application/json",
                                                                "content-encoding":"gzip"})).status, "ENCODING_REJECTED")

    async def test_policy_precondition_and_no_credentials_no_calls(self):
        def forbidden(req):
            self.fail("No transport call allowed")
        adapter = httpx.MockTransport(forbidden)
        self.assertEqual((await run_probe("synthetic", transport=adapter)).status, "ACCOUNT_POLICY_UNVERIFIED")
        self.assertEqual((await run_probe("synthetic", shared_capacity_policy_verified=1,
                                         transport=adapter)).status, "ACCOUNT_POLICY_UNVERIFIED")
        self.assertEqual((await run_probe("", shared_capacity_policy_verified=True,
                                         transport=adapter)).status, "CREDENTIAL_UNAVAILABLE")

    async def test_deadline_cancels_one_call(self):
        count = 0
        cancelled = False
        async def slow(req):
            nonlocal count, cancelled
            count += 1
            try:
                await asyncio.sleep(1)
            except asyncio.CancelledError:
                cancelled = True
                raise
        with patch("strict_free_probe.DEADLINE", 0.02):
            got = await run_probe("synthetic", shared_capacity_policy_verified=True,
                                  transport=httpx.MockTransport(slow))
        self.assertEqual(got.status, "TIMEOUT")
        self.assertEqual(count, 1)
        self.assertTrue(cancelled)

    async def test_transport_error_no_secret_no_retry(self):
        count = 0
        def fail(req):
            nonlocal count
            count += 1
            raise httpx.ConnectError("MARKED_PRIVATE_CONTENT", request=req)
        got = await run_probe("synthetic", shared_capacity_policy_verified=True,
                              transport=httpx.MockTransport(fail))
        self.assertEqual(count, 1)
        self.assertEqual(got.status, "TRANSPORT_UNAVAILABLE")
        self.assertNotIn("MARKED_PRIVATE_CONTENT", repr(got))


if __name__ == "__main__":
    unittest.main()
