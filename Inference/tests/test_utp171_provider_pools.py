"""UTP-171: separate simulated provider pool states."""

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
    from app.providers.provider_pools import SimulatedProviderPools
    assert SimulatedProviderPools("abc").summary(now=0)["pools"]["healthy"]==[]


def test_m16_ci_trigger():
    from app.providers.provider_pools import SimulatedProviderPools
    assert SimulatedProviderPools(["a"]).route(now=0)=="a"


def test_m16_pool_id_and_recovery_validation():
    import pytest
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


def test_m16_unavailable_never_routed():
    pools = SimulatedProviderPools(["a"], recovery_seconds=60)
    pools.signal("a", "transient_failure", now=0)
    assert pools.route(now=1) is None
