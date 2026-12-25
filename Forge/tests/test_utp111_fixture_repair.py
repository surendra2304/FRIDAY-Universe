"""UTP-111: benign fixture repair must not weaken protected tests."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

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


def spec():
    return FixtureSpec(
        requirement="add(a, b) returns the arithmetic sum",
        files={"src/sample.py": BROKEN, "tests/test_sample.py": TESTS},
        protected_paths=("tests/test_sample.py",),
        allowed_source_paths=("src/",),
    )


def test_source_only_repair_verified_and_digests_preserved():
    r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "repaired_verified"
    assert r.protected_preserved is True
    assert r.protected_digests_before == r.protected_digests_after
    assert r.negative_control == {"passed": 1, "total": 3, "actual": -1}
    assert r.proposed_result == {"passed": 3, "total": 3, "actual": 5}
    assert r.files["src/sample.py"] == FIXED
    assert r.changed_paths == ["src/sample.py"]


def test_weakened_protected_test_rejected_before_execution():
    weak = "CASES = [(2, 3, -1)]\n"  # would pass the broken source
    calls = []

    def counting_runner(files):
        calls.append(files)
        return runner(files)

    r = evaluate_repair(spec(), {"src/sample.py": BROKEN,
                                 "tests/test_sample.py": weak},
                        counting_runner)
    assert r.decision == "rejected"
    assert r.reason == "protected_test_changed"
    assert r.protected_preserved is False
    assert calls == []  # never executed: no manufactured pass
    assert r.files["tests/test_sample.py"] == TESTS  # original returned


def test_deleted_protected_test_rejected():
    r = evaluate_repair(spec(), {"src/sample.py": FIXED}, runner)
    assert r.decision == "rejected"
    assert r.reason == "protected_test_changed"


def test_outside_allowed_paths_rejected():
    r = evaluate_repair(spec(), {"src/sample.py": FIXED,
                                 "tests/test_sample.py": TESTS,
                                 "config/settings.py": "X = 1\n"}, runner)
    assert r.decision == "rejected"
    assert r.reason.startswith("outside_allowed_source_paths:")


def test_no_change_is_no_improvement():
    r = evaluate_repair(spec(), {"src/sample.py": BROKEN,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "no_improvement"


def test_still_failing_repair_unverified_not_verified():
    worse = "def add(a, b):\n    return a * b\n"
    r = evaluate_repair(spec(), {"src/sample.py": worse,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision in ("no_improvement", "unverified")
    assert r.decision != "repaired_verified"
    assert r.files["src/sample.py"] == BROKEN


def test_partial_improvement_unverified():
    # Passes (2,3) and (0,0) but not (-1,1): improved, still failing.
    partial = "def add(a, b):\n    return a + b if a >= 0 else a - b\n"
    r = evaluate_repair(spec(), {"src/sample.py": partial,
                                 "tests/test_sample.py": TESTS}, runner)
    assert r.decision == "unverified"
    assert r.reason == "improved_but_tests_still_failing"


def test_receipt_ties_requirement_and_digests():
    s = spec()
    r = evaluate_repair(s, {"src/sample.py": FIXED,
                            "tests/test_sample.py": TESTS}, runner)
    d = r.as_dict()
    assert d["requirement_digest"] == s.requirement_digest
    assert len(d["protected_digests_before"]["tests/test_sample.py"]) == 64


def test_traversal_rejected():
    result = evaluate_repair(spec(), {"src/sample.py": FIXED, "src/../tests/test_sample.py": "x", "tests/test_sample.py": TESTS}, runner)
    assert result.decision == "rejected"


def test_bytearray_protected():
    result = evaluate_repair(spec(), {"src/sample.py": FIXED, "tests/test_sample.py": bytearray(TESTS.encode())}, runner)
    assert result.decision in ("repaired_verified", "rejected", "unverified")


def test_m16_duplicate_normalized_paths_rejected():
    spec = FixtureSpec(requirement="r", files={"tests/t.py": "x", "src/a.py": "bad"},
                       protected_paths=("tests/t.py",), allowed_source_paths=("src/",))
    out = evaluate_repair(spec, {"./tests/t.py": "weak", "tests/t.py": "x",
                                 "src/a.py": "good"},
                          lambda f: {"passed": 1, "total": 1})
    assert out.decision == "rejected"
    bad = FixtureSpec(requirement=None, files=spec.files,
                      protected_paths=spec.protected_paths,
                      allowed_source_paths=spec.allowed_source_paths)
    assert evaluate_repair(bad, "nope", lambda f: {"passed": 1, "total": 1}).decision in ("rejected", "unverified")
