"""Actual ASGI authorization/redaction for task results, streams and control mint."""
import asyncio
import json
from types import SimpleNamespace
from unittest.mock import Mock, patch
import pytest
from fastapi.testclient import TestClient
from friday.api import server
from friday.core.task_manager import TaskManager

KEY="synthetic-private-task-owner-key"
SENSITIVE="fixture private task purpose"
TASK_PATHS=("/api/tasks","/v1/tasks","/api/tasks/fixture","/v1/tasks/fixture",
            "/api/tasks/fixture/events","/v1/tasks/fixture/events","/api/autonomous/goals/fixture","/api/autonomous/plans")
OWNER={"X-FRIDAY-API-Key":KEY}

def test_anonymous_and_legacy_token_denied_before_private_task_access():
    with patch.object(server,"_control_secret",return_value=KEY), patch.object(server.task_manager,"list_tasks",side_effect=AssertionError("private list read")), patch.object(server.task_manager,"get_task",side_effect=AssertionError("private task read")), patch.object(server.task_manager,"subscribe_events",side_effect=AssertionError("private stream opened")), patch.object(server.autonomous_daemon,"get_goal",side_effect=AssertionError("private goal read")), patch.object(server.enhanced_controller,"get_active_plan",side_effect=AssertionError("private plan read")):
        c=TestClient(server.app);token,_=server._mint_control_token(KEY)
        for path in TASK_PATHS:
            for headers in ({},{"X-Forwarded-For":"127.0.0.1"},{"X-FRIDAY-Control-Token":token},{"X-FRIDAY-API-Key":"wrong"}):
                r=c.get(path,headers=headers)
                assert r.status_code==401,(path,r.status_code)
                assert "no-store" in r.headers["cache-control"]
                assert SENSITIVE not in r.text
        r=c.get("/api/control/session",headers={"X-Forwarded-For":"127.0.0.1"})
        assert r.status_code==401 and "token" not in r.json()

def test_owner_private_task_goal_plans_and_sse():
    obj=SimpleNamespace(model_dump=lambda:{"purpose":SENSITIVE})
    async def events(_):
        yield "event: progress\ndata: "+json.dumps({"result":SENSITIVE})+"\n\n"
    with patch.object(server,"_control_secret",return_value=KEY),patch.object(server.task_manager,"list_tasks",return_value=[obj]),patch.object(server.task_manager,"get_task",return_value=obj),patch.object(server.task_manager,"subscribe_events",side_effect=events),patch.object(server.autonomous_daemon,"get_goal",return_value={"goal":SENSITIVE}),patch.object(server.enhanced_controller,"get_active_plan",return_value=None),patch.object(server.enhanced_controller,"get_execution_history",return_value=[{"goal":SENSITIVE}]):
        c=TestClient(server.app)
        for path in TASK_PATHS:
            r=c.get(path,headers=OWNER)
            assert r.status_code==200,(path,r.status_code,r.text)
            assert SENSITIVE in r.text and "no-store" in r.headers["cache-control"]
        assert c.get("/api/control/session",headers=OWNER).json()["token"].startswith("fcs1.")

def test_public_status_redacts_private_data_but_preserves_actual_counts():
    status={"autonomous_mode":True,"full_access_mode":True,"sensitive_actions_auto_approved":True,"history_count":8,"active_agent":"fixture","active_directive":SENSITIVE,"recent_actions":[{"directive":SENSITIVE}],"agent_activity":{"fixture":{"result":SENSITIVE}}}
    daemon={"daemon_running":True,"queued":2,"running":1,"completed":3,"max_concurrent":5,"goals":{"queued":[{"goal":SENSITIVE}]}}
    with patch.object(server,"_control_secret",return_value=KEY),patch.object(server.autonomous_controller,"get_status",return_value=status),patch.object(server.autonomous_daemon,"get_status",return_value=daemon):
        c=TestClient(server.app); token,_=server._mint_control_token(KEY)
        for path in ("/api/autonomous/status","/api/autonomous/daemon"):
            for headers in ({},{"X-FRIDAY-Control-Token":token},{"X-FRIDAY-API-Key":"wrong"}):
                r=c.get(path,headers=headers)
                assert r.status_code==200 and SENSITIVE not in r.text
                assert r.json()["private_details_visible"] is False
                if path.endswith("status"):assert r.json()["history_count"]==8 and r.json()["full_access_mode"] is None
                else:assert r.json()["queued"]==2 and r.json()["running"]==1
            owner=c.get(path,headers=OWNER)
            assert owner.status_code==200 and owner.json()["private_details_visible"] is True
            assert SENSITIVE in owner.text
            assert "no-store" in owner.headers["cache-control"]

def test_rotated_key_closes_actual_sse_before_second_event():
    key=[KEY];closed=[]
    async def events(_):
        try:
            yield "event: progress\ndata: first fixture\n\n"
            key[0]="rotated-owner-key"
            yield "event: progress\ndata: "+SENSITIVE+"\n\n"
        finally:closed.append(True)
    with patch.object(server,"_control_secret",side_effect=lambda:key[0]),patch.object(server.task_manager,"get_task",return_value=object()),patch.object(server.task_manager,"subscribe_events",side_effect=events):
        r=TestClient(server.app).get("/api/tasks/fixture/events",headers=OWNER)
        assert r.status_code==200
        assert "first fixture" in r.text and SENSITIVE not in r.text and closed==[True]

def test_unknown_task_never_subscribes():
    with patch.object(server,"_control_secret",return_value=KEY),patch.object(server.task_manager,"get_task",return_value=None),patch.object(server.task_manager,"subscribe_events",side_effect=AssertionError("stream opened")):
        r=TestClient(server.app).get("/v1/tasks/unknown/events",headers=OWNER)
        assert r.status_code==404 and "no-store" in r.headers["cache-control"]

@pytest.mark.asyncio
async def test_real_task_stream_initial_event_cleanup_and_json_escape():
    manager=TaskManager()
    task_id='fixture"\nnewline'
    stream=manager.subscribe_events(task_id)
    first=await stream.__anext__()
    assert json.loads(first.split("data: ",1)[1])["task_id"]==task_id
    assert len(manager._event_queues[task_id])==1
    await stream.aclose()
    assert task_id not in manager._event_queues


def test_idle_stream_lease_closes_without_repeated_subscription():
    closed=[]
    async def events(_):
        try:
            yield "event: progress\ndata: initial\n\n"
            await asyncio.Event().wait()
        finally:closed.append(True)
    with patch.object(server,"_control_secret",return_value=KEY),patch.object(server,"_TASK_STREAM_LEASE_SECONDS",.03),patch.object(server.task_manager,"get_task",return_value=object()),patch.object(server.task_manager,"subscribe_events",side_effect=events) as subscribe:
        r=TestClient(server.app).get("/api/tasks/fixture/events",headers=OWNER)
        assert r.status_code==200 and "initial" in r.text
        assert closed==[True] and subscribe.call_count==1
