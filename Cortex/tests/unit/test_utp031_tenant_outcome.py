"""UTP-031: one tenant-scoped call outcome after an interrupted call.

The completion event is delivered twice across a simulated disconnect; the
retry must not create a second outcome. An unrelated tenant sees nothing,
a missing tenant identity prevents the write, and partial input is marked
incomplete with the missing fields named instead of guessed.
"""

import os
import sys

sys.path.insert(0, os.path.abspath("packages/core/src"))
sys.path.insert(0, os.path.abspath("packages/event_schema/src"))
sys.path.insert(0, os.path.abspath("packages/agents/src"))
sys.path.insert(0, os.path.abspath("packages/ai_universe_adapter/src"))
sys.path.insert(0, os.path.abspath("apps/api/src"))

from Cortex.tests.conftest import auth_headers

EVENT = {
    "event_id": "call_evt_utp031_1",
    "disposition": "connected_follow_up",
    "occurred_at": "2026-12-24T08:00:00+00:00",
    "follow_up_state": "scheduled",
}


def _lead(client, headers):
    created = client.post(
        "/v1/leads",
        headers=headers,
        json={"status": "new", "source": "utp031-test", "metadata": {}},
    )
    assert created.status_code == 200
    return created.json()["lead"]["id"]


def test_outcome_recorded_once_across_disconnect_retry(api_client):
    client = api_client
    alpha = auth_headers(tenant_id="tenant_alpha_utp031")
    lead_id = _lead(client, alpha)

    first = client.post(f"/v1/leads/{lead_id}/call-outcome", headers=alpha, json=dict(EVENT))
    assert first.status_code == 200
    assert first.json()["duplicate"] is False
    outcome = first.json()["outcome"]
    assert outcome["lead_id"] == lead_id
    assert outcome["occurred_at"] == EVENT["occurred_at"]
    assert outcome["disposition"] == EVENT["disposition"]
    assert outcome["follow_up_state"] == EVENT["follow_up_state"]
    assert outcome["complete"] is True
    assert outcome["missing_fields"] == []

    retry = client.post(f"/v1/leads/{lead_id}/call-outcome", headers=alpha, json=dict(EVENT))
    assert retry.status_code == 200
    assert retry.json()["duplicate"] is True
    assert retry.json()["outcome"]["id"] == outcome["id"]

    listed = client.get(f"/v1/leads/{lead_id}/call-outcomes", headers=alpha)
    assert listed.status_code == 200
    assert listed.json()["count"] == 1


def test_unrelated_tenant_sees_nothing_and_cannot_write(api_client):
    client = api_client
    alpha = auth_headers(tenant_id="tenant_alpha_utp031")
    beta = auth_headers(tenant_id="tenant_beta_utp031")
    lead_id = _lead(client, alpha)
    client.post(f"/v1/leads/{lead_id}/call-outcome", headers=alpha, json=dict(EVENT))

    assert client.get(f"/v1/leads/{lead_id}/call-outcomes", headers=beta).status_code == 404
    refused = client.post(
        f"/v1/leads/{lead_id}/call-outcome",
        headers=beta,
        json={**EVENT, "event_id": "call_evt_beta"},
    )
    assert refused.status_code == 404
    assert client.get(f"/v1/leads/{lead_id}/call-outcomes", headers=alpha).json()["count"] == 1


def test_missing_tenant_identity_prevents_write(api_client):
    client = api_client
    alpha = auth_headers(tenant_id="tenant_alpha_utp031")
    lead_id = _lead(client, alpha)
    # A token minted without a tenant claim falls back to the shared
    # tenant_default in auth; the outcome write must refuse it.
    no_tenant = auth_headers(tenant_id="tenant_default")
    refused = client.post(f"/v1/leads/{lead_id}/call-outcome", headers=no_tenant, json=dict(EVENT))
    assert refused.status_code == 403
    assert client.get(f"/v1/leads/{lead_id}/call-outcomes", headers=alpha).json()["count"] == 0


def test_partial_input_marked_incomplete_without_guesses(api_client):
    client = api_client
    alpha = auth_headers(tenant_id="tenant_alpha_utp031")
    lead_id = _lead(client, alpha)

    partial = {"event_id": "call_evt_utp031_partial", "disposition": "no_answer"}
    recorded = client.post(f"/v1/leads/{lead_id}/call-outcome", headers=alpha, json=partial)
    assert recorded.status_code == 200
    outcome = recorded.json()["outcome"]
    assert outcome["complete"] is False
    assert outcome["occurred_at"] is None
    assert outcome["follow_up_state"] is None
    assert set(outcome["missing_fields"]) == {"occurred_at", "follow_up_state"}

    retry = client.post(f"/v1/leads/{lead_id}/call-outcome", headers=alpha, json=partial)
    assert retry.json()["duplicate"] is True
    assert client.get(f"/v1/leads/{lead_id}/call-outcomes", headers=alpha).json()["count"] == 1


def test_missing_event_id_rejected(api_client):
    client = api_client
    alpha = auth_headers(tenant_id="tenant_alpha_utp031")
    lead_id = _lead(client, alpha)
    refused = client.post(
        f"/v1/leads/{lead_id}/call-outcome",
        headers=alpha,
        json={"disposition": "connected"},
    )
    assert refused.status_code == 422
    assert client.get(f"/v1/leads/{lead_id}/call-outcomes", headers=alpha).json()["count"] == 0


def test_reserved_tenant_case_variants_and_future_occurred_at_refused(api_client):
    """UTP-031 regression: reserved tenants / future stamps never complete."""
    client = api_client
    alpha = auth_headers(tenant_id="tenant_alpha_utp031")
    lead_id = _lead(client, alpha)
    for tenant_id in ("Default", "SYSTEM", " Tenant_Default "):
        refused = client.post(
            f"/v1/leads/{lead_id}/call-outcome",
            headers=auth_headers(tenant_id=tenant_id),
            json=dict(EVENT),
        )
        assert refused.status_code == 403
    future = client.post(
        f"/v1/leads/{lead_id}/call-outcome",
        headers=alpha,
        json={**EVENT, "event_id": "call_evt_future", "occurred_at": "2999-01-01T00:00:00+00:00"},
    )
    assert future.status_code == 200
    assert future.json()["outcome"]["complete"] is False
    assert "occurred_at" in future.json()["outcome"]["missing_fields"]
