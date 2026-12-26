"""UTP-213: requested contract version held stable across fallback."""

from app.providers.contract_version_routing import (
    Contract,
    FakeProvider,
    route_with_contract,
)

V1 = Contract("answer-contract:v1", "answer-contract", ["answer"])
V2 = Contract("answer-contract:v2", "answer-contract",
              ["answer", "citations"])


def test_v1_only_fallback_reply_is_typed_mismatch_not_cached():
    primary = FakeProvider("fixture-primary", down=True)
    fallback = FakeProvider("fixture-fallback", {"answer": "only v1"})
    cache = {}
    receipt = route_with_contract(
        "synthetic request", contract=V2,
        providers=[primary, fallback], cache=cache)
    assert receipt["status"] == "contract_mismatch"
    assert receipt["complete"] is False
    assert receipt["contract_id"] == "answer-contract:v2"
    assert cache == {}


def test_exact_v2_fallback_completes_and_names_provider():
    primary = FakeProvider("fixture-primary", down=True)
    fallback = FakeProvider(
        "fixture-fallback",
        {"answer": "exact v2", "citations": "fixture-source"})
    cache = {}
    receipt = route_with_contract(
        "synthetic request", contract=V2,
        providers=[primary, fallback], cache=cache)
    assert receipt["status"] == "completed"
    assert receipt["complete"] is True
    assert receipt["provider"] == "fixture-fallback"
    assert receipt["attempted"] == ["fixture-primary", "fixture-fallback"]
    assert cache["answer-contract:v2"]["contract_id"] == \
        "answer-contract:v2"
    assert cache["answer-contract:v2"]["provider"] == "fixture-fallback"


def test_same_display_name_versions_are_not_substituted():
    assert V1.display_name == V2.display_name
    assert V1.contract_id != V2.contract_id
    provider = FakeProvider("fixture-only", {"answer": "v1 shape"})
    cache = {}
    receipt = route_with_contract(
        "synthetic request", contract=V2,
        providers=[provider], cache=cache)
    assert receipt["complete"] is False
    assert "answer-contract:v1" not in cache
    assert "answer-contract:v2" not in cache


def test_invalid_and_all_down_never_complete():
    cache = {}
    for prompt, contract in [("", V2), (None, V2), ("x", None),
                             ("x", "answer-contract:v2")]:
        receipt = route_with_contract(
            prompt, contract=contract,
            providers=[FakeProvider("fixture-a", {"answer": "a",
                                                   "citations": "c"})],
            cache=cache)
        assert receipt["status"] == "invalid_request"
        assert receipt["complete"] is False
    down = FakeProvider("fixture-down", down=True)
    receipt = route_with_contract(
        "synthetic request", contract=V2, providers=[down], cache=cache)
    assert receipt["status"] == "missing_fallback"
    assert receipt["complete"] is False
    assert cache == {}


def test_wrong_contract_primary_continues_to_exact_fallback():
    primary = FakeProvider("fixture-primary", {"answer": "v1 only"})
    fallback = FakeProvider(
        "fixture-fallback",
        {"answer": "exact v2", "citations": "fixture-source"})
    cache = {}
    receipt = route_with_contract(
        "synthetic request", contract=V2,
        providers=[primary, fallback], cache=cache)
    assert receipt["status"] == "completed"
    assert receipt["provider"] == "fixture-fallback"
    assert receipt["attempted"] == ["fixture-primary", "fixture-fallback"]


def test_malformed_inputs_typed_never_raise():
    good = FakeProvider("fixture-a", {"answer": "a", "citations": "c"})
    for providers, cache in [(123, {}), ("abc", {}), ([None], {}),
                             ([good], []), (None, {}), ([], {})]:
        receipt = route_with_contract(
            "synthetic request", contract=V2,
            providers=providers, cache=cache)
        assert receipt["status"] == "invalid_request"
        assert receipt["complete"] is False

    class Boom(FakeProvider):
        def complete(self, prompt):
            raise RuntimeError("internal detail must not leak")

    receipt = route_with_contract(
        "synthetic request", contract=V2,
        providers=[Boom("fixture-boom")], cache={})
    assert receipt["status"] == "provider_error"
    assert receipt["complete"] is False
    assert "internal detail" not in str(receipt)


def test_blank_contract_identity_and_string_fields_invalid():
    good = FakeProvider("fixture-a", {"answer": "a", "citations": "c"})
    for contract in [Contract(" ", "answer-contract", ["answer"]),
                     Contract("answer-contract:v2", "answer-contract",
                              "answer"),
                     Contract("answer-contract:v2", " ", ["answer"]),
                     Contract("answer-contract:v2", "answer-contract",
                              ["answer", " "])]:
        cache = {}
        receipt = route_with_contract(
            "synthetic request", contract=contract,
            providers=[good], cache=cache)
        assert receipt["status"] == "invalid_request"
        assert receipt["complete"] is False
        assert cache == {}


def test_receipt_payload_mutation_does_not_corrupt_cache():
    provider = FakeProvider(
        "fixture-a", {"answer": "exact v2", "citations": "src"})
    cache = {}
    receipt = route_with_contract(
        "synthetic request", contract=V2,
        providers=[provider], cache=cache)
    receipt["payload"]["answer"] = "tampered"
    assert cache["answer-contract:v2"]["payload"]["answer"] == "exact v2"


def test_m16_padded_identity_normalized():
    c = Contract(" v2 ", "Name", ["answer"])
    prov = FakeProvider(" m1 ", {"answer": "ok"})
    cache = {}
    out = route_with_contract("hi", contract=c, providers=[prov], cache=cache)
    assert out["complete"] is True and out["contract_id"] == "v2" and "v2" in cache


def test_m16_non_ascii_contract_invalid():
    bad = Contract("answer-contract:v1é", "answer-contract", ["answer"])
    assert bad.is_valid() is False


def test_m16_credential_contract_never_completed():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123", "eyJabc.def.ghi"):
        contract = Contract(bad, "Summary", ["answer"])
        result = route_with_contract("q", contract=contract, providers=[FakeProvider("p1", {"answer": "ok"})], cache={})
        assert result["complete"] is False, bad
        assert bad not in _json.dumps(result), bad
