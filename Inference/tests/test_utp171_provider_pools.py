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


def test_tp7_credential_shadow_sticky_bounds_residual():
    import pytest
    bad = ["secret-1", "token-1", "session-1", "cookie-1", "jwt-1",
           "vault-1", "keystore-1", "mfa-1", "totp-1", "2fa-1",
           "xotp", "otpabc", "certificate-1", "login-1",
           "admin:hunter2", "https://user:pass123@host/x",
           "s3cret-1", "\u0301\u0302", "a\u200bb", "x\ud800",
           "y" * 129]
    for name in bad:
        with pytest.raises(ValueError) as exc:
            SimulatedProviderPools([name])
        assert name not in str(exc.value), name
    for good in ("monkey-1", "keyboard-1", "author-1", "secretary-1",
                 "task-1", "shipping-1", "seedling-1", "pool-a"):
        assert SimulatedProviderPools([good]).route(now=0) == good
    # Typed entry refusal: empty/non-str/dict/generator/hostile.
    for entries in ([""], ["a", None], ["a", 7], {"a": 1},
                    (x for x in ["a"])):
        with pytest.raises(ValueError):
            SimulatedProviderPools(entries)
    with pytest.raises(ValueError):
        SimulatedProviderPools([f"p{i}" for i in range(1025)])
    # Shadows canonicalise to one pool.
    pools = SimulatedProviderPools(["Pool-A", "pool_a", "p\u00f3ol-a"])
    assert pools.summary(now=0)["pools"]["healthy"] == ["Pool-A"]
    pools.signal("POOL.A", "transient_failure", now=0)
    assert pools.route(now=1) is None
    pools.reset("pool-a")
    assert pools.route(now=1) == "Pool-A"
    # Exhaustion sticky until reset; no downgrade/auto-recovery.
    pools.signal("pool-a", "hard_exhaustion", now=2)
    pools.signal("pool-a", "transient_failure", now=2)
    pools.signal("pool-a", "success", now=2)
    assert pools.summary(now=1000)["pools"]["exhausted"] == ["Pool-A"]
    assert pools.route(now=1000) is None
    pools.reset("pool-a")
    assert pools.route(now=1000) == "Pool-A"
    # Unknown/credential signal ids never echoed; hostile outcome typed.
    for name in bad:
        with pytest.raises(KeyError) as exc:
            pools.signal(name, "success", now=0)
        assert name not in str(exc.value), name
    class HostileStr(str):
        def __eq__(self, other):
            raise KeyboardInterrupt("secret-text")
        __hash__ = str.__hash__
    with pytest.raises(ValueError):
        pools.signal("pool-a", HostileStr("success"), now=0)
    # Calls encapsulated: mutating the copy cannot forge summary.
    forged = pools.calls
    forged["Pool-A"] = 999
    assert pools.summary(now=1000)["calls"]["Pool-A"] != 999
