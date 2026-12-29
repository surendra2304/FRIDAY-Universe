"""UTP-162: shared request cancellation isolation.

Regression tests for PR #4803 verdict 6507476479 defects: author-test
NameError, late result cached after cancel during provider execution,
zero-caller invocation/cache, unauthenticated/misreported cancel and
rewritten delivered_to, pool key not bound to attempt, raw errors,
unbounded/surrogate identity, aliased mutable result.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.shared_request import (
    AttemptInProgressError,
    SharedRequest,
    SharedRequestPool,
)


def test_first_attempt_one_invocation_only_b_receives():
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "answer")
    attempt = pool.new_attempt("k")
    attempt.join("A"); attempt.join("B")
    assert attempt.cancel("A")["status"] == "cancelled"
    outcome = pool.finish("k")
    assert len(calls) == 1 and attempt.provider_invocations == 1
    assert outcome["delivered_to"] == ["B"]
    assert outcome["result"] == "answer"
    assert pool.cached("k") == "answer"


def test_second_attempt_cancellation_no_late_or_cached():
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "answer")
    attempt = pool.new_attempt("k2")
    attempt.join("A")
    attempt.cancel("A")
    outcome = pool.finish("k2")
    assert outcome["status"] == "cancelled"
    assert outcome["delivered_to"] == [] and outcome["cached"] is False
    assert attempt.cancellations == 1 and len(calls) == 0
    assert pool.cached("k2") is None


def test_retry_clean_call_completes():
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "answer")
    first = pool.new_attempt("k"); first.join("A"); first.cancel("A")
    pool.finish("k")
    retry = pool.new_attempt("k"); retry.join("A")
    outcome = pool.finish("k")
    assert outcome["status"] == "completed"
    assert outcome["delivered_to"] == ["A"] and len(calls) == 1


def test_blank_and_padded_caller_canonicalised():
    r = SharedRequest(lambda: 1)
    assert r.join("  ")["status"] == "invalid_caller"
    assert r.join(" ann ")["status"] == "joined"
    assert r.join("ann")["status"] == "already_joined"
    assert r.complete()["delivered_to"] == ["ann"]


def test_none_result_idempotent():
    calls = []
    req = SharedRequest(lambda: calls.append(1))
    req.join("a")
    assert req.complete()["result"] is None
    assert req.complete()["result"] is None
    assert len(calls) == 1


def test_cancel_during_provider_discards_late_result():
    def provider():
        attempt.cancel("A")
        return "late"
    pool = SharedRequestPool(provider)
    attempt = pool.new_attempt("k")
    attempt.join("A")
    outcome = pool.finish("k")
    assert outcome["status"] == "cancelled"
    assert outcome["delivered_to"] == [] and outcome["cached"] is False
    assert "result" not in outcome
    assert attempt.cancellations == 1
    assert pool.cached("k") is None


def test_cancel_one_during_provider_delivers_to_remaining():
    def provider():
        attempt.cancel("A")
        return "ans"
    pool = SharedRequestPool(provider)
    attempt = pool.new_attempt("k")
    attempt.join("A"); attempt.join("B")
    outcome = pool.finish("k")
    assert outcome["status"] == "completed"
    assert outcome["delivered_to"] == ["B"]
    assert pool.cached("k") == "ans"


def test_zero_caller_never_invokes_or_caches():
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "x")
    pool.new_attempt("k")
    outcome = pool.finish("k")
    assert outcome["status"] == "no_callers"
    assert outcome["cached"] is False and len(calls) == 0
    assert pool.cached("k") is None


def test_cancel_non_member_and_invalid_not_echoed():
    r = SharedRequest(lambda: "ans")
    r.join("a"); r.join("b")
    out = r.cancel("mallory")
    assert out["status"] == "not_member" and out["cancelled_caller"] is None
    assert out["remaining"] == ["a", "b"]
    for bad in ("\ud800", "x" * 100000, "sk-" + "a" * 20, 123, None):
        out = r.cancel(bad)
        assert out["status"] == "invalid_caller"
        assert out["cancelled_caller"] is None
        assert out["remaining"] == ["a", "b"]
    assert r.complete()["delivered_to"] == ["a", "b"]


def test_cancel_after_complete_freezes_delivered_to():
    r = SharedRequest(lambda: "ans")
    r.join("a"); r.join("b")
    assert r.complete()["delivered_to"] == ["a", "b"]
    out = r.cancel("a")
    assert out["status"] == "already_completed"
    assert r.complete()["delivered_to"] == ["a", "b"]


def test_pool_key_bound_to_attempt():
    pool = SharedRequestPool(lambda: "new")
    attempt = pool.new_attempt("real-key")
    attempt.join("B")
    out = pool.finish("old-key")
    assert out["status"] == "key_mismatch" and out["cached"] is False
    assert pool.cached("old-key") is None
    # Attempt is still pending and finishes under its bound key.
    assert pool.finish("real-key")["status"] == "completed"
    assert pool.cached("real-key") == "new"
    # Repeat finish is idempotent; a different key still mismatches.
    assert pool.finish("real-key")["status"] == "completed"
    assert pool.finish("other")["status"] == "key_mismatch"
    assert pool.cached("other") is None


def test_new_attempt_never_discards_pending():
    pool = SharedRequestPool(lambda: "x")
    attempt = pool.new_attempt("k1")
    attempt.join("A")
    with pytest.raises(AttemptInProgressError):
        pool.new_attempt("k2")
    assert pool.finish("k1")["delivered_to"] == ["A"]


def test_finish_before_attempt_typed():
    pool = SharedRequestPool(lambda: "x")
    assert pool.finish("k") == {
        "status": "no_attempt", "delivered_to": [], "cached": False}


def test_surrogate_and_credential_key_refused_benign_works():
    pool = SharedRequestPool(lambda: "x")
    with pytest.raises(ValueError):
        pool.new_attempt("\ud800")
    with pytest.raises(ValueError):
        pool.new_attempt("ghp_" + "a" * 20)
    attempt = pool.new_attempt("token-1")
    attempt.join("token-1")
    assert pool.finish("token-1")["status"] == "completed"
    assert pool.cached("token-1") == "x"
    assert pool.cached("\ud800") is None


def test_unbounded_caller_refused():
    r = SharedRequest(lambda: "x")
    assert r.join("x" * 1000000)["status"] == "invalid_caller"
    r.join("a")
    assert r.complete()["delivered_to"] == ["a"]


def test_mutable_result_not_aliased():
    pool = SharedRequestPool(lambda: {"v": [1]})
    attempt = pool.new_attempt("k")
    attempt.join("A")
    out = pool.finish("k")
    out["result"]["v"].append(2)
    assert pool.cached("k") == {"v": [1]}
    cached = pool.cached("k")
    cached["v"].append(3)
    assert pool.cached("k") == {"v": [1]}
    assert attempt.complete()["result"] == {"v": [1]}


def test_provider_exception_typed_no_echo():
    def boom():
        raise RuntimeError("secret-provider-text")
    pool = SharedRequestPool(boom)
    attempt = pool.new_attempt("k")
    attempt.join("A")
    out = pool.finish("k")
    assert out == {"status": "provider_error", "delivered_to": [],
                   "cached": False}
    assert "secret-provider-text" not in repr(out)
    assert attempt.provider_invocations == 1
    assert pool.cached("k") is None
    # Terminal: repeat finish does not re-invoke.
    assert pool.finish("k")["status"] == "provider_error"
    assert attempt.provider_invocations == 1


def test_hostile_str_subclass_refused_without_invoking():
    class Evil(str):
        def strip(self):
            raise RuntimeError("evil-strip-secret")
    r = SharedRequest(lambda: 1)
    assert r.join(Evil("a"))["status"] == "invalid_caller"
    assert r.cancel(Evil("a"))["status"] == "invalid_caller"
    r.join("a")
    assert r.complete()["delivered_to"] == ["a"]


def test_reentrant_complete_no_second_invocation():
    calls = []
    req = SharedRequest(lambda: calls.append(1) or req.complete())
    req.join("a")
    out = req.complete()
    assert out["status"] == "completed"
    assert out["result"]["status"] == "in_progress"
    assert len(calls) == 1


def test_muse11_credential_key_refused():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        pool = SharedRequestPool(lambda: "answer")
        with pytest.raises(ValueError):
            pool.new_attempt(bad)
