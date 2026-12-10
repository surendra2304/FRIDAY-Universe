"""Count real HTTP requests at a loopback provider, not at a mocked client."""
from collections import Counter
from datetime import datetime, timezone
from types import SimpleNamespace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread
from unittest.mock import AsyncMock

import httpx
import pytest
from fastapi import FastAPI

from app.api import v1_core_routes
from app.providers import gemini
from app.providers import quota_ledger as ledger_module
from app.providers.base import ProviderMessage, ProviderRequest
from app.providers.errors import GeminiAdmissionDenied


@pytest.mark.asyncio
async def test_exactly_ten_http_calls_then_restart_denial_and_independent_key(tmp_path, monkeypatch):
    observed = []

    class FixtureProvider(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            observed.append((
                self.headers.get("x-goog-api-key"),
                self.path,
                body["contents"][0]["parts"][0]["text"],
            ))
            result = json.dumps({
                "candidates": [{"content": {"parts": [{"text": "owned fixture answer"}]}}],
                "usageMetadata": {"promptTokenCount": 7, "candidatesTokenCount": 2},
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(result)))
            self.end_headers()
            self.wfile.write(result)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), FixtureProvider) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.025}, daemon=True)
        thread.start()
        try:
            monkeypatch.setattr(gemini.GeminiProvider, "BASE_URL", f"http://127.0.0.1:{server.server_port}/v1beta")
            monkeypatch.setattr(ledger_module, "GEMINI_DAILY_REQUEST_LIMIT", 10)
            monkeypatch.setattr(ledger_module, "WARN_FRACTION", 0.80)
            reset = datetime(2026, 12, 10, 8, tzinfo=timezone.utc)
            clock = SimpleNamespace(now=reset.timestamp() - 2)
            monkeypatch.setattr(ledger_module, "time", SimpleNamespace(time=lambda: clock.now))

            def reopen():
                ledger = ledger_module.QuotaLedger(ledger_dir=tmp_path)
                monkeypatch.setattr(gemini, "quota_ledger", ledger)
                monkeypatch.setattr(v1_core_routes, "quota_ledger", ledger)
            reopen()
            app = FastAPI()
            app.include_router(v1_core_routes.v1_router)
            fixture_a, fixture_b = "owned-fixture-a", "owned-fixture-b"
            req = ProviderRequest(model="owned-model", messages=[ProviderMessage(role="user", content="owned prompt")])
            async with (
                httpx.AsyncClient(trust_env=False, timeout=2.0) as client,
                httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://owned-gateway") as status,
            ):
                async def quota():
                    res = await status.get("/v1/quota")
                    assert res.status_code == 200
                    return res.json()

                monkeypatch.setattr(gemini, "get_shared_client", AsyncMock(return_value=client))
                provider = gemini.GeminiProvider(api_key=fixture_a)
                for used in range(1, 11):
                    assert (await provider.generate(req)).content == "owned fixture answer"
                    expected = {7: "ok", 8: "warning", 10: "exhausted"}
                    if used in expected:
                        snapshot = await quota()
                        [row] = snapshot["providers"]["gemini"]["daily_buckets"]
                        assert (row["requests"], row["state"]) == (used, expected[used])
                        assert datetime.fromisoformat(snapshot["window_reset"]["next_reset_utc"]) == reset
                with pytest.raises(GeminiAdmissionDenied) as refused:
                    await provider.generate(req)
                assert refused.value.reason == "exhausted"
                assert len(observed) == 10
                # Reopen the ledger and adapter. The exhausted key must still
                # send no HTTP at all, while the independent key can proceed.
                reopen()
                with pytest.raises(GeminiAdmissionDenied, match="exhausted"):
                    await gemini.GeminiProvider(api_key=fixture_a).generate(req)
                assert (await gemini.GeminiProvider(api_key=fixture_b).generate(req)).content == "owned fixture answer"
                assert Counter(key for key, _, _ in observed) == {fixture_a: 10, fixture_b: 1}
                prior = await quota()
                rows = prior["providers"]["gemini"]["daily_buckets"]
                assert {(r["requests"], r["successes"], r["admitted_unsettled"]) for r in rows} == {
                    (10, 10, 0), (1, 1, 0),
                }

                clock.now = reset.timestamp() + 1
                assert (await gemini.GeminiProvider(api_key=fixture_a).generate(req)).content == "owned fixture answer"
                fresh = await quota()
                [current] = fresh["providers"]["gemini"]["daily_buckets"]
                assert (current["requests"], current["state"]) == (1, "ok")
                assert prior["pacific_date"] != fresh["pacific_date"]

            assert Counter(key for key, _, _ in observed) == {fixture_a: 11, fixture_b: 1}
            assert {(path, prompt) for _, path, prompt in observed} == {
                ("/v1beta/models/owned-model:generateContent", "owned prompt"),
            }
            raw = "".join(file.read_text() for file in tmp_path.glob("*.jsonl"))
            assert fixture_a not in raw and fixture_b not in raw
        finally:
            server.shutdown()
            thread.join(timeout=2.0)
