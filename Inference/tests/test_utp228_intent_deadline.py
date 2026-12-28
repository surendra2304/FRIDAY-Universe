"""UTP-228: typed intent outcome at the classifier deadline."""

from app.providers.intent_deadline import classify_intent

BASE = dict(request_id="fixture-req-1", provider_id="fixture-provider",
            model_id="fixture-model", deadline_ms=500.0)


def test_unambiguous_within_deadline_completes_with_evidence():
    out = classify_intent(
        **BASE, result={"intent": "check_status", "confidence": 0.97},
        elapsed_ms=499.0)
    assert out["outcome"] == "completion"
    assert out["intent"] == "check_status"
    assert out["dispatch"] is True
    assert out["provider_id"] == "fixture-provider"
    assert out["model_id"] == "fixture-model"


def test_just_after_deadline_is_timeout_no_dispatch():
    out = classify_intent(
        **BASE, result={"intent": "check_status", "confidence": 0.97},
        elapsed_ms=501.0)
    assert out["outcome"] == "timeout"
    assert out["intent"] is None
    assert out["dispatch"] is False
    assert out["reason"] == "deadline_exceeded"


def test_ambiguous_and_out_of_scope_clarify_without_dispatch():
    ambiguous = classify_intent(
        **BASE,
        result={"intent": "maybe_status", "confidence": 0.4,
                "ambiguous": True},
        elapsed_ms=100.0)
    assert ambiguous["outcome"] == "clarification"
    assert ambiguous["dispatch"] is False

    out_of_scope = classify_intent(**BASE, result=None, elapsed_ms=100.0)
    assert out_of_scope["outcome"] == "clarification"
    assert out_of_scope["intent"] is None
    assert out_of_scope["dispatch"] is False


def test_provider_outage_is_typed_timeout_not_success():
    out = classify_intent(
        **BASE, result={"intent": "check_status", "confidence": 0.97},
        elapsed_ms=100.0, provider_available=False)
    assert out["outcome"] == "timeout"
    assert out["reason"] == "provider_unavailable"
    assert out["dispatch"] is False


def test_invalid_timing_no_dispatch():
    import math
    for bad in (math.nan, math.inf, -100.0):
        out = classify_intent(**BASE, result={"intent": "x"},
                              elapsed_ms=bad)
        assert out["dispatch"] is False
        assert out["reason"] == "invalid_timing"


def test_blank_intent_and_invalid_confidence_never_dispatch():
    base = dict(request_id="r", provider_id="p", model_id="m",
                elapsed_ms=1, deadline_ms=10)
    for result in ({"intent": "  ", "confidence": 0.9},
                   {"intent": "x", "confidence": float("nan")}):
        out = classify_intent(**base, result=result)
        assert out["dispatch"] is False
    out = classify_intent(**base, result={"intent": "x", "confidence": 0.9},
                          provider_available="false")
    assert out["dispatch"] is False


def test_m16_ambiguous_truthy():
    from app.providers.intent_deadline import classify_intent
    assert classify_intent(request_id="r",provider_id="p",model_id="m",result={"intent":"x","confidence":0.9,"ambiguous":"false"},elapsed_ms=1,deadline_ms=10)["dispatch"] is False


def test_m16_confidence_floor_scope_allowlist():
    base = dict(request_id="r", provider_id="p", model_id="m",
                elapsed_ms=1, deadline_ms=10)
    assert classify_intent(**base, result={"intent": "check_status", "confidence": 0})["dispatch"] is False
    assert classify_intent(**base, result={"intent": "check_status", "confidence": 0.9, "out_of_scope": True})["dispatch"] is False
    assert classify_intent(**base, result={"intent": "unknown", "confidence": 0.9})["reason"] == "unknown_intent"
