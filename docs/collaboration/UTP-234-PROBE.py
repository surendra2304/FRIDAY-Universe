"""UTP-234 probe: fixture identity pre-dispatch. Run from Memora/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from memora_upgrade.fixture_identity import FixtureMemoryDispatcher
except ImportError:
    FixtureMemoryDispatcher = None

check("fixture identity API exists", FixtureMemoryDispatcher is not None)
if FixtureMemoryDispatcher:
    approved = {"service_name": "fixture-memora",
                "identity_label": "dummy-identity-a",
                "binding_version": "v1"}
    dispatcher = FixtureMemoryDispatcher(approved)
    ok = dispatcher.dispatch(
        presented_binding=dict(approved),
        memory_key="fixture-key", memory_value="fixture-value")
    missing = dispatcher.dispatch(
        presented_binding={"service_name": "fixture-memora"},
        memory_key="k2", memory_value="v2")
    mismatched = dispatcher.dispatch(
        presented_binding={**approved, "binding_version": "v2"},
        memory_key="k3", memory_value="v3")
    print(ok)
    print(missing, mismatched)
    check("accepted dummy binding typed receipt", ok["dispatched"] is True
          and ok["receipt"]["identity_label"] == "dummy-identity-a")
    check("missing binding denied and named",
          missing["reason"] == "missing_binding:identity_label")
    check("mismatched binding denied, redacted, memory unchanged",
          mismatched["reason"] == "mismatched_binding:binding_version"
          and dispatcher.memory == {"fixture-key": "fixture-value"})

    # Muse 002 fix regressions (claim 8086017215).
    class Hostile(str):
        def strip(self, *args):
            raise RuntimeError("caller-text-xyz")
    hostile = dispatcher.dispatch(
        presented_binding={**approved,
                           "identity_label": Hostile("dummy-identity-a")},
        memory_key="k4", memory_value="v4")
    check("hostile strip subclass denied typed, no echo",
          hostile["reason"] == "mismatched_binding:identity_label"
          and "caller-text-xyz" not in str(hostile))
    try:
        FixtureMemoryDispatcher({**approved, "identity_label": "sec ret"})
        split_ok = False
    except ValueError:
        split_ok = True
    check("split secret label refused", split_ok)
    value = ["a"]
    dispatcher.dispatch(presented_binding=dict(approved),
                        memory_key="alias", memory_value=value)
    value.append("MUTATED")
    check("memory value copied, not aliased",
          dispatcher.memory["alias"] == ["a"])
    extra = dispatcher.dispatch(
        presented_binding={**approved, "admin": True},
        memory_key="k5", memory_value="v5")
    check("extra presented field refused whole",
          extra["reason"] == "unexpected_binding_fields")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
