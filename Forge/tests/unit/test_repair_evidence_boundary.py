"""Verify staged Forge repair API reports no fabricated execution evidence."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import autonomous_code_repair as repair


def _client(monkeypatch):
    engine = repair.AutonomousCodeRepairEngine()
    monkeypatch.setattr(repair, "code_repair", engine)
    app = FastAPI()
    app.include_router(repair.router)
    return TestClient(app), engine


def _draft(client):
    base = "/api/v1/forge/repair"
    b = client.post(base + "/bugs/detect", json={
        "file_path": "Forge/example.py", "line_number": 12,
        "severity": "high", "category": "runtime",
        "description": "Operator reports a failure",
    })
    assert b.status_code == 200
    bug = b.json()
    a = client.post(base + "/bugs/" + bug["bug_id"] + "/analyze")
    assert a.status_code == 200
    p = client.post(base + "/bugs/" + bug["bug_id"] + "/propose",
                    json={"description": "Inspect failure and propose a fix"})
    assert p.status_code == 200
    return bug, a.json(), p.json()


def test_staged_route_never_invents_evidence_or_mutates_bug_as_deployed(monkeypatch):
    client, engine = _client(monkeypatch)
    bug, analysis, proposal = _draft(client)
    assert bug["evidence_class"] == "caller_report_unverified"
    assert bug["status"] == "reported"
    assert analysis["root_cause"] == "Unverified"
    assert analysis["complexity"] is None
    assert proposal["diff"] == ""
    assert proposal["status"] == "draft"
    base = "/api/v1/forge/repair/proposals/" + proposal["proposal_id"]
    result = client.post(base + "/test")
    assert result.status_code == 200
    assert result.json()["status"] == "not_run"
    assert result.json()["tests_total"] == result.json()["tests_passed"] == result.json()["tests_failed"] == 0
    assert result.json()["coverage"] is None and result.json()["regression"] is None
    assert client.post(base + "/deploy").json()["status"] == "blocked"
    assert engine._bugs[bug["bug_id"]].status == "reported"


def test_forged_pass_still_cannot_deploy(monkeypatch):
    client, engine = _client(monkeypatch)
    bug, _, proposal = _draft(client)
    pid = proposal["proposal_id"]
    # Legacy/stale internal state must not manufacture deployment.
    engine._test_results[pid] = repair.FixTestResult(pid, "pass", 1, 0, 1, 1.0, False)
    result = client.post("/api/v1/forge/repair/proposals/" + pid + "/deploy")
    assert result.status_code == 200
    assert result.json()["status"] == "blocked"
    assert result.json()["deployed"] is False
    assert engine._bugs[bug["bug_id"]].status == "reported"


def test_cycle_and_capabilities_do_not_create_fake_records(monkeypatch):
    client, engine = _client(monkeypatch)
    before = client.get("/api/v1/forge/repair/report").json()
    response = client.post("/api/v1/forge/repair/cycle/run")
    assert response.status_code == 200
    assert response.json()["status"] == "blocked"
    assert response.json()["cycle"]["bugs_detected"] == 0
    assert response.json()["cycle"]["tests_passed"] == 0
    capabilities = client.get("/api/v1/forge/repair/capabilities")
    assert capabilities.status_code == 200
    payload = capabilities.json()
    assert payload["external_infrastructure_checked"] == []
    assert not payload["test_execution"] and not payload["deployment_execution"]
    assert client.get("/api/v1/forge/repair/report").json() == before
    assert not engine._bugs and not engine._cycles


def test_missing_proposal_is_not_ready(monkeypatch):
    client, _ = _client(monkeypatch)
    base = "/api/v1/forge/repair/proposals/no-such-id"
    assert client.post(base + "/test").status_code == 404
    assert client.post(base + "/deploy").json()["status"] == "not_ready"
