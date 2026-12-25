"""UTP-114: persisted outbox event survives until consumer ack."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from intelx.feed.outbox_ack import (DurableOutbox, IdempotentConsumer,
                                    OutboxUnavailableError)


def _path(tmp):
    return os.path.join(tmp, "outbox.json")


def test_pending_survives_restart_then_acks_once():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp), clock=lambda: 10.0)
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        # Blocked acknowledgment: sink refuses.
        res = box.deliver(lambda e: False)
        assert res[0]["status"] == "pending"
        assert res[0]["reason"] == "not_acknowledged"
        # Restart fixture sender: still pending, same stable id.
        box2 = DurableOutbox(_path(tmp), clock=lambda: 20.0)
        assert [e["source_id"] for e in box2.pending()] == ["evt-1"]
        consumer = IdempotentConsumer("consumer-a")
        res = box2.deliver(consumer.accept)
        assert res[0]["status"] == "acked"
        assert res[0]["receipt_id"] == "receipt:consumer-a:evt-1"
        assert box2.pending() == []
        trace = box2.trace()
        assert trace == [{"source_id": "evt-1", "consumer": "consumer-a",
                          "status": "acked", "attempts": 2,
                          "receipt_id": "receipt:consumer-a:evt-1"}]


def test_replay_after_ack_creates_no_second_receipt():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        consumer = IdempotentConsumer("consumer-a")
        box.deliver(consumer.accept)
        again = box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        assert again["status"] == "acked"
        assert box.deliver(consumer.accept) == []  # nothing pending
        assert consumer.logical_count == 1
        assert len(box.trace()) == 1


def test_sink_failure_is_not_delivery():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        box.enqueue("evt-9", {}, "consumer-b")

        def boom(event):
            raise ConnectionError("sink down")

        res = box.deliver(boom)
        assert res[0]["status"] == "pending"
        assert res[0]["reason"] == "sink_failed:ConnectionError"
        assert DurableOutbox(_path(tmp)).pending()[0]["attempts"] == 1


def test_corrupt_store_never_reloads_as_empty():
    with tempfile.TemporaryDirectory() as tmp:
        path = _path(tmp)
        with open(path, "w") as fh:
            fh.write("{not json")
        try:
            DurableOutbox(path)
        except OutboxUnavailableError:
            pass
        else:
            raise AssertionError("corrupt outbox must raise typed error")


def test_enqueue_requires_identity():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        for args in (("", {}, "c"), ("e", {}, "")):
            try:
                box.enqueue(*args)
            except ValueError:
                pass
            else:
                raise AssertionError("blank identity must be rejected")
        assert box.trace() == []


def test_m16_nan_clock_and_payload_rejected(tmp_path):
    import pytest
    box = DurableOutbox(tmp_path / "o.json", clock=lambda: float("nan"))
    with pytest.raises(ValueError):
        box.enqueue("a", {"x": 1}, "c")
    box = DurableOutbox(tmp_path / "o2.json", clock=lambda: 1.0)
    with pytest.raises(ValueError):
        box.enqueue("a", {"x": float("nan")}, "c")


def test_m16_sink_exception_no_unbound():
    import inspect
    from intelx.feed import outbox_ack
    assert "valid_ack = False" in inspect.getsource(outbox_ack)
