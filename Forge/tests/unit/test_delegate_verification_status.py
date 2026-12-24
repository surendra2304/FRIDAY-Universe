"""Saved real-workspace evidence, not the orchestrator's completion label, controls status."""
import json
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from app.api import delegate
from app.memory.models import TaskState


@pytest.mark.asyncio
@pytest.mark.parametrize("manifest,expected", [
    (None, "DEGRADED"),
    ({"all_passed": False, "partial_failure": True, "failed_stages": 3,
      "failure_summary": "syntax and missing tools", "stages": {"build": {"passed": False, "exit_code": 1}}}, "PARTIAL_FAILURE"),
    ({"all_passed": True, "failed_stages": 0, "stages": {}}, "FAILED"),
    ({"all_passed": True, "failed_stages": 0, "stages": {"test": {"passed": True, "exit_code": 1}}}, "FAILED"),
    ({"all_passed": True, "failed_stages": 0, "stages": {"test": {"passed": True, "exit_code": 0}}}, "DEGRADED"),
])
async def test_completed_state_does_not_override_saved_verification(tmp_path, monkeypatch, manifest, expected):
    if manifest is not None:
        (tmp_path / "verification_manifest.json").write_text(json.dumps(manifest))
    monkeypatch.setattr(delegate.workspace_manager, "get_workspace_paths", lambda _: SimpleNamespace(artifacts=tmp_path))
    task = SimpleNamespace(state=TaskState.COMPLETED, goal="Build converter", progress_percentage=100,
                           created_at=datetime.now(timezone.utc), error_message=None)
    result = await delegate.get_task_status("fixture-completed-task", store=SimpleNamespace(get_task=AsyncMock(return_value=task)))
    assert result.status == expected
    assert result.verification_manifest == manifest
    assert result.result["state"] == "COMPLETED"
    assert result.result["build_verdict"] == expected
    assert result.result["execution_evidence"]["state"] == "unverified"
    assert result.result["execution_evidence"]["worker_progress_verified"] is False
    if expected != "SUCCESS":
        assert result.error
        assert "stored state COMPLETED" in result.summary
        assert "reported status " + expected in result.summary
        assert "not proof of progress" in result.summary


