"""UTP-216: offline capability with limited memory."""

import math
import os
import sys

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), ".."),
)

from app.offline_capability import OfflineCapabilityEngine  # noqa: E402


class CountingRemote:
    def __init__(self):
        self.calls = 0

    def __call__(self, operation, payload):
        self.calls += 1
        return "remote result"


def test_supported_operations_run_offline_validly():
    remote = CountingRemote()
    engine = OfflineCapabilityEngine(memory_budget_bytes=4096, remote_call=remote)
    assert engine.run("normalize_text", "  hello   offline   world ").output == (
        "hello offline world"
    )
    tokens = engine.run("estimate_tokens", "one two three four").output
    assert tokens["words"] == 4 and tokens["estimated_tokens"] >= 1
    keywords = engine.run(
        "extract_keywords",
        {"text": "offline memory offline budget memory offline", "limit": 2},
    ).output
    assert keywords == ["offline", "memory"]
    summary = engine.run(
        "extractive_summary",
        {"text": "First point. Second point. Third point.", "limit": 2},
    ).output
    assert summary == "First point. Second point."
    sentiment = engine.run("classify_sentiment", "good great success").output
    assert sentiment["label"] == "positive"
    digest = engine.run("content_hash", "offline").output
    assert len(digest) == 64
    assert remote.calls == 0


def test_unsupported_operations_explain_and_never_call_remote():
    remote = CountingRemote()
    engine = OfflineCapabilityEngine(remote_call=remote)
    for operation in ("provider_completion", "translate", "web_search", "bogus_op"):
        result = engine.run(operation, "hello")
        assert result.status == "unsupported_offline"
        assert result.remote_call_made is False
        assert result.mock_used is False
        assert "no remote call was made" in result.explanation
        assert "normalize_text" in result.explanation
    assert remote.calls == 0


def test_mock_only_when_explicitly_permitted():
    remote = CountingRemote()
    calls = []

    def mock(operation, payload):
        calls.append(operation)
        return {"mocked": operation}

    denied = OfflineCapabilityEngine(
        allow_mock=False, mock_handler=mock, remote_call=remote
    )
    assert denied.run("generate_text", "hi").status == "unsupported_offline"
    assert calls == []

    permitted = OfflineCapabilityEngine(
        allow_mock=True, mock_handler=mock, remote_call=remote
    )
    result = permitted.run("generate_text", "hi")
    assert result.status == "ok"
    assert result.output == {"mocked": "generate_text"}
    assert result.mock_used is True
    assert result.remote_call_made is False
    assert calls == ["generate_text"]
    assert remote.calls == 0


def test_memory_budget_rejects_oversized_input_without_remote():
    remote = CountingRemote()
    engine = OfflineCapabilityEngine(memory_budget_bytes=256, remote_call=remote)
    result = engine.run("normalize_text", "x" * 1000)
    assert result.status == "memory_limit_exceeded"
    assert result.remote_call_made is False
    assert "256" in result.explanation
    assert remote.calls == 0


def test_cache_stays_within_budget_and_hits():
    engine = OfflineCapabilityEngine(memory_budget_bytes=512)
    first = engine.run("normalize_text", "alpha beta gamma")
    second = engine.run("normalize_text", "alpha beta gamma")
    assert first.cache_hit is False
    assert second.cache_hit is True
    assert second.output == "alpha beta gamma"
    for i in range(50):
        engine.run("content_hash", f"payload-{i}-" + "y" * 40)
        assert engine.cache_bytes_used <= 512


def test_invalid_inputs_are_typed_and_never_crash_or_call_remote():
    remote = CountingRemote()
    engine = OfflineCapabilityEngine(remote_call=remote)
    for payload in (None, True, 10**400, math.nan, math.inf, ["text"], {"text": 3},
                    {"text": "ok", "limit": True}, {"text": "ok", "limit": 0}):
        result = engine.run("normalize_text", payload)
        assert result.status == "invalid_input", payload
        assert result.remote_call_made is False
    assert engine.run(None, "x").status == "invalid_input"
    assert engine.run("", "x").status == "invalid_input"
    assert remote.calls == 0


def test_allow_mock_string_does_not_bypass_permission():
    calls = []

    def mock(operation, payload):
        calls.append(operation)
        return {"mocked": operation}

    for bad_value in ("false", "true", "yes", 1, 0, None):
        try:
            OfflineCapabilityEngine(allow_mock=bad_value, mock_handler=mock)
        except ValueError:
            pass
        else:
            raise AssertionError(f"allow_mock={bad_value!r} must be rejected")
    assert calls == []


def test_cached_mutable_output_cannot_be_poisoned_by_caller():
    engine = OfflineCapabilityEngine(memory_budget_bytes=4096)
    first = engine.run("estimate_tokens", "one two three")
    first.output["words"] = 999
    first.output["injected"] = True
    second = engine.run("estimate_tokens", "one two three")
    assert second.cache_hit is True
    assert second.output == {
        "estimated_tokens": 4,
        "characters": 13,
        "words": 3,
    }
    keywords_first = engine.run(
        "extract_keywords", {"text": "offline memory offline", "limit": 2}
    )
    keywords_first.output.append("poisoned")
    keywords_second = engine.run(
        "extract_keywords", {"text": "offline memory offline", "limit": 2}
    )
    assert keywords_second.cache_hit is True
    assert keywords_second.output == ["offline", "memory"]


def test_whitespace_operation_and_mock_exception_no_leak():
    engine = OfflineCapabilityEngine(
        allow_mock=True,
        mock_handler=lambda op, payload: (_ for _ in ()).throw(
            RuntimeError("secret-token-123")))
    assert engine.run("   ").status == "invalid_input"
    result = engine.run("generate_text")
    assert result.status == "mock_error"
    assert "secret-token-123" not in result.explanation


def test_padded_operation():
    engine = OfflineCapabilityEngine()
    result = engine.run(" normalize_text ", {"text": " Hello "})
    assert result.status in ("ok", "success", "completed")
