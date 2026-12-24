"""UTP-275 probe: decision score guard. Run from Cortex/."""
import math
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from cortex.decision.score_guard import DecisionMatrix
except ImportError:
    DecisionMatrix = None

check("decision score API exists", DecisionMatrix is not None)
if DecisionMatrix:
    matrix = DecisionMatrix(choices=["fixture-a", "fixture-b"],
                            criteria=["quality"])
    matrix.set_score(choice="fixture-a", criterion="quality", value=8)
    matrix.set_score(choice="fixture-b", criterion="quality", value=5)
    malformed = matrix.set_score(choice="fixture-a",
                                 criterion="quality", value="8")
    non_finite = matrix.set_score(choice="fixture-a",
                                  criterion="quality", value=math.inf)
    print(matrix.recommend(), malformed, non_finite)
    check("finite matrix recommends",
          matrix.recommend()["choice"] == "fixture-a")
    check("malformed/non-finite refused, value unchanged",
          malformed["accepted"] is False
          and non_finite["accepted"] is False
          and matrix.get_score("fixture-a", "quality") == 8.0)
    check("missing remains missing",
          DecisionMatrix(choices=["fixture-a"],
                         criteria=["quality"]).recommend()["status"]
          == "incomplete")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
