"""UTP-098: require comparable evidence before admitting a candidate model.

Pass: every result names model id, fixture version, number of graded
examples and actual serve status.  Only the fully supported candidate
is eligible to be presented for approval; incomplete measurements stay
unqualified and never silently change the catalogue.
"""

import copy

import pytest

from app.providers.candidate_evidence import (
    CandidateEvidence, evaluate_candidate,
    evaluate_candidates,
    present_for_approval,
)

BASELINE = "fixture-v3"
MIN_GRADED = 50


def _full(**overrides):
    measurement = {
        "model_id": "candidate-a",
        "fixture_version": BASELINE,
        "graded_examples": 80,
        "serve_status": "served",
    }
    measurement.update(overrides)
    return measurement


def _judge(measurement):
    return evaluate_candidate(
        measurement,
        baseline_fixture_version=BASELINE,
        minimum_graded_examples=MIN_GRADED,
    )


def test_fully_supported_candidate_is_eligible_for_approval():
    result = _judge(_full())
    assert result.qualified is True
    assert result.eligible_for_approval is True
    assert result.reasons == ()
    assert result.catalogue_changed is False
    # Every result names all four evidence fields.
    assert result.as_dict() == {
        "model_id": "candidate-a",
        "fixture_version": BASELINE,
        "graded_examples": 80,
        "serve_status": "served",
        "qualified": True,
        "eligible_for_approval": True,
        "reasons": [],
        "catalogue_changed": False,
    }


@pytest.mark.parametrize(
    "measurement,reason_fragment",
    [
        (_full(model_id=None), "model_id missing"),
        (_full(model_id="  "), "model_id missing"),
        (_full(fixture_version=None), "fixture_version missing"),
        (_full(fixture_version="fixture-v2"), "not comparable"),
        (_full(graded_examples=None), "graded_examples missing"),
        (_full(graded_examples="80"), "graded_examples missing"),
        (_full(graded_examples=True), "graded_examples missing"),
        (_full(graded_examples=MIN_GRADED - 1), "below required minimum"),
        (_full(graded_examples=0), "below required minimum"),
        (_full(serve_status=None), "serve_status missing"),
        (_full(serve_status="substituted"), "did not serve"),
        (_full(serve_status="failed"), "did not serve"),
        (_full(serve_status="unknown"), "did not serve"),
    ],
)
def test_incomplete_measurement_stays_unqualified(measurement, reason_fragment):
    result = _judge(measurement)
    assert result.qualified is False
    assert result.eligible_for_approval is False
    assert result.catalogue_changed is False
    assert any(reason_fragment in reason for reason in result.reasons)
    # Fields are still named on the result, never silently dropped.
    named = result.as_dict()
    for field_name in (
        "model_id",
        "fixture_version",
        "graded_examples",
        "serve_status",
    ):
        assert field_name in named


def test_empty_measurement_names_every_missing_field():
    result = _judge({})
    assert result.qualified is False
    assert result.model_id is None
    assert result.fixture_version is None
    assert result.graded_examples is None
    assert result.serve_status is None
    assert len(result.reasons) == 4


def test_only_fully_supported_candidate_is_presented_for_approval():
    catalogue = [{"model_id": "incumbent", "fixture_version": BASELINE}]
    catalogue_before = copy.deepcopy(catalogue)
    results = evaluate_candidates(
        [
            _full(model_id="candidate-a"),
            _full(model_id="candidate-b", fixture_version="fixture-v2"),
            _full(model_id="candidate-c", graded_examples=3),
            _full(model_id="candidate-d", serve_status="substituted"),
            {"model_id": "candidate-e"},
        ],
        baseline_fixture_version=BASELINE,
        minimum_graded_examples=MIN_GRADED,
        catalogue=catalogue,
    )
    presented = present_for_approval(results)
    assert [r.model_id for r in presented] == ["candidate-a"]
    assert all(not r.eligible_for_approval for r in results[1:])
    # Incomplete (and complete) measurements never change the catalogue.
    assert catalogue == catalogue_before
    assert all(r.catalogue_changed is False for r in results)


def test_gate_rejects_an_unnamed_baseline_or_minimum():
    with pytest.raises(ValueError):
        evaluate_candidate(
            _full(), baseline_fixture_version=" ", minimum_graded_examples=MIN_GRADED
        )
    with pytest.raises(ValueError):
        evaluate_candidate(
            _full(), baseline_fixture_version=BASELINE, minimum_graded_examples=0
        )


def test_m16_forged_evidence_not_presented():
    forged = CandidateEvidence(model_id=None, fixture_version=None,
                               graded_examples=None, serve_status=None,
                               qualified=False, eligible_for_approval=True)
    assert present_for_approval([forged]) == []
    assert evaluate_candidates("x", baseline_fixture_version="v1",
                               minimum_graded_examples=1) == []


def test_m16_forged_record_not_presented():
    forged = CandidateEvidence(
        model_id="candidate-x", fixture_version="fx-OTHER",
        graded_examples=0, serve_status="served",
        qualified=True, eligible_for_approval=True, reasons=())
    assert present_for_approval([forged]) == []


def test_m16_conflicting_duplicate_revokes_first():
    good = {"model_id": "candidate-a", "fixture_version": BASELINE,
            "graded_examples": MIN_GRADED, "serve_status": "served"}
    bad = dict(good, serve_status="failed")
    results = evaluate_candidates(
        [good, bad], baseline_fixture_version=BASELINE,
        minimum_graded_examples=MIN_GRADED)
    assert present_for_approval(results) == []
    assert all(not r.eligible_for_approval for r in results)


def test_m16_identity_bounded_and_fixture_not_echoed():
    result = evaluate_candidate(
        {"model_id": "x" * 1000000, "fixture_version": "SECRET-TOKEN",
         "graded_examples": MIN_GRADED, "serve_status": "served"},
        baseline_fixture_version=BASELINE,
        minimum_graded_examples=MIN_GRADED)
    assert result.model_id is None
    assert "SECRET-TOKEN" not in " ".join(result.reasons)


def test_m16_case_variant_duplicate_revoked():
    results = evaluate_candidates(
        [{"model_id": "candidate-a", "fixture_version": "fx-1", "graded_examples": 10, "serve_status": "served"},
         {"model_id": "Candidate-A", "fixture_version": "fx-1", "graded_examples": 10, "serve_status": "served"}],
        baseline_fixture_version="fx-1", minimum_graded_examples=5)
    assert present_for_approval(results) == []


def test_m16_hostile_measurement_no_echo():
    class Hostile(dict):
        def get(self, *a, **k):
            raise RuntimeError("SECRET-VALUE")
    result = evaluate_candidate(Hostile(), baseline_fixture_version="fx-1", minimum_graded_examples=5)
    assert not result.qualified
    assert "SECRET-VALUE" not in str(result.as_dict())


def test_m16_padded_model_id_unqualified():
    from app.providers.candidate_evidence import evaluate_candidate

    result = evaluate_candidate(
        {"model_id": " model-a ", "fixture_version": "fx1",
         "graded_examples": 10, "serve_status": "served"},
        baseline_fixture_version="fx1", minimum_graded_examples=1)
    assert result.qualified is False


def test_m16_fullwidth_model_id_unqualified():
    from app.providers.candidate_evidence import evaluate_candidate

    result = evaluate_candidate(
        {"model_id": "ｍｏｄｅｌ-a", "fixture_version": "fx1",
         "graded_examples": 10, "serve_status": "served"},
        baseline_fixture_version="fx1", minimum_graded_examples=1)
    assert result.qualified is False
