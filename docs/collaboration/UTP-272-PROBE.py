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
    check("credential-shaped refused, never echoed",
          classify("fleet status sk-abc123xyz")["status"]
          == "clarification_needed"
          and classify("fleet status sec ret abc")["status"]
          == "clarification_needed")
    check("fullwidth benign classifies",
          classify("\uff46\uff4c\uff45\uff45\uff54 "
                   "\uff53\uff54\uff41\uff54\uff55\uff53")["category"]
          == "fleet_status")
    check("negation does not score",
          classify("dont build the parser")["status"]
          == "clarification_needed"
          and classify("fleet status not memory")["category"]
          == "fleet_status")
    check("word boundaries",
          classify("codebase memorystuff")["status"]
          == "clarification_needed")
    check("hostile/non-str typed clarification",
          classify(b"fleet status")["status"] == "clarification_needed"
          and classify(None)["status"] == "clarification_needed")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
