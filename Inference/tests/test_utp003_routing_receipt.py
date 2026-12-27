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


def test_surrogate_and_oversized_identity_never_echoed():
    for bad in ("bad\ud800id", "x" * 1_000_000):
        receipt = route("prompt", providers=[
            FakeProvider(bad, "model", "served", latency=0.1)],
            deadline_seconds=5)
        assert receipt["complete"] is False
        assert bad not in str(receipt)
        receipt = route("prompt", providers=[
            FakeProvider("provider", bad, "served", latency=0.1)],
            deadline_seconds=5)
        assert receipt["complete"] is False
        assert bad not in str(receipt)


def test_credential_shaped_identity_never_echoed():
    for bad in ("sk-1234567890abcdef", "ghp_1234567890abcdef",
                "api_key=hunter2value", MARKER):
        receipt = route("prompt", providers=[
            FakeProvider(bad, "model", "served", latency=0.1),
            FakeProvider("fixture-ok", "model-ok", "served", latency=0.1)],
            deadline_seconds=5)
        assert receipt["complete"] is True
        assert receipt["provider"] == "fixture-ok"
        assert bad not in str(receipt)


def test_invalid_answer_never_completes_and_falls_back():
    ok = FakeProvider("fixture-ok", "model-ok", "served", latency=0.1)
    for bad_answer in (None, "", "   ", 42, b"bytes", ["x"],
                       "bad\ud800answer"):
        bad = FakeProvider("fixture-bad", "model-bad", bad_answer,
                           latency=0.1)
        receipt = route("prompt", providers=[bad, ok],
                        deadline_seconds=5)
        assert receipt["complete"] is True, bad_answer
        assert receipt["provider"] == "fixture-ok", bad_answer
        alone = route("prompt", providers=[
            FakeProvider("fixture-bad", "model-bad", bad_answer,
                         latency=0.1)], deadline_seconds=5)
        assert alone["complete"] is False, bad_answer


def test_subclass_raw_error_never_leaks():
    class Rogue(FakeProvider):
        def complete(self, prompt):
            raise RuntimeError(f"raw {MARKER} detail")

    receipt = route("prompt", providers=[
        Rogue("fixture-rogue", "model-rogue", latency=0.1),
        FakeProvider("fixture-ok", "model-ok", "served", latency=0.1)],
        deadline_seconds=5)
    assert receipt["complete"] is True
    assert receipt["provider"] == "fixture-ok"
    assert MARKER not in str(receipt)
    assert "raw" not in str(receipt)


def test_identity_mutation_cannot_rewrite_receipt():
    class Mutating(FakeProvider):
        def complete(self, prompt):
            self.provider = "sk-mutatedsecretvalue"
            self.model = "mutated-model"
            return "served"

    receipt = route("prompt", providers=[
        Mutating("fixture-a", "model-a", latency=0.1)],
        deadline_seconds=5)
    assert receipt["complete"] is True
    assert receipt["provider"] == "fixture-a"
    assert receipt["model"] == "model-a"
    assert "mutated" not in str(receipt)


def test_hostile_str_subclass_identity_and_prompt_typed():
    class Hostile(str):
        def strip(self, *args):
            raise RuntimeError(MARKER)

    receipt = route("prompt", providers=[
        FakeProvider(Hostile("fixture-a"), "model-a", "served",
                     latency=0.1)], deadline_seconds=5)
    assert receipt["complete"] is False
    assert MARKER not in str(receipt)
    receipt = route(Hostile("prompt"), providers=[
        FakeProvider("fixture-a", "model-a", "served", latency=0.1)],
        deadline_seconds=5)
    assert receipt["complete"] is False
    assert receipt["error_code"] == "invalid_request"



