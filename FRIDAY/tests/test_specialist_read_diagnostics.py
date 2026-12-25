"""Metadata-only failure diagnosis for configured specialist reads."""
from types import SimpleNamespace

import httpx
import pytest

from friday.agent import specialist_result_reads as readers
from friday.agent.specialist_read_contracts import execute_discovered_read_plan


@pytest.mark.asyncio
@pytest.mark.parametrize("fault,kind,hint", [
    (401, "authorization_denied", "access was denied"),
    (403, "authorization_denied", "access was denied"),
    (404, "endpoint_not_found", "verify the deployed route and version"),
    (429, "rate_limited", "wait for its read allowance"),
    (500, "service_error", "check its stored-read readiness"),
    (503, "temporarily_unavailable", "check its readiness"),
    (307, "unexpected_redirect", "without following the redirect"),
    (422, "request_rejected", "verify its read contract"),
    ("timeout", "read_timeout", "read deadline elapsed"),
    ("connect", "transport_error", "could not be reached reliably"),
    ("invalid", "invalid_response", "response could not be validated"),
])
async def test_exact_reader_diagnoses_without_following_retries_or_leak(monkeypatch, fault, kind, hint):
    calls = []
    secret_marker = "PRIVATE_FIXTURE_MUST_NEVER_LEAK"
    def transport(request):
        calls.append((request.method, request.url.path))
        if fault == "timeout":
            raise httpx.ReadTimeout(secret_marker, request=request)
        if fault == "connect":
            raise httpx.ConnectError(secret_marker, request=request)
        if fault == "invalid":
            return httpx.Response(200, content=secret_marker)
        return httpx.Response(fault, content=secret_marker,
                              headers={"Location": "https://fixture.invalid/do-not-follow",
                                       "Retry-After": "600"})
    actual = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient",
                        lambda *a, **kw: actual(*a, transport=httpx.MockTransport(transport), **kw))
    fleet = SimpleNamespace(forge_url="https://forge.fixture", forge_key="f" * 40,
                            sentinel_url="https://sentinel.fixture", sentinel_key="s" * 40)
    result = await readers.reply_single_read(fleet, "forge", True)
    meta = result["metadata"]
    assert not meta["success"] and not meta["specialist_result_confirmed"]
    assert meta["read_failure_kind"] == kind and meta["automatic_retry"] is False
    assert hint in result["reply"] and "No new task was dispatched." in result["reply"]
    assert secret_marker not in repr(result)
    assert "fixture.invalid" not in repr(result)
    assert len(meta["http_receipts"]) == 1
    assert meta["http_receipts"][0]["http_status"] == (fault if isinstance(fault, int) else 200 if fault == "invalid" else None)
    assert calls == [("GET", readers._ENDPOINTS["forge"])]

    # Verify the real semantic plan ingress relays the readable diagnosis.
    calls.clear()
    result = await execute_discovered_read_plan(
        fleet, {"operations": [{"capability_id": "sentinel.open_findings", "arguments": {}}]},
        owner_read_authorized=True,
    )
    assert result["metadata"]["plan_validated"]
    assert not result["metadata"]["success"]
    assert hint in result["reply"] and "No new task was dispatched." in result["reply"]
    assert secret_marker not in repr(result) and "fixture.invalid" not in repr(result)
    assert calls == [("GET", readers._ENDPOINTS["sentinel"])]
