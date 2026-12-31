"""UTP-179: provider verdict identical across all task-read routes."""

from app.selfrepair.provider_verdict_routes import ProviderVerdictFixture

CLEAN = {"task_id": "clean", "status": "terminal",
         "provider_kind": "clean",
         "proof": {"audit_event": True, "graph_result": True}}
FALLBACK = {"task_id": "fallback", "status": "terminal",
            "provider_kind": "fallback",
            "proof": {"audit_event": True, "graph_result": True}}
MOCK = {"task_id": "mock", "status": "terminal",
        "provider_kind": "mock",
        "proof": {"audit_event": True, "graph_result": True}}
MISSING = {"task_id": "missing", "status": "terminal",
           "provider_kind": "clean",
           "proof": {"audit_event": True, "graph_result": False}}


def _fixture():
    fx = ProviderVerdictFixture()
    for record in (CLEAN, FALLBACK, MOCK, MISSING):
        assert fx.add(record)["accepted"]
    return fx


def _verdicts(routes):
    return {(r["provider_verdict"], r["degraded_stamp"],
             r["real_provider"], r["clean"]) for r in routes.values()}


def test_clean_control_identical_no_degraded_stamp():
    routes = _fixture().all_routes("clean")
    assert _verdicts(routes) == {("real_clean", None, True, True)}


def test_fallback_and_mock_marked_on_every_route():
    fx = _fixture()
    assert _verdicts(fx.all_routes("fallback")) == {
        ("real_fallback_degraded", "fallback_provider", True, False)}
    assert _verdicts(fx.all_routes("mock")) == {
        ("mock_not_real", "mock_provider", False, False)}


def test_missing_proof_never_borrows_clean_and_sink_is_local():
    fx = _fixture()
    routes = fx.all_routes("missing")
    assert _verdicts(routes) == {
        ("unknown_missing_proof", "missing_proof:graph_result",
         False, False)}
    assert len(fx.webhook_sink) == 1
    assert fx.webhook_sink[0]["provider_verdict"] == \
        "unknown_missing_proof"
    # Non-True proof values do not count as proof.
    fx.add({"task_id": "string-proof", "provider_kind": "clean",
            "proof": {"audit_event": "true", "graph_result": 1}})
    assert fx.detail("string-proof")["clean"] is False
    assert fx.poll("nope")["provider_verdict"] == \
        "unknown_missing_proof"


def test_present_degraded_stamp_blocks_clean_every_route():
    fx = ProviderVerdictFixture()
    fx.add(dict(CLEAN, task_id="stamped",
                degraded_stamp="fallback_provider"))
    assert _verdicts(fx.all_routes("stamped")) == {
        ("real_degraded_stamped", "fallback_provider", True, False)}
    # Non-string / padded stamps also stay marked, never clean.
    fx.add(dict(CLEAN, task_id="stamped2", degraded_stamp=" mock "))
    assert fx.detail("stamped2")["degraded_stamp"] == "mock"
    assert fx.poll("stamped2")["clean"] is False
    fx.add(dict(CLEAN, task_id="stamped3", degraded_stamp=["x"]))
    assert fx.detail("stamped3")["clean"] is False
    assert fx.detail("stamped3")["degraded_stamp"] == \
        "degraded_stamp_present"
    # Blank stamp is no stamp; clean control still clean.
    fx.add(dict(CLEAN, task_id="blank", degraded_stamp="  "))
    assert fx.detail("blank")["clean"] is True


def test_proof_mutation_after_add_cannot_flip_to_clean():
    fx = ProviderVerdictFixture()
    record = {"task_id": "mut", "provider_kind": "clean",
              "proof": {"audit_event": False, "graph_result": False}}
    fx.add(record)
    record["proof"]["audit_event"] = True
    record["proof"]["graph_result"] = True
    assert fx.detail("mut")["clean"] is False
    # Padded task IDs are the same identity.
    assert fx.add(dict(CLEAN, task_id=" mut "))["accepted"] is False
    assert fx.detail(" mut ")["task_id"] == "mut"


def test_m16_padded_kind():
    from app.selfrepair.provider_verdict_routes import provider_verdict
    assert provider_verdict({"provider_kind":" mock "})["clean"] is False


def test_surrogate_and_oversized_identity_and_stamp_never_echo():
    import json
    fx = ProviderVerdictFixture()
    assert fx.add(dict(CLEAN, task_id="bad\ud800"))["accepted"] is False
    assert fx.add(dict(CLEAN, task_id="x" * 1_000_000))["accepted"] is False
    assert fx.add(dict(CLEAN, task_id="stamped-surrogate",
                       degraded_stamp="mock\ud800"))["accepted"]
    view = fx.detail("stamped-surrogate")
    assert view["clean"] is False
    assert view["degraded_stamp"] == "degraded_stamp_present"
    json.dumps(view).encode("utf-8")
    for bad in ("bad\ud800", "x" * 1_000_000, {"id": 1}):
        route = fx.poll(bad)
        assert route["status"] == "unknown_task"
        assert route["task_id"] is None
        json.dumps(route).encode("utf-8")