@pytest.mark.asyncio
@pytest.mark.parametrize("case, expected", [
    ("verified", "SUCCESS"),
    ("failed_stage", "FAILED"),
    ("partial", "PARTIAL_FAILURE"),
    ("contradictory_partial_flag", "PARTIAL_FAILURE"),
    ("missing_stages", "FAILED"),
    ("boolean_exit_code", "FAILED"),
    ("changed_source", "DEGRADED"),
    ("missing_snapshot", "DEGRADED"),
    ("recorded_hard_failure", "FAILED"),
    ("foreign_manifest", "DEGRADED"),
    ("foreign_red_manifest", "DEGRADED"),
    ("foreign_failed_task", "FAILED"),
    ("missing_task_id", "DEGRADED"),
    ("missing_task_id_unstamped", "DEGRADED"),
    ("null_task_id", "DEGRADED"),
    ("numeric_task_id", "DEGRADED"),
])
async def test_mounted_status_success_stamp_requires_actual_battery_and_binding(
    tmp_path, monkeypatch, case, expected
):
    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient
    from app.verification.source_integrity import project_snapshot

    task_id = "fixture-stamped-build"
    project, artifacts, state = (tmp_path / name for name in ("project", "artifacts", "state"))
    for directory in (project, artifacts, state):
        directory.mkdir()
    source = project / "fixture.py"
    source.write_text("x = 1\n", encoding="utf-8")
    manifest = {
        "task_id": task_id,
        "build_verdict": "SUCCESS",
        "all_passed": True,
        "partial_failure": False,
        "failed_stages": 0,
        "source_snapshot": project_snapshot(project),
        "stages": {"test": {"passed": True, "exit_code": 0}},
    }
    task = SimpleNamespace(
        id=task_id, state=TaskState.COMPLETED, goal="Synthetic fixture",
        progress_percentage=100, created_at=datetime.now(timezone.utc),
        error_message=None, metadata={"build_verdict": "SUCCESS"},
    )
    if case == "failed_stage":
        manifest["stages"]["test"] = {"passed": False, "exit_code": 1}
    elif case == "partial":
        manifest.update(all_passed=False, partial_failure=True, failed_stages=1)
    elif case == "contradictory_partial_flag":
        manifest["partial_failure"] = True
    elif case == "missing_stages":
        manifest["stages"] = {}
    elif case == "boolean_exit_code":
        manifest["stages"]["test"]["exit_code"] = False
    elif case == "changed_source":
        source.write_text("x = 2\n", encoding="utf-8")
    elif case == "missing_snapshot":
        manifest.pop("source_snapshot")
    elif case == "recorded_hard_failure":
        task.state = TaskState.FAILED
        task.error_message = "Post-verification delivery blocked: fixture hard failure"
        manifest["stages"]["test"]["exit_code"] = 1

    elif case.startswith("foreign_"):
        manifest["task_id"] = "another-fixture-task"
        manifest["failure_summary"] = "foreign fixture evidence must not be disclosed"
        if case == "foreign_red_manifest":
            manifest["stages"]["test"]["passed"] = False
            manifest["stages"]["test"]["exit_code"] = 1
        elif case == "foreign_failed_task":
            task.state = TaskState.FAILED
            task.error_message = "own task failed independently"
    elif case.startswith("missing_task_id"):
        manifest.pop("task_id")
        if case.endswith("unstamped"):
            task.metadata = {}
            manifest.pop("build_verdict")
    elif case == "null_task_id":
        manifest["task_id"] = None
    elif case == "numeric_task_id":
        manifest["task_id"] = 123

    file = artifacts / "verification_manifest.json"
    file.write_text(json.dumps(manifest), encoding="utf-8")
    before = file.read_bytes()
    monkeypatch.setattr(
        delegate.workspace_manager, "get_workspace_paths",
        lambda _: SimpleNamespace(root=tmp_path, project=project, artifacts=artifacts, state=state),
    )
    monkeypatch.setattr(delegate, "get_provider_stamp", AsyncMock(return_value=None))
    monkeypatch.setattr(delegate, "get_execution_evidence", lambda _: {
        "state": "unverified", "worker_progress_verified": False, "post_verification": "not_observed",
    })
    store = SimpleNamespace(get_task=AsyncMock(return_value=task))
    app = FastAPI()
    app.include_router(delegate.delegate_router)
    app.dependency_overrides[delegate.get_state_store] = lambda: store
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture") as client:
        response = await client.get(f"/forge/tasks/{task_id}/status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == expected
    assert data["result"]["build_verdict"] == expected
    assert data["result"]["execution_evidence"]["worker_progress_verified"] is False
    foreign = case.startswith("foreign_") or case in {"null_task_id", "numeric_task_id"}
    legacy = case.startswith("missing_task_id")
    assert data["verification_manifest"] == (None if foreign else manifest)
    assert data["result"]["verification_manifest_identity"] == (
        "mismatch" if foreign else "legacy_unverified" if legacy else "recorded"
    )
    if foreign:
        assert "foreign fixture evidence" not in response.text
    assert file.read_bytes() == before
    assert task.metadata == ({} if case.endswith("unstamped") else {"build_verdict": "SUCCESS"})
    if case == "recorded_hard_failure":
        assert "fixture hard failure" in data["error"]
    elif case == "foreign_failed_task":
        assert "own task failed independently" in data["error"]
    elif (foreign or legacy) and expected == "DEGRADED":
        assert "task identity" in data["error"]
    elif expected == "SUCCESS":
        assert data["error"] is None
    else:
        assert data["error"]
