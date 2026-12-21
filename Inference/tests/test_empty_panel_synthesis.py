"""An empty specialist synthesis must not become a successful task."""
import importlib
import importlib
from types import SimpleNamespace as Row

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import v1_core_routes as routes
core = importlib.import_module("app.core.orchestrator")


def test_blank_panel_answer_fails_audit_and_next_request_recovers(monkeypatch):
    answers = iter([" \n ", "నమస్కారం. The panel produced an answer."])
    recorded = {}
    outer_outcomes = []

    async def collaborate(**_):
        return Row(
            final_answer=next(answers), mode_used="consensus", confidence=0.8,
            debate_id="fixture-debate", unresolved_disagreements=[],
            models_used=["fixture-model"], degraded=False, degradation_reasons=[],
            agent_coverage={}, failed_agents=[], participating_agents=["fixture"],
            key_evidence=["fixture evidence"], structured_evidence=[], claims=[],
            adjudication=None, total_tokens=12,
        )

    async def save(record):
        recorded.setdefault(record.id, []).append(record.model_dump())

    async def record_outcome(*args, **kwargs):
        outer_outcomes.append((args, kwargs))

    panel = core.Orchestrator.__new__(core.Orchestrator)
    panel._recent_tasks = {}
    panel._active_cancellations = {}
    panel.strategy_store = Row(memory=None)
    panel.performance_tracker = Row(memory=None)
    panel.memory = Row(save_task=save)
    panel.debate_engine = Row(memory=None, run_collaboration=collaborate)
    panel.router = Row(route_task=lambda **_: Row(
        mode="review", reason="fixture", selected_agent_ids=["fixture"], telemetry={},
    ))
    panel.registry = Row(get_agent=lambda key: Row(id=key, model_name="fixture-model"))
    monkeypatch.setattr(core, "orchestrator", panel)
    monkeypatch.setattr(core, "monitor", Row(record_deliberation=lambda *_: None))
    monkeypatch.setattr(panel, "build_execution_dag", lambda **_: Row(layers=[[]]))
    monkeypatch.setattr(routes, "_record_task_outcome", record_outcome)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda prompt, context, _: (prompt, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))

    app = FastAPI()
    app.post("/ask")(routes.ask_v1)
    client = TestClient(app)
    body = {"mode": "review", "prompt": "Test panel synthesis"}
    blank = client.post("/ask", json={**body, "task_id": "blank-panel"})
    assert blank.status_code == 200, blank.text
    failure = blank.json()
    assert failure["status"] == "DEGRADED"
    assert failure["failure_state"] == "empty_panel_synthesis"
    assert failure["answer"] == ""
    assert failure["evidence"] == []
    assert failure["proposed_actions"] == []
    assert failure["authorization_required"] is False
    assert outer_outcomes[0][1]["status_value"] == "failed"
    blank_records = [record for records in recorded.values() for record in records]
    assert any(record["status"] == "failed" for record in blank_records)
    assert not any(record["status"] == "completed" for record in blank_records)
    assert panel._active_cancellations == {}

    next_response = client.post("/ask", json={**body, "task_id": "good-panel"})
    assert next_response.status_code == 200, next_response.text
    good = next_response.json()
    assert good["status"] == "SUCCESS"
    assert good["answer"].startswith("నమస్కారం")
    assert good["evidence"] == ["fixture evidence"]
    assert outer_outcomes[1][1]["status_value"] == "completed"
