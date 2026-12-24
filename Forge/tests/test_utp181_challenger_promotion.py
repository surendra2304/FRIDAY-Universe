"""UTP-181: fast failure never becomes champion."""

from app.verification.challenger_promotion import Candidate, judge

CHAMPION = Candidate("champion", "artifact://champion", True, 10, 100.0)


def test_fast_empty_and_failed_never_promoted():
    empty = Candidate("fast-empty", None, True, 10, 999.0)
    assert judge(CHAMPION, empty, threshold=5)["promoted"] == "champion"
    failed = Candidate("fast-failed", "artifact://x", False, 10, 999.0)
    result = judge(CHAMPION, failed, threshold=5)
    assert result["promoted"] == "champion"
    assert result["reason"] == "challenger_not_usable"
    no_tests = Candidate("no-tests", "artifact://y", True, 0, 999.0)
    assert judge(CHAMPION, no_tests, threshold=5)["promoted"] == "champion"


def test_qualifying_threshold_tie_and_failed_champion():
    strong = Candidate("strong", "artifact://s", True, 10, 106.0)
    assert judge(CHAMPION, strong, threshold=5)["promoted"] == "strong"
    tied = Candidate("tied", "artifact://t", True, 10, 105.0)
    result = judge(CHAMPION, tied, threshold=5)
    assert result["promoted"] == "champion"
    assert result["reason"] == "exact_threshold_tie_incumbent"
    broken = Candidate("broken", None, False, 0, 100.0)
    assert judge(broken, strong, threshold=5)["promoted"] == "strong"
