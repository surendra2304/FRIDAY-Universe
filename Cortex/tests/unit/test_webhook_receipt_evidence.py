"""Mounted outbound webhook receipt evidence with in-process transport only."""

import httpx
import pytest
from fastapi import FastAPI

from cortex_api import advanced_operations_router as operations
from cortex_integrations.webhook_dispatcher import CryptographicWebhookDispatcher


@pytest.mark.asyncio
@pytest.mark.parametrize("events,expected_status,expected_code,expected_body,expected_error", [
    ([503, "timeout"], "DEAD_LETTERED", None, None, "ReadTimeout"),
    ([503, 503], "DEAD_LETTERED", 503, "fixture response 2", "HTTP 503"),
    (["timeout", 200], "DELIVERED", 200, "fixture response 2", None),
    ([200], "DELIVERED", 200, "fixture response 1", None),
])
async def test_mounted_webhook_receipt_reports_last_observed_attempt(
    monkeypatch, events, expected_status, expected_code, expected_body, expected_error,
):
    calls = []
    def transport(request):
        calls.append(request)
        event = events[len(calls) - 1]
        if event == "timeout":
            raise httpx.ReadTimeout("private-fixture-transport-detail", request=request)
        return httpx.Response(event, text=f"fixture response {len(calls)}", request=request)

    dispatcher = CryptographicWebhookDispatcher()
    async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as mock_client:
        original_dispatch = dispatcher.dispatch

        async def dispatch_without_network(**kwargs):
            return await original_dispatch(**kwargs, client=mock_client, backoff_base_seconds=0)

        monkeypatch.setattr(dispatcher, "dispatch", dispatch_without_network)
        monkeypatch.setattr(operations, "_webhook_dispatcher", dispatcher)
        # New FastAPI versions may keep included routers lazy in app.routes.
        # Identify the actual declared APIRoute on its original router.
        route = next(r for r in operations.router.routes
                     if getattr(r, "endpoint", None) is operations.dispatch_signed_webhook)
        assert route.path == "/v1/integrations/webhooks/dispatch"
        app = FastAPI()
        app.include_router(operations.router)
        # Override only the role dependency of this in-process fixture; no
        # production auth/session/DB/provider or network calls.
        assert len(route.dependant.dependencies) == 1
        app.dependency_overrides[route.dependant.dependencies[0].call] = lambda: {"tenant_id": "fixture-tenant"}
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as client:
            response = await client.post("/v1/integrations/webhooks/dispatch", json={
                "endpoint_url": "https://fixture.invalid/hook",
                "event_type": "fixture.event",
                "payload_data": {"tenant_id": "fixture-tenant", "value": 1},
                "webhook_secret": "synthetic-signing-fixture",
                "max_retries": len(events),
            })
    assert response.status_code == 200
    receipt = response.json()
    assert receipt["status"] == expected_status
    assert receipt["attempt_count"] == len(calls) == len(events)
    assert receipt["http_status"] == expected_code
    assert receipt["response_snippet"] == expected_body
    if expected_error is None:
        assert receipt["error_message"] is None
    else:
        assert receipt["error_message"].startswith(expected_error)
    assert "private-fixture-transport-detail" not in response.text
    assert receipt["completed_at"] and receipt["dispatched_at"]
    assert len(dispatcher.delivery_history) == 1
    assert dispatcher.delivery_history[0].model_dump() == receipt
    assert all(request.url.host == "fixture.invalid" for request in calls)


@pytest.mark.asyncio
@pytest.mark.parametrize("payload_data,expected_status", [
    ({"value": 1}, 200),
    ({"tenant_id": "fixture-tenant", "value": 1}, 200),
    ({"tenant_id": None}, 403),
    ({"tenant_id": False}, 403),
    ({"tenant_id": 0}, 403),
    ({"tenant_id": ""}, 403),
    ({"tenant_id": []}, 403),
    ({"tenant_id": "other-private-tenant"}, 403),
    ({"tenant_id": True}, 403),
])
async def test_mounted_webhook_rejects_invalid_nested_tenant(
    monkeypatch, payload_data, expected_status,
):
    """The authenticated tenant is authoritative; no invalid data reaches transport."""
    import json

    calls = []

    def transport(request):
        calls.append(request)
        return httpx.Response(200, text="fixture delivered", request=request)

    dispatcher = CryptographicWebhookDispatcher()
    async with httpx.AsyncClient(transport=httpx.MockTransport(transport)) as mock_client:
        original_dispatch = dispatcher.dispatch

        async def dispatch_without_network(**kwargs):
            return await original_dispatch(**kwargs, client=mock_client, backoff_base_seconds=0)

        monkeypatch.setattr(dispatcher, "dispatch", dispatch_without_network)
        monkeypatch.setattr(operations, "_webhook_dispatcher", dispatcher)
        route = next(r for r in operations.router.routes
                     if getattr(r, "endpoint", None) is operations.dispatch_signed_webhook)
        assert route.path == "/v1/integrations/webhooks/dispatch"
        app = FastAPI()
        app.include_router(operations.router)
        assert len(route.dependant.dependencies) == 1
        app.dependency_overrides[route.dependant.dependencies[0].call] = lambda: {"tenant_id": "fixture-tenant"}
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as client:
            response = await client.post(route.path, json={
                "endpoint_url": "https://fixture.invalid/hook",
                "event_type": "fixture.event",
                "payload_data": payload_data,
                "webhook_secret": "synthetic-signing-fixture",
                "max_retries": 1,
            })

    assert response.status_code == expected_status
    if expected_status == 403:
        assert response.json() == {"detail": "Tenant isolation mismatch."}
        assert not calls
        assert not dispatcher.delivery_history
    else:
        assert len(calls) == len(dispatcher.delivery_history) == 1
        assert calls[0].url.host == "fixture.invalid"
        assert calls[0].headers["X-Cortex-Tenant-Id"] == "fixture-tenant"
        body = json.loads(calls[0].content)
        assert body["tenant_id"] == "fixture-tenant"
        assert body["data"] == payload_data
        assert response.json()["status"] == "DELIVERED"
