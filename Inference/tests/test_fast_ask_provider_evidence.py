"""The fast /ask route must distinguish provider output from empirical evidence."""
from types import SimpleNamespace as Row

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import v1_core_routes as routes


def test_fast_ask_withholds_blank_answer_and_recovers_without_fake_evidence(monkeypatch):
    outputs = iter([" \n", "నమస్కారం. The fixture reply is ready."])

    async def execute(_):
        return Row(
            content=next(outputs), degraded=False, error=None, provider_used="fixture",
            model_used="fixture-model", agent_role="system_architect",
            finish_reason="stop", served_by_provider=None, served_by_policy=False,
            token_usage={"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
        )

    monkeypatch.setattr(routes.unified_provider_manager, "execute", execute)
    monkeypatch.setattr(routes, "_scrub_and_verify", lambda prompt, context, _: (prompt, context))
    monkeypatch.setattr(routes, "_check_insufficient_data", lambda *_: (False, []))
    app = FastAPI()
    app.post("/ask")(routes.ask_v1)
    client = TestClient(app)
    body = {"prompt": "Recommend a response to the test prompt", "mode": "fast"}
    blank = client.post("/ask", json=body)
    assert blank.status_code == 200, blank.text  # the task envelope carries degradation in-band
    failure = blank.json()
    assert failure["status"] == "DEGRADED"
    assert failure["failure_state"] == "empty_completion"
    assert failure["answer"] == ""
    assert failure["evidence"] == []
    assert failure["proposed_actions"] == []
    assert failure["authorization_required"] is False

    recovered = client.post("/ask", json=body)
    assert recovered.status_code == 200, recovered.text
    good = recovered.json()
    assert good["status"] == "SUCCESS"
    assert good["answer"].startswith("నమస్కారం")
    assert good["provider_metadata"]["provider"] == "fixture"
    assert good["evidence"] == []
    assert "one model" in good["reasoning_summary"]
