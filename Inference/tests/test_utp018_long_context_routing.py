"""UTP-018: long request routed above the small-context limit."""

from app.providers.long_context_routing import (
    FakeProvider,
    route_long_request,
)

SMALL_LIMIT = 4_000
LARGE_LIMIT = 32_000


def _providers(**kwargs):
    return [FakeProvider("fixture-small", SMALL_LIMIT),
            FakeProvider("fixture-large", LARGE_LIMIT, **kwargs)]


def test_oversized_request_never_calls_small_context_provider():
    small, large = _providers()
    text = "fixture " * 9_000
    receipt = route_long_request(text, input_tokens=9_000,
                                 providers=[small, large])
    assert receipt["status"] == "completed"
    assert receipt["model_id"] == "fixture-large"
    assert receipt["input_count"] == 9_000
    assert receipt["finish_status"] == "completed"
    assert receipt["truncated"] is False
    assert small.calls == []
    assert len(large.calls) == 1
    assert large.calls[0]["text"] == text


def test_request_below_limit_uses_preferred_small_provider():
    small, large = _providers()
    receipt = route_long_request("short fixture", input_tokens=120,
                                 providers=[small, large])
    assert receipt["status"] == "completed"
    assert receipt["model_id"] == "fixture-small"
    assert len(small.calls) == 1
    assert large.calls == []


def test_rate_limit_falls_through_and_missing_fallback_is_typed():
    small = FakeProvider("fixture-small", SMALL_LIMIT)
    large = FakeProvider("fixture-large", LARGE_LIMIT, rate_limited=True)
    receipt = route_long_request("fixture " * 9_000, input_tokens=9_000,
                                 providers=[small, large])
    assert receipt["status"] == "missing_fallback"
    assert receipt["model_id"] is None
    assert receipt["finish_status"] is None
    assert receipt["truncated"] is False
    assert small.calls == []
    assert len(large.calls) == 1
    only_small = FakeProvider("fixture-small", SMALL_LIMIT)
    receipt = route_long_request("fixture " * 9_000, input_tokens=9_000,
                                 providers=[only_small])
    assert receipt["status"] == "missing_fallback"
    assert only_small.calls == []


def test_invalid_inputs_make_no_provider_calls():
    small, large = _providers()
    for text, tokens in [("", 10), (None, 10), ("x", 0), ("x", True),
                         ("x", "9000")]:
        receipt = route_long_request(text, input_tokens=tokens,
                                     providers=[small, large])
        assert receipt["status"] == "invalid_request"
        assert receipt["truncated"] is False
    assert small.calls == [] and large.calls == []


def test_m16_bool_tokens():
    from app.providers.long_context_routing import route_long_request,FakeProvider
    assert route_long_request("x",input_tokens=True,providers=[FakeProvider("m",10)])["status"]=="invalid_request"
