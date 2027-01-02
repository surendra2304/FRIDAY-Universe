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

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
