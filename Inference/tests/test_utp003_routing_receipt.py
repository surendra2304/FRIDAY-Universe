"""UTP-003: actual routing receipts and bounded, leak-free failure."""

from app.providers.routing_receipt import FakeProvider, route

MARKER = "SYNTHETIC-SENSITIVE-MARKER"


def test_baseline_receipts_name_actual_provider_and_model():
    primary = FakeProvider("fixture-a", "model-a1", "42", latency=0.1)
    receipt = route("known answer?", providers=[primary],
                    deadline_seconds=5)
    assert receipt["complete"] is True
    assert receipt["provider"] == "fixture-a"
    assert receipt["model"] == "model-a1"
    structured = route("structured research prompt",
                       providers=[FakeProvider("fixture-b", "model-b2",
                                               "{}", latency=0.2)],
                       deadline_seconds=5)
    assert structured["provider"] == "fixture-b"
    assert structured["model"] == "model-b2"


def test_delayed_primary_falls_back_within_total_deadline():
    slow = FakeProvider("fixture-slow", "model-slow", "late answer",
                        latency=30)
    fast = FakeProvider("fixture-fast", "model-fast", "fallback answer",
                        latency=0.5)
    receipt = route("prompt", providers=[slow, fast],
                    deadline_seconds=5, attempt_deadline_seconds=2)
    assert receipt["complete"] is True
    assert receipt["provider"] == "fixture-fast"
    assert receipt["answer"] == "fallback answer"
    assert receipt["attempted"][0]["outcome"] == "timeout"
    assert receipt["elapsed"] <= 5
    assert "late answer" not in str(receipt)


def test_delayed_only_provider_is_typed_timeout():
    slow = FakeProvider("fixture-slow", "model-slow", "late", latency=30)
    receipt = route("prompt", providers=[slow], deadline_seconds=5,
                    attempt_deadline_seconds=2)
    assert receipt["status"] == "timeout"
    assert receipt["complete"] is False
    assert receipt["error_code"] == "routing_timeout"
    assert receipt["elapsed"] <= 5


def test_provider_error_never_leaks_marker():
    down = FakeProvider("fixture-down", "model-down", latency=0.1,
                        error=f"boom {MARKER} raw detail")
    receipt = route("prompt", providers=[down], deadline_seconds=5)
    assert receipt["complete"] is False
    assert receipt["error_code"] == "provider_unavailable"
    assert MARKER not in str(receipt)
    assert "raw detail" not in str(receipt)


def test_error_then_fallback_names_fallback_without_marker():
    down = FakeProvider("fixture-down", "model-down", latency=0.1,
                        error=MARKER)
    ok = FakeProvider("fixture-ok", "model-ok", "served", latency=0.1)
    receipt = route("prompt", providers=[down, ok], deadline_seconds=5)
    assert receipt["complete"] is True
    assert receipt["provider"] == "fixture-ok"
    assert MARKER not in str(receipt)


def test_invalid_requests_never_complete():
    ok = FakeProvider("fixture-ok", "model-ok", "served")
    for prompt, deadline in [("", 5), (None, 5), ("x", 0), ("x", -1),
                             ("x", float("nan")), ("x", "5"), ("x", True)]:
        receipt = route(prompt, providers=[ok],
                        deadline_seconds=deadline)
        assert receipt["complete"] is False
        assert receipt["error_code"] == "invalid_request"


def test_huge_int_deadline_and_latency_typed_not_overflow():
    ok = FakeProvider("fixture-ok", "model-ok", "served", latency=0.1)
    receipt = route("prompt", providers=[ok], deadline_seconds=10**400)
    assert receipt["complete"] is False
    assert receipt["error_code"] == "invalid_request"
    huge = FakeProvider("fixture-huge", "model-huge", "served",
                        latency=10**400)
    receipt = route("prompt", providers=[huge, ok], deadline_seconds=5)
    assert receipt["complete"] is True
    assert receipt["provider"] == "fixture-ok"
    receipt = route("prompt", providers=[ok], deadline_seconds=5,
                    attempt_deadline_seconds=10**400)
    assert receipt["error_code"] == "invalid_request"


def test_whitespace_provider_or_model_never_completes():
    for provider, model in [(" ", "model"), ("provider", " "),
                            ("  ", "  "), ("", "model")]:
        blank = FakeProvider(provider, model, "served", latency=0.1)
        receipt = route("prompt", providers=[blank], deadline_seconds=5)
        assert receipt["complete"] is False
    padded = FakeProvider(" fixture-ok ", " model-ok ", "served",
                          latency=0.1)
    receipt = route("prompt", providers=[padded], deadline_seconds=5)
    assert receipt["provider"] == "fixture-ok"
    assert receipt["model"] == "model-ok"


def test_malformed_providers_shape_typed_not_raise():
    for bad in (123, "abc", [object()], [None], None, {"a": 1}):
        receipt = route("prompt", providers=bad, deadline_seconds=5)
        assert receipt["complete"] is False, bad
        assert receipt["error_code"] == "invalid_request", bad


def test_m16_blank_prompt():
    from app.providers.routing_receipt import route,FakeProvider
    assert route(" ",providers=[FakeProvider("p","m","a")],deadline_seconds=1)["status"]=="invalid_request"
