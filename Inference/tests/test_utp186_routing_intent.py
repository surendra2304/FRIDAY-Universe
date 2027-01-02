"""UTP-186: routing separate from intent completion."""

from app.providers.routing_intent import run_request

BASE = dict(request_class="chat", selected_route="route-a",
            selected_model="model-a")


def test_fast_and_slow_route_observable_only_valid_intent_success():
    fast = run_request(**BASE, outcome="completed", latency_ms=50,
                       intent_valid=True)
    assert fast["intent_success"] is True
    assert fast["route_receipt"]["selected_route"] == "route-a"
    slow = run_request(**BASE, outcome="timeout")
    assert slow["route_receipt"]["selected_route"] == "route-a"
    assert slow["intent_success"] is False
    assert slow["completion_receipt"]["type"] == "timeout"
    assert slow["completion_receipt"]["latency_ms"] is None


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


def test_m16_invalid_latency_never_receipt():
    for bad in (10**400, -1, float("nan"), float("inf")):
        out = run_request(**BASE, outcome="completed", latency_ms=bad,
                          intent_valid=True)
        assert out["completion_receipt"]["latency_ms"] is None
