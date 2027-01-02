"""UTP-213 probe: contract version across fallback. Run from Inference/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


try:
    from app.providers.contract_version_routing import (
        Contract, FakeProvider, route_with_contract)
except ImportError:
    route_with_contract = None

check("contract routing API exists", route_with_contract is not None)
if route_with_contract:
    v2 = Contract("answer-contract:v2", "answer-contract",
                  ["answer", "citations"])
    cache = {}
    receipt = route_with_contract(
        "synthetic request", contract=v2,
        providers=[FakeProvider("fixture-primary", down=True),
                   FakeProvider("fixture-fallback", {"answer": "v1"})],
        cache=cache)
    print(receipt)
    check("v1-only fallback is typed mismatch, not cached",
          receipt["status"] == "contract_mismatch"
          and receipt["complete"] is False and cache == {})
    receipt = route_with_contract(
        "synthetic request", contract=v2,
        providers=[FakeProvider("fixture-primary", down=True),
                   FakeProvider("fixture-fallback",
                                {"answer": "v2", "citations": "src"})],
        cache=cache)
    print(receipt)
    check("exact v2 completes, provider named, cache identity matches",
          receipt["complete"] is True
          and receipt["provider"] == "fixture-fallback"
          and cache["answer-contract:v2"]["contract_id"]
          == "answer-contract:v2")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
