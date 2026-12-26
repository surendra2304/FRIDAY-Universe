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




def test_m16_structured_receipt_detail_behavioural(monkeypatch):
    # Behavioural (not source-inspection): the 422 detail is a structured
    # mapping carrying receipt_id / outcome_status / missing.
    client, system = _client(monkeypatch)
    _matrix(client, complete=False)
    r = client.post(f"{B}/recommend", json={"problem_statement": "m16"})
    assert r.status_code == 422
    detail = r.json()["detail"]
    assert isinstance(detail, dict)
    assert detail["outcome_status"] == "rejected_incomplete"
    assert detail["missing"] == ["B / quality"]
    assert detail["receipt_id"] in detail["message"]
    assert system._recommendations[-1].recommendation_id == detail["receipt_id"]


def test_unicode_duplicate_names_nfkc_casefold():
    system = DecisionRecommendationSystem()
    system.add_criterion("cost")
    for dup in ["\uff23\uff2f\uff33\uff34", " Cost ", "COST"]:  # fullwidth / padded / case
        with pytest.raises(HTTPException) as exc:
            system.add_criterion(dup)
        assert exc.value.status_code == 409
        assert dup.strip() not in str(exc.value.detail)  # redacted echo
    system.add_criterion("caf\u00e9")  # composed
    with pytest.raises(HTTPException):
        system.add_criterion("cafe\u0301")  # decomposed combining accent
    system.add_alternative("alpha")
    with pytest.raises(HTTPException):
        system.add_alternative("\uff21\uff2c\uff30\uff28\uff21")


def test_surrogate_and_oversized_names_typed_422():
    system = DecisionRecommendationSystem()
    for bad in ["\ud800cost", "", "   ", None, 123, "x" * 5000, "x" * 5_000_000]:
        with pytest.raises(HTTPException) as exc:
            system.add_criterion(bad)
        assert exc.value.status_code == 422
        with pytest.raises(HTTPException) as exc:
            system.add_alternative(bad)
        assert exc.value.status_code == 422
    assert not system._criteria and not system._alternatives


def test_weight_direction_risk_return_validated():
    import math
    system = DecisionRecommendationSystem()
    for bad_weight in [math.nan, math.inf, -math.inf, True, "1", 0, -1, 10 ** 400]:
        with pytest.raises(HTTPException) as exc:
            system.add_criterion("w", weight=bad_weight)
        assert exc.value.status_code == 422
    for bad_direction in ["sideways", None, 1, ""]:
        with pytest.raises(HTTPException):
            system.add_criterion("d", direction=bad_direction)
    for kwargs in [{"risk_score": math.nan}, {"risk_score": True},
                   {"return_projection": math.inf}, {"return_projection": "x"},
                   {"description": "\ud800"}]:
        with pytest.raises(HTTPException) as exc:
            system.add_alternative("a", **kwargs)
        assert exc.value.status_code == 422


def test_score_validated_and_bogus_criterion_rejected():
    import math
    system = DecisionRecommendationSystem()
    crit = system.add_criterion("cost")
    alt = system.add_alternative("A")
    with pytest.raises(HTTPException) as exc:
        system.score_alternative(alt.alternative_id, "bogus-criterion", 0.5)
    assert exc.value.status_code == 404
    for bad in [math.nan, math.inf, True, "0.5", None, 10 ** 400]:
        with pytest.raises(HTTPException) as exc:
            system.score_alternative(alt.alternative_id, crit.criterion_id, bad)
        assert exc.value.status_code == 422
    assert alt.criteria_scores == {}


def test_malformed_problem_statement_rejection_still_recorded():
    for bad in [None, "\ud800oops", 123, ""]:
        system = DecisionRecommendationSystem()
        crit = system.add_criterion("cost")
        alt = system.add_alternative("A")  # unscored -> incomplete
        with pytest.raises(HTTPException) as exc:
            system.recommend(bad)
        assert exc.value.status_code == 422
        detail = exc.value.detail
        assert isinstance(detail, dict) and detail["receipt_id"]
        rejected = [x for x in system._recommendations
                    if x.outcome.get("status") == "rejected_incomplete"]
        assert len(rejected) == 1
        assert rejected[0].recommendation_id == detail["receipt_id"]


def test_malformed_problem_statement_complete_matrix_422_no_decision():
    system = DecisionRecommendationSystem()
    crit = system.add_criterion("cost")
    alt = system.add_alternative("A")
    system.score_alternative(alt.alternative_id, crit.criterion_id, 0.9)
    with pytest.raises(HTTPException) as exc:
        system.recommend(None)
    assert exc.value.status_code == 422
    assert system._recommendations == []


def test_receipt_readback_not_truncated_after_many():
    system = DecisionRecommendationSystem()
    system.add_criterion("cost")
    system.add_alternative("A")
    receipts = []
    for i in range(12):
        with pytest.raises(HTTPException) as exc:
            system.recommend(f"attempt {i}")
        receipts.append(exc.value.detail["receipt_id"])
    report = system.get_report()
    ids = [x["receipt_id"] for x in report["recent_recommendations"]]
    assert receipts[0] in ids and len(ids) == 12
    assert [x["receipt_id"] for x in report["receipts"]] == receipts


def test_report_tolerates_non_dict_outcome_and_provenance():
    system = DecisionRecommendationSystem()
    crit = system.add_criterion("cost")
    alt = system.add_alternative("A")
    system.score_alternative(alt.alternative_id, crit.criterion_id, 0.9)
    rec = system.recommend("ok")
    rec.outcome = "not-a-dict"
    rec.provenance = None
    report = system.get_report()  # must not raise AttributeError
    entry = report["recent_recommendations"][0]
    assert entry["outcome_status"] == "unknown"
    assert entry["data_status"] == "unknown"
    assert entry["receipt_id"] == rec.recommendation_id


def test_stored_nan_score_cannot_produce_nan_confidence():
    import math
    system = DecisionRecommendationSystem()
    crit = system.add_criterion("cost")
    alt = system.add_alternative("A")
    system.score_alternative(alt.alternative_id, crit.criterion_id, 0.9)
    alt.criteria_scores[crit.criterion_id] = math.nan  # direct mutation
    with pytest.raises(HTTPException) as exc:
        system.recommend("ok")
    assert exc.value.status_code == 422


def test_muse11_residual_variants_shadow():
    from cortex_api.decision_recommendation_system import _utp037_canonical_name, _utp037_name_key
    for bad in ("akia123", "aiza123", "sk-ab1"):
        with pytest.raises(HTTPException):
            _utp037_canonical_name(bad, "criterion")
    assert _utp037_canonical_name("secretary-1", "criterion") == "secretary-1"
    assert _utp037_name_key("cost-1") == _utp037_name_key("cost_1")
