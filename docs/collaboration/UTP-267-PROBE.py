"""UTP-267 probe: disposable test state. Run from Forge/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.selfrepair.disposable_test_state import revise_verdict
except ImportError:
    revise_verdict = None

check("disposable test state API exists", revise_verdict is not None)
if revise_verdict:
    clean = {"disposable": True, "isolated": True,
             "inherited_status": None}
    prior = [{"head": "old-head", "result": "failed",
              "receipt": "receipt-old"}]
    ok = revise_verdict(current_head="new-head",
                        current_inputs=["fixture-input"], store=clean,
                        fresh_result="passed", prior_receipts=prior)
    stale = revise_verdict(
        current_head="new-head", current_inputs=["fixture-input"],
        store={**clean, "inherited_status": "passed"},
        fresh_result="passed", prior_receipts=prior)
    print(ok)
    print(stale)
    check("fresh disposable run accepted", ok["accepted"] is True
          and ok["verdict"] == "passed")
    check("inherited green refused", stale["accepted"] is False
          and stale["reason"] == "inherited_stale_status")
    check("prior receipts attributable",
          ok["prior_receipts"][0]["head"] == "old-head")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
