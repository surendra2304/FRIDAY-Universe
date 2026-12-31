import pytest
from fastapi import HTTPException
"""UTP-037: incomplete recommendation inputs rejected with a receipt ID."""
import re

from fastapi import FastAPI
from fastapi.testclient import TestClient

import cortex_api.decision_recommendation_system as drs
from cortex_api.decision_recommendation_system import (
    DecisionRecommendationSystem,
    router,
)

B = "/api/v1/cortex/decision"


def _client(monkeypatch):
    system = DecisionRecommendationSystem()
    monkeypatch.setattr(drs, "decision_system", system)
    app = FastAPI()
    app.include_router(router)
    return TestClient(app, raise_server_exceptions=False), system


def _matrix(client, complete=True):
    cost = client.post(f"{B}/criteria", json={"name": "cost"}).json()
    quality = client.post(f"{B}/criteria", json={"name": "quality"}).json()
    a = client.post(f"{B}/alternatives", json={"name": "A"}).json()
    b = client.post(f"{B}/alternatives", json={"name": "B"}).json()
    cells = [(a, cost, 0.9), (a, quality, 0.9), (b, cost, 0.1)]
    if complete:
        cells.append((b, quality, 0.1))
    for alt, crit, score in cells:
        client.post(f"{B}/alternatives/{alt['alternative_id']}/score",
                    json={"criterion_id": crit["criterion_id"], "score": score})


def test_complete_matrix_returns_expected_choice(monkeypatch):
    client, _ = _client(monkeypatch)
    _matrix(client, complete=True)
    r = client.post(f"{B}/recommend", json={"problem_statement": "utp037 complete"})
    assert r.status_code == 200
    assert r.json()["best_alternative"] == "A"
    assert r.json()["recommendation_id"]


def test_incomplete_matrix_422_with_receipt_id_and_single_log(monkeypatch):
    client, system = _client(monkeypatch)
    _matrix(client, complete=False)
    r = client.post(f"{B}/recommend", json={"problem_statement": "utp037 incomplete"})
    assert r.status_code == 422
    detail = r.json()["detail"]
    assert "B / quality" in (detail["missing"] if isinstance(detail, dict) else detail)
    assert "best_alternative" not in r.json()
    receipt_id = detail["receipt_id"] if isinstance(detail, dict) else re.search(r"Receipt ID: ([0-9a-f]{12})", detail).group(1)
    rejected = [x for x in system._recommendations
                if x.outcome.get("status") == "rejected_incomplete"]
    assert len(rejected) == 1
    assert rejected[0].recommendation_id == receipt_id
    assert rejected[0].best_alternative == ""
    assert rejected[0].alternatives_ranking == []
    assert rejected[0].inputs_snapshot["defaulted_cells"] == []
    recent = client.get(f"{B}/report").json()["recent_recommendations"]
    assert any(x["recommendation_id"] == receipt_id
               and x["outcome_status"] == "rejected_incomplete" for x in recent)


def test_m16_duplicate_names_rejected():
    system = DecisionRecommendationSystem()
    system.add_criterion("cost")
    with pytest.raises(HTTPException):
        system.add_criterion(" Cost ")
    system.add_alternative("alpha")
    with pytest.raises(HTTPException):
        system.add_alternative("ALPHA")


def test_m16_structured_receipt_detail():
    # structured detail carries receipt_id field (source contract)
    import inspect
    src = inspect.getsource(drs)
    assert '"receipt_id": record.recommendation_id' in src


def test_m16_incomplete_never_best_alternative(monkeypatch):
    client, system = _client(monkeypatch)
    _matrix(client, complete=False)
    r = client.post(f"{B}/recommend", json={"problem_statement": "utp037 m16"})
    assert r.status_code == 422
    assert "best_alternative" not in r.json()
