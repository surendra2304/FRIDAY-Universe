"""UTP-171: separate simulated provider pool states."""

import json

import pytest

from app.providers.provider_pools import SimulatedProviderPools


def test_separate_states_independent_recovery_zero_to_unavailable():
    pools = SimulatedProviderPools(["pool-a", "pool-b", "pool-c"],
                                   recovery_seconds=60)
    pools.signal("pool-a", "success", now=0)
    pools.signal("pool-b", "hard_exhaustion", now=0)
    pools.signal("pool-c", "transient_failure", now=0)
    summary = pools.summary(now=1)
    assert summary["pools"] == {"healthy": ["pool-a"],
                                "exhausted": ["pool-b"],
                                "temporarily_unavailable": ["pool-c"]}
    assert pools.route(now=1) == "pool-a"
    assert pools.calls == {"pool-a": 1, "pool-b": 0, "pool-c": 0}
    # Clock recovery affects only pool-c; exhausted stays exhausted.
    summary = pools.summary(now=61)
    assert summary["pools"]["healthy"] == ["pool-a", "pool-c"]
    assert summary["pools"]["exhausted"] == ["pool-b"]
    # Reset one pool only.
    pools.reset("pool-b")
    summary = pools.summary(now=61)
    assert summary["pools"]["healthy"] == ["pool-a", "pool-b", "pool-c"]


def test_m16_bare_pool():
    # A bare string is a malformed container, not an empty pool set.
    with pytest.raises(ValueError):
        SimulatedProviderPools("abc")


def test_m16_ci_trigger():
    assert SimulatedProviderPools(["a"]).route(now=0) == "a"


def test_m16_pool_id_and_recovery_validation():
    pools = SimulatedProviderPools(["a"], recovery_seconds=60)
    pools.signal(" a ", "transient_failure", now=0)
    assert pools.route(now=0) is None
    pools.reset(" a ")
    assert pools.route(now=0) == "a"
    for bad in ([], {}, None, 123):
        with pytest.raises(KeyError):
            pools.signal(bad, "success", now=0)
    for bad in (-1, float("nan"), float("inf"), True, "60"):
        with pytest.raises(ValueError):
            SimulatedProviderPools(["a"], recovery_seconds=bad)


def test_hard_exhaustion_is_sticky_against_transient_and_clock():
    pools = SimulatedProviderPools(["a"], recovery_seconds=60)
    pools.signal("a", "hard_exhaustion", now=0)
    pools.signal("a", "transient_failure", now=0)
    assert pools.summary(now=61)["pools"]["exhausted"] == ["a"]
    assert pools.route(now=10**6) is None


def test_operator_authority_binds_reset_and_resurrection():
    pools = SimulatedProviderPools(["a"], operator_token="operator-1")
    pools.signal("a", "hard_exhaustion", now=0)
    with pytest.raises(PermissionError):
        pools.reset("a")
    with pytest.raises(PermissionError):
        pools.signal("a", "success", now=1, authority="operator-2")
    assert pools.summary(now=1)["pools"]["exhausted"] == ["a"]
    pools.signal("a", "success", now=2, authority="operator-1")
    assert pools.route(now=2) == "a"
    pools.signal("a", "hard_exhaustion", now=3)
    pools.reset("a", authority="operator-1")
    assert pools.summary(now=3)["pools"]["healthy"] == ["a"]


def test_identity_validated_bounded_and_never_echoed():
    secret = "sk-" + "x" * 24
    for bad in (["\ud800x"], ["x" * 1000000], [secret], [""], ["  "],
                [None], [123], ["a", " a "], ["\u0301"], ["a\u200bb"]):
        with pytest.raises(ValueError) as excinfo:
            SimulatedProviderPools(bad)
        assert secret not in str(excinfo.value)
    # Benign fixture labels containing credential words still work.
    pools = SimulatedProviderPools(["pool-1", "pool-2"])
    assert pools.summary(now=0)["pools"]["healthy"] == ["pool-1", "pool-2"]
    json.dumps(pools.summary(now=0)).encode("utf-8", "strict")


