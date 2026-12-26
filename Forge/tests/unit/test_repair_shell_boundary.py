"""Exercise actual HTTP self-repair command boundary without invoking a shell."""
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import synthesis_routes as routes


def _client():
    app = FastAPI()
    app.include_router(routes.synthesis_router)
    return TestClient(app)


def test_http_repair_rejects_any_raw_test_command_before_workspace_access(monkeypatch):
    calls = []
    def forbidden(*args, **kwargs):
        calls.append("unexpected")
        raise AssertionError("Workspace or executor must not be reached")
    monkeypatch.setattr(routes.workspace_manager, "get_workspace_paths", forbidden)
    monkeypatch.setattr(routes.self_repair_engine, "repair_workspace", forbidden)
    for command in ("pytest -q", "echo test; echo another", ""):
        res = _client().post("/api/synthesis/selfrepair/repair", json={
            "task_id": "test-task", "test_command": command,
        })
        assert res.status_code == 422
    assert calls == []


def test_http_repair_without_raw_command_preserves_existing_scoped_route(monkeypatch):
    calls = []
    def paths(task_id):
        assert task_id == "test-task"
        return SimpleNamespace(project="/")
    async def scoped_repair(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(success=True, rounds_executed=0, resolved_files=[],
                               summary="fixture", error_message=None, attempts=[])
    monkeypatch.setattr(routes.workspace_manager, "get_workspace_paths", paths)
    monkeypatch.setattr(routes.self_repair_engine, "repair_workspace", scoped_repair)
    res = _client().post("/api/synthesis/selfrepair/repair", json={"task_id":"test-task"})
    assert res.status_code == 200
    assert res.json()["success"] is True
    assert len(calls) == 1 and calls[0]["test_command"] is None
