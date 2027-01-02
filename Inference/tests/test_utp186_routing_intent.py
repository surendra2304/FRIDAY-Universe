"""UTP-186: routing separate from intent completion."""

import json
from decimal import Decimal
from fractions import Fraction

import pytest

from app.providers.routing_intent import run_request

BASE = dict(request_class="chat", selected_route="route-a",
            selected_model="model-a")


def test_fast_and_slow_route_observable_only_valid_intent_success():
    fast = run_request(**BASE, outcome="completed", latency_ms=50,
                       intent_valid=True)
    assert fast["intent_success"] is True
    assert fast["route_receipt"]["selected_route"] == "route-a"
    assert fast["completion_receipt"]["latency_ms"] == 50
    slow = run_request(**BASE, outcome="timeout", latency_ms=50,
                       intent_valid=True)
    assert slow["route_receipt"]["selected_route"] == "route-a"
    assert slow["intent_success"] is False
    assert slow["completion_receipt"]["type"] == "timeout"
    assert slow["completion_receipt"]["latency_ms"] is None
    assert slow["completion_receipt"]["actual_model"] is None


def test_fallback_actual_model_and_invalid_intent_not_success():
    fb = run_request(**BASE, outcome="timeout_fallback",
                     fallback_model="model-b", latency_ms=80,
                     intent_valid=True)
    assert fb["completion_receipt"]["actual_model"] == "model-b"
    assert fb["completion_receipt"]["timeout_latency_ms"] is None
    assert fb["intent_success"] is True
    invalid = run_request(**BASE, outcome="completed", latency_ms=10,
                          intent_valid=False)
    assert invalid["intent_success"] is False
    assert invalid["completion_receipt"]["latency_ms"] is None
    for not_true in (1, "true", None):
        r = run_request(**BASE, outcome="completed", latency_ms=10,
                        intent_valid=not_true)
        assert r["intent_success"] is False


def test_identity_canonicalised_and_benign_token_id_works():
    r = run_request(request_class=" chat ", selected_route=" route-a ",
                    selected_model=" token-1 ", outcome="completed",
                    latency_ms=5, intent_valid=True)
    assert r["route_receipt"] == {"type": "route_selection",
                                  "request_class": "chat",
                                  "selected_route": "route-a",
                                  "selected_model": "token-1"}
    assert r["completion_receipt"]["actual_model"] == "token-1"


@pytest.mark.parametrize("field,value", [
    ("request_class", " "), ("request_class", None),
    ("selected_route", None), ("selected_route", ""),
    ("selected_model", ["m"]), ("selected_model", 123),
    ("selected_model", "\ud800"), ("selected_model", "x" * 5000),
    ("selected_model", "a\x00b"), ("selected_model", "\u0301"),
    ("selected_model", "sk-12345678"), ("selected_route", "a\u200bb"),
])
def test_malformed_identity_refused_without_echo(field, value):
    kw = dict(BASE, outcome="completed", latency_ms=1, intent_valid=True)
    kw[field] = value
    with pytest.raises(ValueError) as exc:
        run_request(**kw)
    assert str(exc.value) == "invalid_identity"


def test_hostile_str_subclass_refused_without_invoking():
    class Hostile(str):
        def strip(self, *a):
            raise RuntimeError("caller-secret-text")
    with pytest.raises(ValueError) as exc:
        run_request(**dict(BASE, selected_model=Hostile("model-a")),
                    outcome="completed", intent_valid=True)
    assert "caller-secret-text" not in str(exc.value)


@pytest.mark.parametrize("fallback", ["   ", 123, ["model-b"], "\ud800",
                                      "x" * 5000, "model-a", " model-a "])
def test_malformed_or_same_fallback_refused(fallback):
    with pytest.raises(ValueError):
        run_request(**BASE, outcome="timeout_fallback",
                    fallback_model=fallback, latency_ms=1,
                    intent_valid=True)


def test_padded_fallback_canonicalised_and_missing_refused():
    fb = run_request(**BASE, outcome="timeout_fallback",
                     fallback_model=" model-b ", latency_ms=1,
                     intent_valid=True)
    assert fb["completion_receipt"]["actual_model"] == "model-b"
    with pytest.raises(ValueError):
        run_request(**BASE, outcome="timeout_fallback", intent_valid=True)


@pytest.mark.parametrize("latency", [10**400, -5, float("nan"),
                                     float("inf"), True, "50", None,
                                     86_400_001, Decimal("NaN"),
                                     Fraction(-1, 2)])
def test_unusable_latency_nulled_not_crashing(latency):
    r = run_request(**BASE, outcome="completed", latency_ms=latency,
                    intent_valid=True)
    assert r["intent_success"] is True
    assert r["completion_receipt"]["latency_ms"] is None
    json.dumps(r, allow_nan=False)


def test_exact_decimal_and_fraction_latency_accepted():
    for latency, expected in [(Decimal("12.5"), 12.5),
                              (Fraction(25, 2), 12.5), (0, 0)]:
        r = run_request(**BASE, outcome="completed", latency_ms=latency,
                        intent_valid=True)
        assert r["completion_receipt"]["latency_ms"] == expected


@pytest.mark.parametrize("outcome", ["unknown", " completed", "COMPLETED",
                                     None, 123])
def test_invalid_outcome_typed_without_echo(outcome):
    with pytest.raises(ValueError) as exc:
        run_request(**BASE, outcome=outcome, intent_valid=True)
    assert str(exc.value) == "invalid_outcome"


def test_receipts_not_aliased_across_calls():
    a = run_request(**BASE, outcome="completed", latency_ms=1,
                    intent_valid=True)
    a["route_receipt"]["selected_model"] = "mutated"
    b = run_request(**BASE, outcome="completed", latency_ms=1,
                    intent_valid=True)
    assert b["route_receipt"]["selected_model"] == "model-a"
    json.dumps(b, allow_nan=False)


def test_muse11_credential_model_refused():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        with pytest.raises(ValueError):
            run_request(**{**BASE, "selected_model": bad}, outcome="completed", latency_ms=5, intent_valid=True)


def test_muse11_plural_credential_model_refused():
    for bad in ("secrets-1", "secretkey-1", "k-e-y-s-1"):
        with pytest.raises(ValueError):
            run_request(**{**BASE, "selected_model": bad}, outcome="completed", latency_ms=5, intent_valid=True)
