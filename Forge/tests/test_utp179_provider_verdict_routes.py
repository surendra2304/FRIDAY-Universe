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
    assert fx.detail(" mut ")["task_id"] == " mut "


def test_m16_padded_kind():
    from app.selfrepair.provider_verdict_routes import provider_verdict
    assert provider_verdict({"provider_kind":" mock "})["clean"] is False