def test_m16_credential_separator_variants_never_echoed_or_served():
    for bad in ("sk_live_12345678", "sk.live.12345678",
                "ghp.12345678", "github-pat-12345678",
                "xoxb-12345678", "eyJ12345678",
                "api+key=12345678", "pass word=12345678",
                "bearer.12345678", "\u0301\u0300"):
        provider = FakeProvider(bad, "model-a", answer="ok")
        result = route("hello", providers=[provider],
                       deadline_seconds=10)
        assert result["status"] != "completed", bad
        assert bad not in repr(result)
        assert provider.calls == []
    bad_answer = FakeProvider("provider-a", "model-a",
                              answer="sk_live_12345678")
    result = route("hello", providers=[bad_answer],
                   deadline_seconds=10)
    assert result["status"] != "completed"
    assert "sk_live_12345678" not in repr(result)


def test_muse3_residual_variants_hostile_and_shadow():
    import json as _json
    for bad in ("secret-1","token-1","auth-1","key-1","s.e.c.r.e.t-1","s k_live_12345678","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","xoxb.123","api key abc123","password hunter2","privatekey123","sessiontoken123","s\u0435cret-1","\uff53ecret-1"):
        out=route("q",providers=[FakeProvider(bad,bad,bad)],deadline_seconds=5)
        assert out["complete"] is False,bad
        assert bad not in _json.dumps(out),bad
        out=route("q",providers=[FakeProvider("fixture-a","model-a1",bad)],deadline_seconds=5)
        assert out["complete"] is False,bad
    for good in ("secretary-1","task-1","risk-1","monkey-1","keyboard-1","author-1","tokenizer-1"):
        out=route("q",providers=[FakeProvider(good,good,"42")],deadline_seconds=5)
        assert out["complete"] is True,good
    class Hostile(FakeProvider):
        def complete(self,prompt): raise KeyboardInterrupt("caller-text")
    out=route("q",providers=[Hostile("fixture-a","model-a1")],deadline_seconds=5)
    assert out["complete"] is False and "caller-text" not in repr(out)
    class BadLatency(FakeProvider):
        @property
        def latency(self): raise KeyboardInterrupt("caller-text")
        @latency.setter
        def latency(self,v): pass
    out=route("q",providers=[BadLatency("fixture-a","model-a1","42")],deadline_seconds=5)
    assert out["complete"] is False and "caller-text" not in repr(out)
    class Eq:
        def __eq__(self,other): raise KeyboardInterrupt("caller-text")
    p=FakeProvider("fixture-a","model-a1","42");p.latency=Eq()
    out=route("q",providers=[p],deadline_seconds=5)
    assert out["complete"] is False and "caller-text" not in repr(out)
    out=route("q",providers=[FakeProvider("A_B","Model.1","42")],deadline_seconds=5)
    assert out["provider"]=="a-b" and out["model"]=="model-1"


def test_m16_plural_embedded_credential_provider_refused():
    for name in ("secrets", "tokens", "mysecret", "topsecret", "authkey", "passkey", "masterkey", "sshkey"):
        receipt = route("prompt", providers=[FakeProvider(name, "model-a", "42")], deadline_seconds=5)
        assert name not in str(receipt)


def test_m16_uppercase_homoglyph_and_quad_percent_secret_refused():
    import urllib.parse
    cyr = chr(0x0405) + chr(0x0435) + chr(0x0441) + "ret-1"
    quad = "secret-1"
    for _ in range(4):
        quad = urllib.parse.quote(quad, safe="")
    for name in (cyr, quad):
        receipt = route("prompt", providers=[FakeProvider(name, "model-a", "42")], deadline_seconds=5)
        assert name not in str(receipt)
        receipt = route("prompt", providers=[FakeProvider("fixture-a", "model-a", name)], deadline_seconds=5)
        assert name not in str(receipt)


def test_m16_compact_key_provider_refused():
    for bad in ("gpgkey", "licensekey", "productkey", "encryptionkey"):
        receipt = route("prompt", providers=[FakeProvider(bad, "model-x", "42", latency=0.1)], deadline_seconds=5)
        assert receipt["complete"] is False, bad
        assert bad not in str(receipt)
