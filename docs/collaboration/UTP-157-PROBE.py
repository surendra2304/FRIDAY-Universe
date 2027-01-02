"""UTP-157 probe: decision sensitivity. Run from Cortex/."""
import sys

sys.path.insert(0, ".")
from app.decision_sensitivity import measure_sensitivity

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


single = measure_sensitivity({"a": {"c1": 7.0}, "b": {"c1": 3.0}}, {"c1": 2.0})
check("single criterion normalized unchanged",
      all(s["scores"] == {"a": 7.0, "b": 3.0} for s in single["scenarios"]))
stable = measure_sensitivity(
    {"a": {"c1": 10.0, "c2": 10.0}, "b": {"c1": 0.0, "c2": 0.0}},
    {"c1": 0.6, "c2": 0.4})
check("stable fixture no winner change",
      all(not s["winner_changed"] for s in stable["scenarios"]))
flip = measure_sensitivity(
    {"a": {"c1": 10.0, "c2": 0.0}, "b": {"c1": 0.0, "c2": 9.0}},
    {"c1": 0.6, "c2": 0.4})
by_name = {s["scenario"]: s for s in flip["scenarios"]}
print(flip)
check("flip: decrease changes winner, increase does not",
      by_name["c1_decrease"]["winner_changed"] is True
      and by_name["c1_increase"]["winner_changed"] is False)
check("largest original-winner shift quantified",
      abs(flip["largest_original_winner_shift"] - abs(30 / 7 - 6.0)) < 1e-9)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
