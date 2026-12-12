"""UTP-009 tenant-scoped Cortex follow-up through the FRIDAY tool path."""
from __future__ import annotations

import asyncio
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "FRIDAY" / "src"))
sys.path.insert(0, os.path.abspath("apps/api/src"))

from cortex_api.db_models import LeadModel
from Cortex.tests.conftest import auth_headers
from friday.ecosystem.fleet_client import FleetClient
from friday.tools.builtin.cortex_lead_follow_up import CortexLeadFollowUpTool

TENANT_A = "tenant_utp009_a"
TENANT_B = "tenant_utp009_b"


def _seed(session_factory, rows):
    async def insert():
        async with session_factory() as session:
            for lead_id, tenant_id, name in rows:
                session.add(
                    LeadModel(
                        id=lead_id,
                        tenant_id=tenant_id,
                        score=50.0,
                        status="new",
                        source="fixture",
                        lead_metadata={"name": name},
                        created_at=datetime.now(timezone.utc),
                    )
                )
            await session.commit()

    asyncio.run(insert())


class _Breaker:
    async def can_execute(self):
        return True

    async def record_success(self):
        return None

    async def record_failure(self, error=None):
        return None


class _AsyncApiClient:
    def __init__(self, api_client, tenant_id):
        self.api_client = api_client
        self.headers = auth_headers(tenant_id=tenant_id)

    async def post(self, url, json, headers, timeout):
        return self.api_client.post(url, json=json, headers=self.headers)

    async def get(self, url, headers, timeout):
        return self.api_client.get(url, headers=self.headers)


def _friday_client(api_client, tenant_id):
    client = object.__new__(FleetClient)
    client.cortex_url = ""
    client.cortex_key = "offline-fixture"
    client.get_circuit_breaker = lambda name: _Breaker()
    client.get_shared_client = lambda: _AsyncApiClient(api_client, tenant_id)
    return client


def test_friday_records_exactly_one_follow_up_and_reads_it_back(
    api_client, session_factory
):
    _seed(
        session_factory,
        [
            ("lead-a", TENANT_A, "Alex Rao"),
            ("lead-b", TENANT_B, "Alex Rao"),
        ],
    )
    tool = CortexLeadFollowUpTool(_friday_client(api_client, TENANT_A))
    result = tool.execute(
        lead_name="Alex Rao",
        note="Prepare the fixture review.",
        request_id="request-1",
    )

    assert result.is_error is False
    assert result.metadata["status"] == "recorded"
    assert result.metadata["created"] is True
    assert result.metadata["readback_count"] == 1
    assert result.metadata["message_sent"] is False
    assert result.metadata["follow_up"]["delivery_status"] == "not_sent"

    own = api_client.get(
        "/v1/leads/lead-a/follow-ups", headers=auth_headers(tenant_id=TENANT_A)
    )
    assert own.status_code == 200
    assert own.json()["total"] == 1
    assert own.json()["follow_ups"][0]["note"] == "Prepare the fixture review."

    unrelated = api_client.get(
        "/v1/leads/lead-b/follow-ups", headers=auth_headers(tenant_id=TENANT_B)
    )
    assert unrelated.status_code == 200
    assert unrelated.json()["follow_ups"] == []


def test_request_id_replay_does_not_duplicate_follow_up(api_client, session_factory):
    _seed(session_factory, [("lead-replay", TENANT_A, "Priya Sen")])
    tool = CortexLeadFollowUpTool(_friday_client(api_client, TENANT_A))
    kwargs = {
        "lead_name": "Priya Sen",
        "note": "Review the offline proposal.",
        "request_id": "stable-request",
    }
    first = tool.execute(**kwargs)
    second = tool.execute(**kwargs)

    assert first.metadata["created"] is True
    assert second.metadata["created"] is False
    assert first.metadata["follow_up"]["id"] == second.metadata["follow_up"]["id"]
    readback = api_client.get(
        "/v1/leads/lead-replay/follow-ups",
        headers=auth_headers(tenant_id=TENANT_A),
    ).json()
    assert readback["total"] == 1


def test_cross_tenant_lead_and_follow_up_are_not_visible(api_client, session_factory):
    _seed(session_factory, [("lead-private", TENANT_A, "Private Lead")])

    response = api_client.get(
        "/v1/leads/lead-private/follow-ups",
        headers=auth_headers(tenant_id=TENANT_B),
    )
    assert response.status_code == 404
    assert "Private Lead" not in response.text


def test_ambiguous_spoken_name_requires_clarification_without_change(
    api_client, session_factory
):
    _seed(
        session_factory,
        [
            ("lead-sam-1", TENANT_A, "Sam Lee"),
            ("lead-sam-2", TENANT_A, "Sam Lee"),
        ],
    )
    tool = CortexLeadFollowUpTool(_friday_client(api_client, TENANT_A))
    result = tool.execute(
        lead_name="Sam Lee",
        note="This must not be recorded.",
        request_id="ambiguous-request",
    )

    assert result.is_error is True
    assert result.metadata["status"] == "clarification_required"
    assert result.metadata["created"] is False
    assert result.metadata["message_sent"] is False
    assert "clarify" in result.content.lower()
    for lead_id in ("lead-sam-1", "lead-sam-2"):
        readback = api_client.get(
            f"/v1/leads/{lead_id}/follow-ups",
            headers=auth_headers(tenant_id=TENANT_A),
        ).json()
        assert readback["total"] == 0


def test_missing_friday_input_changes_nothing(api_client):
    result = CortexLeadFollowUpTool(_friday_client(api_client, TENANT_A)).execute(
        lead_name="", note="", request_id=""
    )
    assert result.is_error is True
    assert result.metadata == {
        "status": "input_missing",
        "created": False,
    }
    assert "nothing was changed" in result.content


def test_reused_request_id_with_different_note_is_not_success(
    api_client, session_factory
):
    _seed(session_factory, [("lead-a", TENANT_A, "Alex Rao")])
    tool = CortexLeadFollowUpTool(_friday_client(api_client, TENANT_A))
    assert not tool.execute(lead_name="Alex Rao", note="Original", request_id="same").is_error
    result = tool.execute(lead_name="Alex Rao", note="Changed", request_id="same")
    assert result.is_error
    assert result.metadata["status"] == "request_id_conflict"
    assert result.metadata["created"] is False
    assert result.metadata["message_sent"] is False
    stored = api_client.get(
        "/v1/leads/lead-a/follow-ups", headers=auth_headers(tenant_id=TENANT_A)
    ).json()["follow_ups"]
    assert [item["note"] for item in stored] == ["Original"]


def test_readback_checks_note_and_not_only_receipt_id(api_client, session_factory):
    _seed(session_factory, [("lead-a", TENANT_A, "Alex Rao")])

    class StaleReadback(_AsyncApiClient):
        async def get(self, url, headers, timeout):
            response = await super().get(url, headers, timeout)
            data = response.json()
            data["follow_ups"][0]["note"] = "Stale note"
            from httpx import Response

            return Response(200, json=data)

    fleet = _friday_client(api_client, TENANT_A)
    fleet.get_shared_client = lambda: StaleReadback(api_client, TENANT_A)
    result = CortexLeadFollowUpTool(fleet).execute(
        lead_name="Alex Rao", note="Fresh note", request_id="fresh"
    )
    assert result.is_error
    assert result.metadata["status"] == "readback_mismatch"
    assert result.metadata["created"] is True
    assert result.metadata["message_sent"] is False
