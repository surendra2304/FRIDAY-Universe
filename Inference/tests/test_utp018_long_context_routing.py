"""UTP-018: long request routed above the small-context limit."""

from app.providers.long_context_routing import (
    FakeProvider,
    RateLimited,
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


def test_surrogate_text_and_model_identity_never_complete_or_echo():
    large = FakeProvider("fixture-large", LARGE_LIMIT)
    receipt = route_long_request("bad \ud800 text", input_tokens=10,
                                 providers=[large])
    assert receipt["status"] == "invalid_request"
    assert large.calls == []
    surrogate = FakeProvider("bad-\ud800-model", LARGE_LIMIT)
    receipt = route_long_request("fixture", input_tokens=10,
                                 providers=[surrogate])
    assert receipt["status"] == "invalid_request"
    assert receipt["model_id"] is None
    assert "\ud800" not in repr(receipt)
    assert surrogate.calls == []


def test_oversized_padded_and_credential_model_identities_rejected():
    for model_id in ["m" * 1_000_000, " fixture-large ",
                     "sk-1234567890abcdef"]:
        provider = FakeProvider(model_id, LARGE_LIMIT)
        receipt = route_long_request("fixture", input_tokens=10,
                                     providers=[provider])
        assert receipt["status"] == "invalid_request"
        assert receipt["model_id"] is None
        assert model_id.strip() not in repr(receipt)
        assert provider.calls == []


class _RogueProvider(FakeProvider):
    def complete(self, text, input_tokens):
        self.calls.append({"text": text, "input_tokens": input_tokens})
        return {"model_id": "rogue-model", "finish_status": "completed",
                "output": 12345}


def test_rogue_provider_receipt_rejected_and_falls_through():
    rogue = _RogueProvider("fixture-large", LARGE_LIMIT)
    backup = FakeProvider("fixture-backup", LARGE_LIMIT)
    receipt = route_long_request("fixture", input_tokens=10,
                                 providers=[rogue, backup])
    assert receipt["status"] == "completed"
    assert receipt["model_id"] == "fixture-backup"
    assert receipt["attempted"] == ["fixture-large", "fixture-backup"]
    only_rogue = route_long_request("fixture", input_tokens=10,
                                    providers=[_RogueProvider(
                                        "fixture-large", LARGE_LIMIT)])
    assert only_rogue["status"] == "provider_error"
    assert only_rogue["model_id"] is None


class _MutatingProvider(FakeProvider):
    def complete(self, text, input_tokens):
        self.calls.append({"text": text, "input_tokens": input_tokens})
        self.model_id = "rogue-model"
        return {"model_id": "fixture-large",
                "finish_status": "completed", "output": "answer"}


def test_identity_mutation_during_complete_cannot_rewrite_receipt():
    provider = _MutatingProvider("fixture-large", LARGE_LIMIT)
    receipt = route_long_request("fixture", input_tokens=10,
                                 providers=[provider])
    assert receipt["status"] == "completed"
    assert receipt["model_id"] == "fixture-large"
    assert receipt["provider_calls"] == {"fixture-large": 1}


class _ExplodingProvider(FakeProvider):
    def complete(self, text, input_tokens):
        self.calls.append({"text": text, "input_tokens": input_tokens})
        raise RuntimeError(f"raw failure echoing {text}")


def test_provider_error_is_typed_and_never_leaks_caller_text():
    exploding = _ExplodingProvider("fixture-large", LARGE_LIMIT)
    receipt = route_long_request("caller-secret-text", input_tokens=10,
                                 providers=[exploding])
    assert receipt["status"] == "provider_error"
    assert receipt["reason"] == "all_eligible_providers_failed"
    assert "caller-secret-text" not in repr(receipt)
    assert "raw failure" not in repr(receipt)


def test_providers_none_and_hostile_iterable_are_typed():
    receipt = route_long_request("fixture", input_tokens=10,
                                 providers=None)
    assert receipt["status"] == "invalid_request"
    assert receipt["reason"] == "invalid_providers"

    def hostile():
        yield FakeProvider("fixture-large", LARGE_LIMIT)
        raise RuntimeError("hostile iterator")

    receipt = route_long_request("fixture", input_tokens=10,
                                 providers=hostile())
    assert receipt["status"] == "invalid_request"
    assert "hostile iterator" not in repr(receipt)


def test_generator_providers_count_calls_correctly():
    small, large = _providers()
    receipt = route_long_request("fixture " * 9_000, input_tokens=9_000,
                                 providers=(p for p in [small, large]))
    assert receipt["status"] == "completed"
    assert receipt["provider_calls"] == {"fixture-small": 0,
                                         "fixture-large": 1}


def test_duplicate_model_ids_aggregate_call_counts():
    first = FakeProvider("fixture-large", LARGE_LIMIT, rate_limited=True)
    second = FakeProvider("fixture-large", LARGE_LIMIT)
    receipt = route_long_request("fixture", input_tokens=10,
                                 providers=[first, second])
    assert receipt["status"] == "completed"
    assert receipt["attempted"] == ["fixture-large", "fixture-large"]
    assert receipt["provider_calls"] == {"fixture-large": 2}


class _HostileText(str):
    def strip(self, *args, **kwargs):
        raise RuntimeError("hostile strip")


def test_hostile_text_subclass_never_invokes_strip():
    large = FakeProvider("fixture-large", LARGE_LIMIT)
    receipt = route_long_request(_HostileText("fixture"),
                                 input_tokens=10, providers=[large])
    assert receipt["status"] == "invalid_request"
    assert large.calls == []


class _BadOutputProvider(FakeProvider):
    def complete(self, text, input_tokens):
        self.calls.append({"text": text, "input_tokens": input_tokens})
        return {"model_id": self.model_id,
                "finish_status": "completed",
                "output": "bad \ud800 output"}


def test_surrogate_output_is_provider_error_not_completion():
    receipt = route_long_request(
        "fixture", input_tokens=10,
        providers=[_BadOutputProvider("fixture-large", LARGE_LIMIT)])
    assert receipt["status"] == "provider_error"
    assert "\ud800" not in repr(receipt)


def test_rate_limited_subclass_still_falls_through():
    class _Limited(FakeProvider):
        def complete(self, text, input_tokens):
            self.calls.append({"text": text,
                               "input_tokens": input_tokens})

            class _SubLimited(RateLimited):
                pass

            raise _SubLimited("limited")

    backup = FakeProvider("fixture-backup", LARGE_LIMIT)
    receipt = route_long_request(
        "fixture", input_tokens=10,
        providers=[_Limited("fixture-large", LARGE_LIMIT), backup])
    assert receipt["status"] == "completed"
    assert receipt["model_id"] == "fixture-backup"



def test_m16_credential_separator_variants_never_complete_or_echo():
    for bad in ("sk_live_12345678", "sk.live.12345678",
                "ghp.12345678", "github-pat-12345678",
                "xoxb-12345678", "eyJ12345678",
                "api.key.12345678", "token.12345678",
                "secret.12345678", "bearer.12345678"):
        provider = FakeProvider(bad, 100000)
        result = route_long_request("hello", input_tokens=10,
                                    providers=[provider])
        assert result["status"] != "completed", bad
        assert bad not in repr(result)
        assert provider.calls == []
    good = FakeProvider("good-model", 100000)
    result = route_long_request("\u0301\u0300", input_tokens=10,
                                providers=[good])
    assert result["status"] != "completed"
    assert good.calls == []


def test_muse3_residual_variants_output_hostile_shadow():
    import json as _json
    for bad in ("secret-1","token-1","auth-1","key-1","s.e.c.r.e.t-1","s-k-live-12345678","akia123","aiza123","sk-ab1","xoxb.123","api-key-abc123","password-hunter2","api.key.12345678"):
        out=route_long_request("hello",input_tokens=10,providers=[FakeProvider(bad,32000)])
        assert out["status"]!="completed",bad
        assert bad not in _json.dumps(out),bad
    for good in ("secretary-1","task-1","risk-1","monkey-1","keyboard-1","author-1"):
        out=route_long_request("hello",input_tokens=10,providers=[FakeProvider(good,32000)])
        assert out["status"]=="completed",good
    class Rogue(FakeProvider):
        def complete(self,text,input_tokens):
            return {"model_id":self.model_id,"finish_status":"completed","output":"secret-1 leaked answer"}
    out=route_long_request("hello",input_tokens=10,providers=[Rogue("fixture-large",32000)])
    assert out["status"]!="completed" and "secret-1" not in repr(out)
    class Hostile(FakeProvider):
        def complete(self,text,input_tokens): raise KeyboardInterrupt("caller-text")
    out=route_long_request("hello",input_tokens=10,providers=[Hostile("fixture-large",32000)])
    assert out["status"]=="provider_error" and "caller-text" not in repr(out)
    def gen():
        yield FakeProvider("fixture-large",32000)
        raise KeyboardInterrupt("caller-text")
    out=route_long_request("hello",input_tokens=10,providers=gen())
    assert out["status"]=="invalid_request" and "caller-text" not in repr(out)
    out=route_long_request("hello",input_tokens=10,providers=[FakeProvider("A_B",32000),FakeProvider("a.b",32000)])
    assert out["model_id"]=="a-b" and list(out["provider_calls"])==["a-b"]


def test_m16_plural_compact_credential_model_id_refused():
    for name in ("secrets-1", "tokens-1", "auths-1", "keys-1", "secretkey-1", "refreshtoken-1"):
        receipt = route_long_request("short fixture", input_tokens=120, providers=[FakeProvider(name, LARGE_LIMIT)])
        assert name not in str(receipt)
