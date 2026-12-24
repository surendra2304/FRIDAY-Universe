"""UTP-222 probe. Run from IntelX/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name)
try:
    from intelx.agents.transformation_trace import (
        trace_transformation, verify_digest)
except ImportError:
    trace_transformation = None
check("transformation trace API exists", trace_transformation is not None)
if trace_transformation:
    steps = [{"name": "parse", "input_type": "text",
              "output_type": "record", "output": {"a": 1}}]
    r = trace_transformation(steps)
    check("variants typed + digest verifies",
          r["status"] == "complete" and verify_digest(r))
    r = trace_transformation([{**steps[0], "output_type": None}])
    check("incomplete = no guess",
          r["status"] == "incomplete" and r["result"] is None)
    r = trace_transformation([{**steps[0], "available": False}])
    check("unavailable = no guess",
          r["status"] == "unavailable" and r["result"] is None)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
