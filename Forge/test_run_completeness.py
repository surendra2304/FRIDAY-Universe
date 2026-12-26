"""UTP-085: missing or timed-out test runs are visibly incomplete.

Only an actually executed, nonempty, fully passing suite may report PASS
(and certify). Empty collection is INCOMPLETE, a timed-out run is a typed
TIMEOUT, and a zero-test exit code or a partially ignored suite can never
certify a task. Counts are recorded exactly as observed; hostile or
malformed counts fail closed as INCOMPLETE instead of crashing or passing.
"""

from __future__ import annotations


def _exact_int(value) -> bool:
    return type(value) is int


def assess_test_run(
    *,
    discovered,
    executed,
    passed,
    failed=0,
    skipped=0,
    exit_code=0,
    timed_out=False,
    timeout_reason=None,
    expected_suites=None,
    reported_suites=None,
) -> dict:
    counts = {
        "discovered": discovered,
        "executed": executed,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
    }
    result = {
        "status": "INCOMPLETE",
        "certifies": False,
        "reason": "invalid_counts",
        "counts": counts,
        "exit_code": exit_code,
        "timeout_reason": None,
    }
    if not all(_exact_int(v) and v >= 0 for v in counts.values()):
        return result
    if not _exact_int(exit_code) or type(timed_out) is not bool:
        return result
    if executed > discovered or passed > executed or failed > executed:
        result["reason"] = "inconsistent_counts"
        return result
    if passed + failed + skipped > executed:
        result["reason"] = "inconsistent_counts"
        return result
    for suites in (expected_suites, reported_suites):
        if suites is not None and not (
            type(suites) in (list, tuple)
            and all(type(s) is str and s.strip() for s in suites)
        ):
            result["reason"] = "invalid_suites"
            return result

    if timed_out:
        result.update(
            status="TIMEOUT",
            reason="runner_timeout",
            timeout_reason=(
                timeout_reason
                if type(timeout_reason) is str and timeout_reason.strip()
                else "runner_timeout"
            ),
        )
        return result
    if discovered == 0:
        result["reason"] = "empty_collection"
        return result
    if executed == 0:
        result["reason"] = "no_tests_executed"
        return result
    if expected_suites is not None and reported_suites is not None:
        missing = sorted(set(expected_suites) - set(reported_suites))
        if missing:
            result["reason"] = "suite_ignored"
            result["missing_suites"] = missing
            return result
    if executed < discovered:
        result["reason"] = "partial_execution"
        return result
    if skipped:
        result["reason"] = "skipped_tests"
        return result
    if failed or passed < executed:
        result.update(status="FAIL", reason="test_failures")
        return result
    if exit_code != 0:
        result.update(status="FAIL", reason="nonzero_exit_code")
        return result
    result.update(status="PASS", certifies=True, reason="all_executed_passed")
    return result
