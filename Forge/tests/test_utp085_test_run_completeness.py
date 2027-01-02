"""UTP-085 acceptance tests: missing/timed-out runs visibly incomplete.

Runnable under pytest or directly:
python3 Forge/tests/test_utp085_test_run_completeness.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from test_run_completeness import assess_test_run  # noqa: E402


def test_only_executed_nonempty_passing_suite_passes():
    r = assess_test_run(discovered=12, executed=12, passed=12)
    assert r["status"] == "PASS" and r["certifies"] is True
    assert r["counts"] == {
        "discovered": 12, "executed": 12, "passed": 12,
        "failed": 0, "skipped": 0,
    }


def test_empty_collection_is_incomplete_not_pass():
    r = assess_test_run(discovered=0, executed=0, passed=0, exit_code=0)
    assert r["status"] == "INCOMPLETE" and r["certifies"] is False
    assert r["reason"] == "empty_collection"
    r = assess_test_run(discovered=5, executed=0, passed=0, exit_code=0)
    assert r["status"] == "INCOMPLETE" and r["reason"] == "no_tests_executed"


def test_timeout_is_typed_and_never_certifies():
    r = assess_test_run(
        discovered=12, executed=3, passed=3,
        timed_out=True, timeout_reason="runner exceeded 60s budget",
    )
    assert r["status"] == "TIMEOUT" and r["certifies"] is False
    assert r["timeout_reason"] == "runner exceeded 60s budget"
    assert r["counts"]["discovered"] == 12 and r["counts"]["executed"] == 3
    r = assess_test_run(discovered=1, executed=1, passed=1, timed_out=True)
    assert r["status"] == "TIMEOUT" and r["timeout_reason"] == "runner_timeout"


def test_partial_or_ignored_suite_cannot_certify():
    r = assess_test_run(discovered=12, executed=10, passed=10)
    assert r["status"] == "INCOMPLETE" and r["reason"] == "partial_execution"
    r = assess_test_run(
        discovered=4, executed=4, passed=4,
        expected_suites=["unit", "integration"], reported_suites=["unit"],
    )
    assert r["status"] == "INCOMPLETE" and r["reason"] == "suite_ignored"
    assert r["missing_suites"] == ["integration"]
    r = assess_test_run(discovered=4, executed=4, passed=3, skipped=1)
    assert r["status"] == "INCOMPLETE" and r["reason"] == "skipped_tests"


def test_failures_and_nonzero_exit_fail():
    r = assess_test_run(discovered=4, executed=4, passed=3, failed=1)
    assert r["status"] == "FAIL" and r["certifies"] is False
    r = assess_test_run(discovered=4, executed=4, passed=4, exit_code=2)
    assert r["status"] == "FAIL" and r["reason"] == "nonzero_exit_code"


def test_hostile_counts_fail_closed_without_crash():
    for bad in ("12", 12.0, True, None, -1, [12], float("nan")):
        r = assess_test_run(discovered=bad, executed=1, passed=1)
        assert r["status"] == "INCOMPLETE" and r["certifies"] is False
    r = assess_test_run(discovered=2, executed=5, passed=5)
    assert r["reason"] == "inconsistent_counts" and r["certifies"] is False
    r = assess_test_run(discovered=1, executed=1, passed=1, timed_out="yes")
    assert r["status"] == "INCOMPLETE" and r["certifies"] is False



def test_one_sided_or_empty_suite_lists_cannot_certify():
    base = dict(discovered=4, executed=4, passed=4)
    for kw in (
        dict(expected_suites=["unit"]),
        dict(reported_suites=["unit"]),
        dict(expected_suites=[], reported_suites=[]),
        dict(expected_suites=["unit"], reported_suites=[]),
        dict(expected_suites=[], reported_suites=["unit"]),
    ):
        r = assess_test_run(**base, **kw)
        assert r["status"] == "INCOMPLETE" and r["certifies"] is False
        assert r["reason"] == "suite_lists_incomplete"
    r = assess_test_run(**base, expected_suites=["unit"],
                        reported_suites=["unit"])
    assert r["status"] == "PASS" and r["certifies"] is True


def test_timeout_reason_screened_and_bounded_without_echo():
    for bad in (
        "session expired", "cookie rejected", "private key missing",
        "recovery phrase", "signing failed", "master switch",
        "mnemonic check", "seedphrase", "passphrase", "otp", "pin",
        "secretvalue", "token-1", "s3cr3t", "admin:hunter2",
        "https://user:pass@example.invalid", "x" * 5000,
    ):
        r = assess_test_run(discovered=4, executed=1, passed=1,
                            timed_out=True, timeout_reason=bad)
        assert r["status"] == "TIMEOUT" and r["certifies"] is False
        assert r["timeout_reason"] == "runner_timeout", bad
    for good in ("runner exceeded 60s budget", "secretary suite slow",
                 "tokenizer monkey keyboard author task passport"):
        r = assess_test_run(discovered=4, executed=1, passed=1,
                            timed_out=True, timeout_reason=good)
        assert r["timeout_reason"] == good


def test_hostile_values_not_echoed():
    r = assess_test_run(discovered="secretvalue", executed=[1], passed=None,
                        exit_code="tokenvalue")
    assert r["status"] == "INCOMPLETE" and r["certifies"] is False
    assert r["counts"] == {"discovered": None, "executed": None,
                           "passed": None, "failed": 0, "skipped": 0}
    assert r["exit_code"] is None
    assert "secretvalue" not in repr(r) and "tokenvalue" not in repr(r)
    r = assess_test_run(discovered=4, executed=4, passed=4,
                        expected_suites=["secretvalue"],
                        reported_suites=["unit"])
    assert r["status"] == "INCOMPLETE" and "secretvalue" not in repr(r)


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)}/{len(tests)} passed")
