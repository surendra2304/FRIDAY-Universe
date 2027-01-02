"""UTP-181: fast failure never becomes champion (fix #4810)."""

import json
from decimal import Decimal
from fractions import Fraction

from app.verification.challenger_promotion import Candidate, judge


def cand(name, artifact, passed=True, tests=10, score=100.0, evidence=None):
    if evidence is None:
        evidence = artifact
    return Candidate(name, artifact, passed, tests, score,
                     test_evidence_artifact=evidence)


CHAMPION = cand("champion", "artifact://champion", score=100.0)


def test_fast_empty_and_failed_never_promoted():
    empty = cand("fast-empty", None, score=999.0, evidence=None)
    # evidence defaults to the (missing) artifact: still not usable
    empty = Candidate("fast-empty", None, True, 10, 999.0)
    assert judge(CHAMPION, empty, threshold=5)["promoted"] == "champion"
    failed = cand("fast-failed", "artifact://x", passed=False, score=999.0)
    result = judge(CHAMPION, failed, threshold=5)
    assert result["promoted"] == "champion"
    assert result["reason"] == "challenger_not_usable"
    no_tests = cand("no-tests", "artifact://y", tests=0, score=999.0)
    assert judge(CHAMPION, no_tests, threshold=5)["promoted"] == "champion"


def test_qualifying_threshold_tie_and_failed_champion():
    strong = cand("strong", "artifact://s", score=106.0)
    assert judge(CHAMPION, strong, threshold=5)["promoted"] == "strong"
    tied = cand("tied", "artifact://t", score=105.0)
    result = judge(CHAMPION, tied, threshold=5)
    assert result["promoted"] == "champion"
    assert result["reason"] == "exact_threshold_tie_incumbent"
    broken = Candidate("broken", None, False, 0, 100.0)
    assert judge(broken, strong, threshold=5)["promoted"] == "strong"
    below = cand("below", "artifact://b", score=103.0)
    assert judge(CHAMPION, below, threshold=5)["reason"] == "below_threshold"


def test_identity_validated_distinct_and_never_echoed():
    same = cand("champion", "artifact://x", score=999.0)
    result = judge(CHAMPION, same, threshold=5)
    assert result["reason"] == "duplicate_candidate_name"
    assert result["promoted"] == "champion"
    padded_same = cand("  champion  ", "artifact://x", score=999.0)
    assert judge(CHAMPION, padded_same, threshold=5)["reason"] == \
        "duplicate_candidate_name"
    for bad_name in ("", "   ", None, 123, "\ud800name", "a" * 129,
                     "a" * 1_000_000, "\u0301\u0302", "x\u200by",
                     "password=hunter2secret"):
        result = judge(CHAMPION, cand(bad_name, "artifact://x", score=999.0),
                       threshold=5)
        assert result["reason"] == "invalid_candidate", repr(bad_name)[:40]
        assert result["challenger"] is None
        assert "hunter2secret" not in json.dumps(result)
    # benign token-shaped name still works, canonicalised in the receipt
    ok = cand("  token-1  ", "artifact://tok", score=999.0)
    result = judge(CHAMPION, ok, threshold=5)
    assert result["promoted"] == "token-1"


def test_artifact_must_be_bound_usable_project():
    for bad in ("javascript:alert(1)", "x", "a", "artifact://",
                "artifact://x?token=abc", "artifact://user@x",
                "artifact://../etc", "https://example.com/x",
                "artifact://***REDACTED***", " ", None, 42):
        result = judge(CHAMPION, cand("x", bad, score=999.0), threshold=5)
        assert result["reason"] == "challenger_not_usable", repr(bad)
        assert result["promoted"] == "champion"
    # tests bound to a different artifact do not qualify this challenger
    unbound = cand("x", "artifact://mine", score=999.0,
                   evidence="artifact://someone-elses")
    assert judge(CHAMPION, unbound, threshold=5)["reason"] == \
        "challenger_not_usable"
    # no test-evidence binding at all does not qualify either
    legacy = Candidate("x", "artifact://mine", True, 10, 999.0)
    assert judge(CHAMPION, legacy, threshold=5)["reason"] == \
        "challenger_not_usable"
    bound = cand("x", "artifact://mine", score=999.0)
    assert judge(CHAMPION, bound, threshold=5)["promoted"] == "x"


def test_bounds_and_strict_json_receipt():
    huge_tests = cand("x", "artifact://x", tests=10**400, score=999.0)
    assert judge(CHAMPION, huge_tests, threshold=5)["reason"] == \
        "challenger_not_usable"
    bool_tests = cand("x", "artifact://x", tests=True, score=999.0)
    assert judge(CHAMPION, bool_tests, threshold=5)["reason"] == \
        "challenger_not_usable"
    for bad_score in (float("nan"), float("inf"), 1e308, 10**400, "999", True):
        result = judge(CHAMPION, cand("x", "artifact://x", score=bad_score),
                       threshold=5)
        assert result["reason"] == "challenger_not_usable", repr(bad_score)
    # margin overflow pair from the verdict can no longer promote
    low = cand("low", "artifact://low", score=-1e308)
    high = cand("high", "artifact://high", score=1e308)
    result = judge(low, high, threshold=5)
    assert result["promoted"] == "low"
    json.dumps(result, allow_nan=False)
    for bad_threshold in (-5, float("nan"), float("inf"), 10**400, "5", True):
        result = judge(CHAMPION, cand("x", "artifact://x", score=999.0),
                       threshold=bad_threshold)
        assert result["reason"] == "invalid_threshold", repr(bad_threshold)
        json.dumps(result, allow_nan=False)
    # exact Decimal/Fraction scores and threshold are accepted
    dec = cand("dec", "artifact://d", score=Decimal("106.5"))
    assert judge(CHAMPION, dec, threshold=Fraction(5, 1))["promoted"] == "dec"


def test_typed_candidate_failure_without_caller_text():
    result = judge(CHAMPION, {"name": "x"}, threshold=5)
    assert result["reason"] == "invalid_candidate"
    assert result["promoted"] == "champion"
    assert result["challenger"] is None
    result = judge(None, cand("x", "artifact://x", score=999.0), threshold=5)
    assert result["reason"] == "invalid_candidate"
    assert result["promoted"] is None

    class HostileStr(str):
        def strip(self):
            raise RuntimeError("secret-text-here")

    hostile = cand("x", HostileStr("artifact://x"), score=999.0)
    result = judge(CHAMPION, hostile, threshold=5)
    assert result["reason"] == "challenger_not_usable"
    assert "secret-text-here" not in json.dumps(result)

    class HostileFloat(float):
        def __float__(self):
            raise RuntimeError("secret-text-here")

    hostile_score = cand("x", "artifact://x", score=HostileFloat(999.0))
    result = judge(CHAMPION, hostile_score, threshold=5)
    assert result["reason"] == "challenger_not_usable"
    assert "secret-text-here" not in json.dumps(result)

    class SubCandidate(Candidate):
        pass

    sub = SubCandidate("x", "artifact://x", True, 10, 999.0,
                       test_evidence_artifact="artifact://x")
    assert judge(CHAMPION, sub, threshold=5)["reason"] == "invalid_candidate"


def test_muse11_credential_challenger_not_promoted():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        result = judge(CHAMPION, cand(bad, "artifact://x", score=999.0), threshold=5)
        assert result["promoted"] == "champion" and bad not in str(result)
