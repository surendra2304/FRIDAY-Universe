"""Synthetic conversation-integrity writes and public live-agent redaction."""
import sys
from collections import deque
from types import SimpleNamespace
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient
from friday.api import server

KEY="synthetic-owner-integrity-key"
HISTORY="/api/v1/conversation/history"
ENTRY="/api/v1/conversation/entry"


def test_history_writes_require_explicit_owner_key(monkeypatch):
    monkeypatch.setattr(server,"_control_secret",lambda:KEY)
    monkeypatch.setattr(server,"_conversation_history",deque([server.ConversationEntry(
        id="synthetic-existing",user_input="private fixture",friday_reply="synthetic reply"
    )]))
    monkeypatch.setattr(server,"_history_pending_sync",{})
    monkeypatch.setattr(server,"_history_hydrated",True)
    hydrate=AsyncMock()
    persist=AsyncMock()
    delete=AsyncMock()
    monkeypatch.setattr(server,"_ensure_history_hydrated",hydrate)
    monkeypatch.setattr(server,"_persist_history_entry",persist)
    monkeypatch.setattr(server,"_get_history_store",lambda:SimpleNamespace(delete_all_async=delete))
    client=TestClient(server.app,raise_server_exceptions=False)
    payload={"id":"synthetic-new","user_input":"synthetic input","friday_reply":"synthetic output"}
    legacy,_=server._mint_control_token(KEY)
    for headers in [{},{"X-Forwarded-For":"127.0.0.1"},{"X-FRIDAY-API-Key":"bad"},
                    {"X-FRIDAY-Control-Token":legacy},{"Authorization":"Bearer "+legacy}]:
        for result in [client.post(ENTRY,json=payload,headers=headers),client.delete(HISTORY,headers=headers)]:
            assert result.status_code==401
            assert "no-store" in result.headers["cache-control"]
    assert [entry.id for entry in server._conversation_history]==["synthetic-existing"]
    hydrate.assert_not_awaited();persist.assert_not_awaited();delete.assert_not_awaited()

    h={"X-FRIDAY-API-Key":KEY}
    assert client.post(ENTRY,json=payload,headers=h).status_code==200
    assert [entry.id for entry in server._conversation_history]==["synthetic-new","synthetic-existing"]
    persist.assert_awaited_once()
    assert client.delete(HISTORY,headers={"Authorization":"Bearer "+KEY}).status_code==200
    assert not server._conversation_history
    delete.assert_awaited_once()


def test_public_agent_health_redacts_owner_task_metadata(monkeypatch):
    monkeypatch.setattr(server,"_control_secret",lambda:KEY)
    fake_records=[
        SimpleNamespace(owner_agent="memora",updated_at=100.0,created_at=99.0,
            task_id="synthetic-private-id-1",description="synthetic private description 1",status="dispatched"),
        SimpleNamespace(owner_agent="intelx",updated_at=90.0,created_at=89.0,
            task_id="synthetic-private-id-2",description="synthetic private description 2",status="completed")
    ]
    class Store:
        def list(self,agent=None):
            return [r for r in fake_records if agent is None or agent==r.owner_agent]
    monkeypatch.setitem(sys.modules,"friday_core.task_records",
                        SimpleNamespace(get_shared_task_records=lambda:Store()))
    monkeypatch.setattr(server,"fleet_supervision_state",{"agents":[{"id":"memora","status":"online","latency_ms":10}]})
    client=TestClient(server.app,raise_server_exceptions=False)
    legacy,_=server._mint_control_token(KEY)
    for headers in [{},{"X-FRIDAY-API-Key":"bad"},{"X-FRIDAY-Control-Token":legacy}]:
        result=client.get("/api/agents/live",headers=headers)
        assert result.status_code==200
        assert "no-store" in result.headers["cache-control"]
        assert "synthetic-private-id" not in result.text
        assert "synthetic private description" not in result.text
        body=result.json()
        assert not body["private_details_visible"]
        assert body["ledger_total"]==2 and body["in_flight_count"]==1
        agents={a["id"]:a for a in body["agents"]}
        assert agents["memora"]["reachability"]=="online"
        assert agents["memora"]["in_flight"]["status"]=="dispatched"
        assert agents["intelx"]["last_outcome"]["status"]=="completed"
    result=client.get("/api/agents/live",headers={"X-FRIDAY-API-Key":KEY})
    assert result.status_code==200 and result.json()["private_details_visible"]
    assert "synthetic-private-id-1" in result.text and "synthetic private description 2" in result.text
    assert client.get("/api/agents/live",headers={"Origin":"https://foreign.invalid",
                    "X-FRIDAY-API-Key":KEY}).status_code==403
