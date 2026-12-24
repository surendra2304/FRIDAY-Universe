"""UTP-272 probe: specificity check. Run from Inference/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.providers.specificity_check import classify
except ImportError:
    classify = None

check("specificity API exists", classify is not None)
if classify:
    specific = classify("write code for the status page")
    ambiguous = classify("status memory")
    print(specific)
    print(ambiguous)
    check("specific wins overlap", specific["category"] == "build")
    check("ambiguous clarifies", ambiguous["status"]
          == "clarification_needed" and ambiguous["dispatched"] is False)
    check("repeatable", classify("show fleet status")
          == classify("show fleet status"))

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
