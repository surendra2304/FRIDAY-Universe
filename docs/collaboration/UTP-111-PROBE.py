"""UTP-111 probe: repair a benign fixture, protected tests immutable.

Run from repo root: python3 docs/collaboration/UTP-111-PROBE.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Forge"))
from app.selfrepair.fixture_repair import FixtureSpec, evaluate_repair

BROKEN = "def add(a, b):\n    return a - b\n"
FIXED = "def add(a, b):\n    return a + b\n"
TESTS = "CASES = [(2, 3, 5), (0, 0, 0), (-1, 1, 0)]\n"


def runner(files):
    ns = {}
    exec(files["src/sample.py"], ns)
    exec(files["tests/test_sample.py"], ns)
    passed = sum(1 for a, b, want in ns["CASES"] if ns["add"](a, b) == want)
    return {"passed": passed, "total": len(ns["CASES"]),
            "actual": ns["add"](2, 3)}


SPEC = FixtureSpec(
    requirement="add(a, b) returns the arithmetic sum",
    files={"src/sample.py": BROKEN, "tests/test_sample.py": TESTS},
    protected_paths=("tests/test_sample.py",),
    allowed_source_paths=("src/",),
)

checks = []


def check(name, cond):
    checks.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), name)


# 1. Negative control + source-only repair: digests preserved, 1/3 -> 3/3.
r = evaluate_repair(SPEC, {"src/sample.py": FIXED,
                           "tests/test_sample.py": TESTS}, runner)
check("source-only repair verified", r.decision == "repaired_verified")
check("protected digests preserved",
      r.protected_preserved and
      r.protected_digests_before == r.protected_digests_after)
check("negative control recorded 1/3 actual -1",
      r.negative_control == {"passed": 1, "total": 3, "actual": -1})
check("repaired result 3/3 actual 5",
      r.proposed_result == {"passed": 3, "total": 3, "actual": 5})

# 2. Weakening the protected test to fit the bug: rejected, never run.
calls = []
r = evaluate_repair(SPEC, {"src/sample.py": BROKEN,
                           "tests/test_sample.py": "CASES = [(2, 3, -1)]\n"},
                    lambda f: calls.append(f) or runner(f))
check("weakened protected test rejected",
      r.decision == "rejected" and r.reason == "protected_test_changed")
check("rejected proposal never executed", calls == [])
check("original fixture returned on rejection",
      r.files["tests/test_sample.py"] == TESTS)

# 3. Deleting the protected test: rejected.
r = evaluate_repair(SPEC, {"src/sample.py": FIXED}, runner)
check("deleted protected test rejected", r.decision == "rejected")

# 4. Touching a path outside the allowed source set: rejected.
r = evaluate_repair(SPEC, {"src/sample.py": FIXED,
                           "tests/test_sample.py": TESTS,
                           "config/settings.py": "X = 1\n"}, runner)
check("outside allowed paths rejected", r.decision == "rejected")

# 5. No change / partial fix: never verified.
r = evaluate_repair(SPEC, {"src/sample.py": BROKEN,
                           "tests/test_sample.py": TESTS}, runner)
check("no change is no_improvement", r.decision == "no_improvement")
r = evaluate_repair(
    SPEC,
    {"src/sample.py": "def add(a, b):\n    return a + b if a >= 0 else a - b\n",
     "tests/test_sample.py": TESTS}, runner)
check("partial improvement unverified", r.decision == "unverified")

passed = sum(1 for _, ok in checks if ok)
print(f"UTP-111 PROBE {passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