def test_malformed_containers_typed_refusal():
    for bad in (123, None, {"a": 1}, {"a"}, "abc", b"abc",
                (x for x in ["a"])):
        with pytest.raises(ValueError):
            SimulatedProviderPools(bad)
    with pytest.raises(ValueError):
        SimulatedProviderPools(["p%d" % i for i in range(257)])


def test_hostile_subclasses_refused_without_invoking_caller_code():
    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("caller text")

    class HostileList(list):
        def __iter__(self):
            raise RuntimeError("caller text")

    with pytest.raises(ValueError):
        SimulatedProviderPools([HostileStr("a")])
    with pytest.raises(ValueError):
        SimulatedProviderPools(HostileList(["a"]))
    pools = SimulatedProviderPools(["a"])
    with pytest.raises(KeyError):
        pools.signal(HostileStr("a"), "success", now=0)
    with pytest.raises(ValueError):
        pools.signal("a", HostileStr("success"), now=0)


def test_recovery_deadline_never_overflows_to_infinity():
    with pytest.raises(ValueError):
        SimulatedProviderPools(["a"], recovery_seconds=1e308)
    with pytest.raises(ValueError):
        SimulatedProviderPools(["a"], recovery_seconds=10**400)
    pools = SimulatedProviderPools(["a"], recovery_seconds=60)
    with pytest.raises(ValueError):
        pools.signal("a", "transient_failure", now=1e308)
    with pytest.raises(ValueError):
        pools.summary(now=-1e308)
    pools.signal("a", "transient_failure", now=0)
    assert pools.summary(now=61)["pools"]["healthy"] == ["a"]


def test_calls_cannot_be_forged_externally():
    pools = SimulatedProviderPools(["a", "b"])
    assert pools.route(now=0) == "a"
    snapshot = pools.calls
    snapshot["a"] = -5
    summary = pools.summary(now=0)
    summary["calls"]["a"] = -5
    assert pools.calls == {"a": 1, "b": 0}
    assert pools.summary(now=0)["calls"] == {"a": 1, "b": 0}
    with pytest.raises(AttributeError):
        pools.calls = {"a": -5, "b": 0}


def test_route_spreads_across_healthy_pools():
    pools = SimulatedProviderPools(["a", "b", "c"])
    assert [pools.route(now=0) for _ in range(6)] == [
        "a", "b", "c", "a", "b", "c"]
    pools.signal("b", "hard_exhaustion", now=0)
    assert [pools.route(now=0) for _ in range(4)] == ["a", "c", "a", "c"]
    assert pools.calls == {"a": 4, "b": 2, "c": 4}


def test_unknown_outcome_and_pool_never_echo_input():
    pools = SimulatedProviderPools(["a"])
    secret = "sk-" + "y" * 24
    with pytest.raises(ValueError) as excinfo:
        pools.signal("a", secret, now=0)
    assert secret not in str(excinfo.value)
    with pytest.raises(KeyError) as excinfo:
        pools.signal(secret, "success", now=0)
    assert secret not in str(excinfo.value)
    for bad in (" success", "SUCCESS", None, 123):
        with pytest.raises(ValueError):
            pools.signal("a", bad, now=0)


def test_now_and_recovery_exact_types():
    pools = SimulatedProviderPools(["a"])
    for bad in (True, "0", None, float("nan"), float("inf"), 10**400):
        with pytest.raises(ValueError):
            pools.route(now=bad)
    for bad in (True, "60", None, float("nan")):
        with pytest.raises(ValueError):
            SimulatedProviderPools(["a"], recovery_seconds=bad)


def test_m16_credential_pool_ids_refused():
    for name in ("secret-1", "auth-1", "key-1", "akia123", "aiza123", "sk-ab1", "secrets-1", "mysecret-1"):
        with pytest.raises(ValueError):
            SimulatedProviderPools([name])


def test_m16_compact_key_pool_id_refused():
    for bad in ("sshkey", "gpgkey", "licensekey", "productkey", "encryptionkey", "signingkey"):
        with pytest.raises(ValueError) as excinfo:
            SimulatedProviderPools([bad])
        assert bad not in str(excinfo.value)
