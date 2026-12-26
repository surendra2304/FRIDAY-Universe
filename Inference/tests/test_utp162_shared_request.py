"""UTP-162: shared request cancellation isolation."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.shared_request import SharedRequestPool


def test_first_attempt_one_invocation_only_b_receives():
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "answer")
    attempt = pool.new_attempt()
    attempt.join("A"); attempt.join("B")
    attempt.cancel("A")
    outcome = pool.finish("k")
    assert len(calls) == 1 and attempt.provider_invocations == 1
    assert outcome["delivered_to"] == ["B"]
    assert outcome["result"] == "answer"


def test_second_attempt_cancellation_no_late_or_cached():
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "answer")
    attempt = pool.new_attempt()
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
    first = pool.new_attempt(); first.join("A"); first.cancel("A")
    pool.finish("k")
    retry = pool.new_attempt(); retry.join("A")
    outcome = pool.finish("k")
    assert outcome["status"] == "completed"
    assert outcome["delivered_to"] == ["A"] and len(calls) == 1


def test_m16_blank_caller():
    from app.shared_request import SharedRequest
    r=SharedRequest(lambda: 1); r.join("  "); r.join("ann")
    assert r.complete()["delivered_to"]==["ann"]


def test_m16_none_result_idempotent():
    calls = []
    req = SharedRequest(lambda: calls.append(1))
    req.join("a")
    req.complete(); req.complete()
    assert len(calls) == 1
