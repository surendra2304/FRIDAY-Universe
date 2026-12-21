import os
import sys

sys.path.insert(0, os.path.abspath("packages/core/src"))
sys.path.insert(0, os.path.abspath("packages/event_schema/src"))
sys.path.insert(0, os.path.abspath("packages/agents/src"))
sys.path.insert(0, os.path.abspath("packages/ai_universe_adapter/src"))
sys.path.insert(0, os.path.abspath("apps/api/src"))

from Cortex.tests.conftest import auth_headers


def test_authorized_lead_moves_workflow_step_and_records_it(api_client):
    client = api_client
    headers = auth_headers()

    created = client.post(
        "/v1/leads",
        headers=headers,
        json={"status": "new", "source": "test", "metadata": {"email": "lead@example.com"}},
    )
    assert created.status_code == 200
    lead_id = created.json()["lead"]["id"]

    authorized = client.post(
        f"/v1/leads/{lead_id}/authorize",
        headers=headers,
        json={"authorized": True, "authorized_by": "usr_test"},
    )
    assert authorized.status_code == 200
    assert authorized.json()["authorized"] is True
    auth_audit_id = authorized.json()["audit_id"]

    stepped = client.post(
        f"/v1/leads/{lead_id}/workflow/step",
        headers=headers,
        json={"step": "qualify"},
    )
    assert stepped.status_code == 200
    body = stepped.json()
    assert body["result"] == "completed"
    assert body["sent"] is False
    assert body["delivery"] == "none"
    step_audit_id = body["audit_id"]

    records = client.get(f"/v1/leads/{lead_id}/workflow/records", headers=headers)
    assert records.status_code == 200
    data = records.json()
    assert data["count"] >= 2
    ids = [record["id"] for record in data["records"]]
    assert auth_audit_id in ids
    assert step_audit_id in ids

    workflow_record = next(record for record in data["records"] if record["id"] == step_audit_id)
    assert workflow_record["result"] == "completed"
    assert workflow_record["sent"] is False


def test_unauthorized_lead_workflow_is_refused_and_recorded(api_client):
    client = api_client
    headers = auth_headers()

    created = client.post(
        "/v1/leads",
        headers=headers,
        json={"status": "new", "source": "test", "metadata": {"email": "lead@example.com"}},
    )
    assert created.status_code == 200
    lead_id = created.json()["lead"]["id"]

    refused = client.post(
        f"/v1/leads/{lead_id}/workflow/step",
        headers=headers,
        json={"step": "qualify"},
    )
    assert refused.status_code == 403
    body = refused.json()
    assert body["reason"] == "lead is not authorized"
    assert body["result"] == "refused"
    assert body["sent"] is False
    audit_id = body["audit_id"]

    records = client.get(f"/v1/leads/{lead_id}/workflow/records", headers=headers)
    assert records.status_code == 200
    data = records.json()
    assert data["count"] >= 1
    ids = [record["id"] for record in data["records"]]
    assert audit_id in ids
    refused_record = next(record for record in data["records"] if record["id"] == audit_id)
    assert refused_record["result"] == "refused"
    assert refused_record["reason"] == "lead is not authorized"


def test_workflow_response_does_not_claim_a_message_was_sent(api_client):
    client = api_client
    headers = auth_headers()

    created = client.post("/v1/leads", headers=headers, json={"status": "new", "source": "test"})
    lead_id = created.json()["lead"]["id"]
    client.post(f"/v1/leads/{lead_id}/authorize", headers=headers, json={"authorized": True})

    stepped = client.post(f"/v1/leads/{lead_id}/qualify", headers=headers, json={})
    assert stepped.status_code == 200
    body = stepped.json()
    assert body.get("sent") is False
    assert body.get("delivery") == "none"
    assert "delivered" not in body
    assert "message_sent" not in body
