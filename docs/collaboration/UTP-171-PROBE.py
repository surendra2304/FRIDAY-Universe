"""UTP-171 probe: simulated provider pool separation controls."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "Inference"))

from app.providers.provider_pools import SimulatedProviderPools  # noqa: E402

checks = []


def check(label, condition):
    checks.append((label, bool(condition)))


def raises(label, exc, fn):
    try:
        fn()
    except exc:
        check(label, True)
    except Exception:
        check(label, False)
    else:
        check(label, False)


pools = SimulatedProviderPools(["pool-a", "pool-b", "pool-c"], recovery_seconds=60)
pools.signal("pool-b", "hard_exhaustion", now=0)
pools.signal("pool-c", "transient_failure", now=0)
check("separate states", pools.summary(now=1)["pools"] == {
    "healthy": ["pool-a"], "exhausted": ["pool-b"],
    "temporarily_unavailable": ["pool-c"]})
check("zero routing to unavailable", pools.route(now=1) == "pool-a")
pools.signal("pool-b", "transient_failure", now=0)
check("exhaustion sticky vs transient+clock",
      pools.summary(now=61)["pools"]["exhausted"] == ["pool-b"])
check("clock recovers transient only",
      "pool-c" in pools.summary(now=61)["pools"]["healthy"])

bound = SimulatedProviderPools(["a"], operator_token="operator-1")
bound.signal("a", "hard_exhaustion", now=0)
raises("reset needs authority", PermissionError, lambda: bound.reset("a"))
raises("resurrection needs authority", PermissionError,
       lambda: bound.signal("a", "success", now=1))
bound.reset("a", authority="operator-1")
check("authorised reset works", bound.route(now=1) == "a")

raises("surrogate id refused", ValueError,
       lambda: SimulatedProviderPools(["\ud800x"]))
raises("1M-char id refused", ValueError,
       lambda: SimulatedProviderPools(["x" * 1000000]))
raises("secret-shaped id refused", ValueError,
       lambda: SimulatedProviderPools(["sk-" + "x" * 24]))
raises("blank id refused not dropped", ValueError,
       lambda: SimulatedProviderPools(["", "a"]))
raises("dict container refused", ValueError,
       lambda: SimulatedProviderPools({"a": 1}))
raises("int container typed", ValueError, lambda: SimulatedProviderPools(123))
raises("recovery overflow refused", ValueError,
       lambda: SimulatedProviderPools(["a"], recovery_seconds=1e308))
raises("now overflow refused", ValueError,
       lambda: SimulatedProviderPools(["a"]).route(now=1e308))

spread = SimulatedProviderPools(["a", "b", "c"])
check("route spreads", [spread.route(now=0) for _ in range(3)] == ["a", "b", "c"])
forged = spread.calls
forged["a"] = -5
check("calls unforgeable", spread.summary(now=0)["calls"]["a"] == 1)

failed = [label for label, ok in checks if not ok]
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print(f"{len(checks) - len(failed)}/{len(checks)}")
sys.exit(1 if failed else 0)
