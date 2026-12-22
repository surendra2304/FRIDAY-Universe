"""An empty specialist synthesis must not become a successful task."""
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
            agent_coverage={}, failed_agents=[], participating_agents=["fixture", "fixture-two"],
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


def test_debate_distinguishes_empty_partial_and_healthy_consensus(monkeypatch):
    answers = iter([(" \n ", False), ("పాక్షిక సమాధానం", True), ("A useful synthesis.", False)])
    outcomes = []
    async def collaborate(**_):
        answer, degraded = next(answers)
        return Row(final_answer=answer, mode_used="debate", confidence=0.7,
                   debate_id="fixture-debate", unresolved_disagreements=["one"],
                   models_used=["fixture-model"], degraded=degraded, degradation_reasons=[],
                   agent_coverage={}, failed_agents=[], participating_agents=["fixture"],
                   key_evidence=["fixture evidence"], total_tokens=5)

    async def record(*args, **kwargs):
        outcomes.append((args, kwargs))

    monkeypatch.setattr(routes, "debate_engine", Row(run_collaboration=collaborate))
    monkeypatch.setattr(routes, "agent_registry", Row(get_agent=lambda key: Row(id=key)))
    monkeypatch.setattr(routes, "_record_task_outcome", record)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda topic, context, _: (topic, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/debate")(routes.debate_v1)
    client = TestClient(app)

    envelope = {"topic": "Compare the supplied proposals"}
    failed, partial, healthy = [
        client.post("/debate", json={**envelope, "task_id": name}).json()
        for name in ("blank-debate", "partial-debate", "healthy-debate")
    ]
    assert failed["status"] == "DEGRADED"
    assert failed["failure_state"] == "empty_panel_synthesis"
    assert failed["answer"] == "" and not failed["evidence"]
    assert failed["proposed_actions"] == [] and not failed["authorization_required"]

    assert partial["status"] == "DEGRADED"
    assert partial["failure_state"] == "partial_debate"
    assert partial["answer"] == "పాక్షిక సమాధానం"
    assert partial["proposed_actions"] == [] and not partial["authorization_required"]

    assert healthy["status"] == "SUCCESS"
    assert healthy["failure_state"] is None
    assert healthy["answer"] == "A useful synthesis."
    assert healthy["agents_used"] == ["fixture", "fixture-two"]
    assert healthy["proposed_actions"][0]["is_executable_command"] is False
    assert healthy["authorization_required"] is True

    assert [q[1]["status_value"] for q in outcomes] == ["failed", "degraded", "completed"]


def test_single_specialist_answer_is_not_a_consensus(monkeypatch):
    from types import SimpleNamespace as Row

    routes = importlib.import_module("app.api.v1_core_routes")
    outcomes = []
    panels = iter([["solo"], ["solo", "solo", " "], ["first", "second"]])

    async def collaborate(**_):
        return Row(final_answer="Useful specialist advice.", mode_used="debate",
                   confidence=0.7, debate_id="fixture-consensus",
                   unresolved_disagreements=[], models_used=["fixture-model"],
                   degraded=False, degradation_reasons=[], agent_coverage={},
                   failed_agents=[], participating_agents=next(panels),
                   key_evidence=[], total_tokens=5)

    async def record(*args, **kwargs):
        outcomes.append(kwargs)

    monkeypatch.setattr(routes, "debate_engine", Row(run_collaboration=collaborate))
    monkeypatch.setattr(routes, "agent_registry", Row(get_agent=lambda key: Row(id=key)))
    monkeypatch.setattr(routes, "_record_task_outcome", record)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda topic, context, _: (topic, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/debate")(routes.debate_v1)
    client = TestClient(app)

    for _ in range(2):
        response = client.post("/debate", json={"topic": "Compare the supplied proposals"})
        assert response.status_code == 200, response.text
        answer = response.json()
        assert answer["answer"] == "Useful specialist advice."
        assert answer["status"] == "DEGRADED"
        assert answer["failure_state"] == "insufficient_participation"
        assert answer["agents_used"] == ["solo"]
        assert answer["proposed_actions"] == [] and not answer["authorization_required"]
        assert outcomes[-1]["status_value"] == "degraded"
        assert "insufficient_participation" in outcomes[-1]["metadata"]["degradation_reasons"]

    recovered = client.post("/debate", json={"topic": "Compare the supplied proposals"}).json()
    assert recovered["status"] == "SUCCESS"
    assert recovered["agents_used"] == ["first", "second"]
    assert "2 participating specialists" in recovered["proposed_actions"][0]["rationale"]
    assert outcomes[-1]["status_value"] == "completed"


def test_debate_withholds_consensus_for_invalid_confidence(monkeypatch):
    scores = iter([True, "0.9", float("nan"), 1.1, 0.75])
    outcomes = []

    async def collaborate(**_):
        return Row(final_answer="A usable synthesis.", mode_used="debate",
                   confidence=next(scores), debate_id="fixture-confidence",
                   unresolved_disagreements=[], models_used=["fixture-model"],
                   degraded=False, degradation_reasons=[], agent_coverage={},
                   failed_agents=[], participating_agents=["first", "second"],
                   key_evidence=[], total_tokens=5)

    async def record(*args, **kwargs):
        outcomes.append(kwargs)

    monkeypatch.setattr(routes, "debate_engine", Row(run_collaboration=collaborate))
    monkeypatch.setattr(routes, "agent_registry", Row(get_agent=lambda key: Row(id=key)))
    monkeypatch.setattr(routes, "_record_task_outcome", record)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda topic, context, _: (topic, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/debate")(routes.debate_v1)
    client = TestClient(app)
    payload = {"topic": "Compare the supplied proposals"}

    for _ in range(4):
        response = client.post("/debate", json=payload)
        assert response.status_code == 200, response.text
        data = response.json()
        assert data["status"] == "DEGRADED"
        assert data["failure_state"] == "invalid_panel_confidence"
        assert data["answer"] == "A usable synthesis."
        assert data["confidence"] == 0 and data["uncertainty"] == 1
        assert data["proposed_actions"] == [] and not data["authorization_required"]
        assert outcomes[-1]["status_value"] == "degraded"
        assert outcomes[-1]["confidence"] == 0
        assert "invalid_panel_confidence" in outcomes[-1]["metadata"]["degradation_reasons"]

    response = client.post("/debate", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "SUCCESS"
    assert response.json()["confidence"] == 0.75
    assert outcomes[-1]["status_value"] == "completed"


def test_debate_requires_a_valid_distinct_participant_roster(monkeypatch):
    from types import SimpleNamespace as Row

    cases = [
        ("agent-one", "invalid_panel_roster", []),
        (None, "invalid_panel_roster", []),
        (["first", 1, "second"], "invalid_panel_roster", ["first", "second"]),
        (["first", " first "], "insufficient_participation", ["first"]),
        ([" first ", "second"], None, ["first", "second"]),
    ]
    fixtures = iter(cases)
    outcomes = []

    async def collaborate(**_kwargs):
        roster, _, _ = next(fixtures)
        return Row(final_answer="Useful advisory synthesis.", mode_used="debate", confidence=0.7,
                   debate_id="fixture-roster", unresolved_disagreements=[], models_used=["fixture-model"],
                   degraded=False, degradation_reasons=[], agent_coverage={}, failed_agents=[],
                   participating_agents=roster, key_evidence=[], total_tokens=5)

    async def record(*_args, **kwargs):
        outcomes.append(kwargs)

    monkeypatch.setattr(routes, "debate_engine", Row(run_collaboration=collaborate))
    monkeypatch.setattr(routes, "agent_registry", Row(get_agent=lambda key: Row(id=key)))
    monkeypatch.setattr(routes, "_record_task_outcome", record)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda topic, context, _: (topic, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/debate")(routes.debate_v1)
    client = TestClient(app)

    for _, failure, expected_roster in cases:
        response = client.post("/debate", json={"topic": "Compare the supplied proposals"})
        assert response.status_code == 200, response.text
        data = response.json()
        assert data["failure_state"] == failure
        assert data["answer"] == "Useful advisory synthesis."
        assert data["agents_used"] == expected_roster
        assert data["status"] == ("DEGRADED" if failure else "SUCCESS")
        assert bool(data["proposed_actions"]) == (failure is None)
        assert data["authorization_required"] == (failure is None)
        assert outcomes[-1]["status_value"] == ("degraded" if failure else "completed")


def test_debate_inconsistent_degradation_metadata_never_authorizes_consensus(monkeypatch):
    from types import SimpleNamespace as Row

    cases = [(None, []), (False, None), (False, "provider warning"),
             (False, [17]), (False, ["provider_unavailable"]), (False, [])]
    fixtures = iter(cases)
    outcomes = []

    async def collaborate(**_kwargs):
        flag, reasons = next(fixtures)
        return Row(final_answer="Usable advisory text.", mode_used="debate", confidence=0.7,
                   debate_id="fixture-degradation", unresolved_disagreements=[], models_used=["fixture-model"],
                   degraded=flag, degradation_reasons=reasons, agent_coverage={}, failed_agents=[],
                   participating_agents=["first", "second"], key_evidence=[], total_tokens=5)

    async def record(*_args, **kwargs):
        outcomes.append(kwargs)

    monkeypatch.setattr(routes, "debate_engine", Row(run_collaboration=collaborate))
    monkeypatch.setattr(routes, "agent_registry", Row(get_agent=lambda key: Row(id=key)))
    monkeypatch.setattr(routes, "_record_task_outcome", record)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda topic, context, _: (topic, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/debate")(routes.debate_v1)
    client = TestClient(app)

    for index, _ in enumerate(cases):
        response = client.post("/debate", json={"topic": "Compare the supplied proposals"})
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["answer"] == "Usable advisory text."
        healthy = index == len(cases) - 1
        assert body["status"] == ("SUCCESS" if healthy else "DEGRADED")
        assert body["authorization_required"] == healthy
        assert bool(body["proposed_actions"]) == healthy
        assert outcomes[-1]["status_value"] == ("completed" if healthy else "degraded")
        if not healthy:
            assert outcomes[-1]["metadata"]["degradation_reasons"]


def test_debate_requires_traceable_identity_before_consensus_advice(monkeypatch):
    from types import SimpleNamespace as Row

    cases = [None, "", "   ", True, {"id": "fixture"}, "valid-debate-id"]
    identities = iter(cases)
    outcomes = []

    async def collaborate(**_kwargs):
        return Row(final_answer="Usable advisory synthesis.", mode_used="debate", confidence=0.8,
                   debate_id=next(identities), unresolved_disagreements=[],
                   models_used=["fixture-model"], degraded=False, degradation_reasons=[],
                   agent_coverage={}, failed_agents=[], participating_agents=["first", "second"],
                   key_evidence=[], total_tokens=5)

    async def record(*_args, **kwargs):
        outcomes.append(kwargs)

    monkeypatch.setattr(routes, "debate_engine", Row(run_collaboration=collaborate))
    monkeypatch.setattr(routes, "agent_registry", Row(get_agent=lambda key: Row(id=key)))
    monkeypatch.setattr(routes, "_record_task_outcome", record)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda topic, context, _: (topic, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/debate")(routes.debate_v1)
    client = TestClient(app)

    for index, _ in enumerate(cases):
        response = client.post("/debate", json={"topic": "Compare the supplied proposals"})
        assert response.status_code == 200
        body = response.json()
        assert body["answer"] == "Usable advisory synthesis."
        healthy = index == len(cases) - 1
        assert body["status"] == ("SUCCESS" if healthy else "DEGRADED")
        assert body["authorization_required"] == healthy
        if healthy:
            assert body["proposed_actions"][0]["parameters"]["debate_id"] == "valid-debate-id"
        else:
            assert body["failure_state"] == "invalid_panel_identity"
            assert body["proposed_actions"] == []
            assert outcomes[-1]["metadata"]["debate_id"] is None


def test_debate_failed_specialists_cannot_be_reported_as_healthy_consensus(monkeypatch):
    from types import SimpleNamespace as Row

    batches = iter([["third"], [{"agent_id": "third", "reason": "unavailable"}], None, []])
    outcomes = []
    async def collaborate(**_kwargs):
        return Row(final_answer="Useful advisory synthesis.", mode_used="debate", confidence=0.8,
                   debate_id="fixture-debate", unresolved_disagreements=[], models_used=["fixture-model"],
                   degraded=False, degradation_reasons=[], agent_coverage={}, failed_agents=next(batches),
                   participating_agents=["first", "second"], key_evidence=[], total_tokens=5)
    async def record(*_args, **kwargs):
        outcomes.append(kwargs)
    monkeypatch.setattr(routes, "debate_engine", Row(run_collaboration=collaborate))
    monkeypatch.setattr(routes, "agent_registry", Row(get_agent=lambda key: Row(id=key)))
    monkeypatch.setattr(routes, "_record_task_outcome", record)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda topic, context, _: (topic, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/debate")(routes.debate_v1)
    client = TestClient(app)
    for index in range(4):
        response = client.post("/debate", json={"topic": "Compare the supplied proposals"})
        assert response.status_code == 200, response.text
        body = response.json()
        healthy = index == 3
        assert body["status"] == ("SUCCESS" if healthy else "DEGRADED")
        assert body["authorization_required"] == healthy
        assert bool(body["proposed_actions"]) == healthy
        assert outcomes[-1]["status_value"] == ("completed" if healthy else "degraded")
        if not healthy:
            assert body["failure_state"] == "partial_debate"
            assert outcomes[-1]["metadata"]["degradation_reasons"]