def test_hostile_containers_and_strings_return_typed_results():
    from collections.abc import Mapping as _Mapping
    from app.selfrepair.provider_verdict_routes import provider_verdict

    class HostileMap(_Mapping):
        def __getitem__(self, key):
            raise RuntimeError("secret-caller-text")
        def __iter__(self):
            raise RuntimeError("secret-caller-text")
        def __len__(self):
            return 1
        def get(self, key, default=None):
            raise RuntimeError("secret-caller-text")

    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("secret-caller-text")

    for record in (HostileMap(),
                   dict(CLEAN, provider_kind=HostileStr("clean")),
                   dict(CLEAN, degraded_stamp=HostileStr("mock")),
                   dict(CLEAN, proof=HostileMap())):
        verdict = provider_verdict(record)
        assert verdict["clean"] is False
        assert "secret-caller-text" not in repr(verdict)
    fx = ProviderVerdictFixture()
    assert fx.add(HostileMap())["accepted"] is False
    assert fx.add(dict(CLEAN, task_id=HostileStr("clean")))["accepted"] is False


def test_undeepcopyable_record_extra_is_typed_rejection():
    import threading
    fx = ProviderVerdictFixture()
    result = fx.add(dict(CLEAN, task_id="locky", extra=threading.Lock()))
    assert result == {"accepted": False, "reason": "invalid_record"}
    assert fx.detail("locky")["status"] == "unknown_task"


def test_status_validated_never_echoed_unvalidated():
    fx = ProviderVerdictFixture()
    fx.add(dict(CLEAN, task_id="dict-status", status={"x": 1}))
    view = fx.detail("dict-status")
    assert view["status"] == "unknown_status"
    fx.add(dict(CLEAN, task_id="surrogate-status", status="done\ud800"))
    assert fx.poll("surrogate-status")["status"] == "unknown_status"
    fx.add(dict(CLEAN, task_id="ok-status", status="terminal"))
    assert fx.detail("ok-status")["status"] == "terminal"


def test_secret_shaped_stamp_and_id_not_echoed():
    fx = ProviderVerdictFixture()
    assert fx.add(dict(CLEAN, task_id="sk-abcdefghijklmnop"))["accepted"] is False
    fx.add(dict(CLEAN, task_id="secret-stamp",
                degraded_stamp="sk-abcdefghijklmnop"))
    view = fx.detail("secret-stamp")
    assert view["clean"] is False
    assert "sk-" not in repr(view)


def test_m16_credential_separator_variants_never_echoed():
    import json as _json
    for bad in ("sk_live_x", "s k_live_x", "sk.live_x", "sk%2Dlive_x", "ghp.x", "api+key=x", "bearer.x", "github-pat-x", "xoxb_x", "eyJabc.def", "s\u043a_live_x", "\u0301\u0302"):
        fixture = ProviderVerdictFixture()
        assert fixture.add({"task_id": bad})["accepted"] is False, bad
        view = fixture.detail(bad)
        assert bad not in _json.dumps(view), bad


def test_muse3_residual_secret_variants_and_benign_ids():
    import json as _json
    for bad in ("secret-1", "token-1", "auth-1", "key-1", "s.e.c.r.e.t-1",
                "%73ecret-1", "%2573ecret-1", "aiza123", "s\u0435cret-1",
                "\uff53ecret-1", "pass-word-1", "github-pat-1"):
        fixture = ProviderVerdictFixture()
        assert fixture.add(dict(CLEAN, task_id=bad))["accepted"] is False, bad
        assert bad not in _json.dumps(fixture.detail(bad)), bad
        fixture.add(dict(CLEAN, task_id="stamped-x", degraded_stamp=bad))
        assert bad not in _json.dumps(fixture.detail("stamped-x")), bad
    for good in ("task-1", "risk-1", "secretary-1", "monkey-1",
                 "keyboard-1", "author-1"):
        fixture = ProviderVerdictFixture()
        assert fixture.add(dict(CLEAN, task_id=good))["accepted"], good
        assert fixture.detail(good)["clean"] is True, good

def test_shadow_and_padded_ids_are_one_identity():
    fx = ProviderVerdictFixture()
    assert fx.add(dict(CLEAN, task_id="a-b"))["accepted"]
    for alias in ("a_b", "a.b", "A-B", " a-b "):
        assert fx.add(dict(CLEAN, task_id=alias))["accepted"] is False, alias
        view = fx.detail(alias)
        assert view["task_id"] == "a-b", alias
        assert view["clean"] is True, alias
