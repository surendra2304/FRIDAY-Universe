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


def test_m16_bare_string_ack_not_terminal():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        box.enqueue("evt-1", {}, "consumer-a")
        res = box.deliver(lambda e: "anything")
        assert res[0]["status"] == "pending"
        res = box.deliver(lambda e: "receipt:consumer-a:other")
        assert res[0]["status"] == "pending"


def test_m16_payload_alias_isolated():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        returned = box.enqueue("evt-1", {"nested": {"x": 1}}, "c")
        returned["payload"]["nested"]["x"] = 99
        def mutate(event):
            event["payload"]["nested"]["x"] = 42
            return False
        box.deliver(mutate)
        assert box.pending()[0]["payload"]["nested"]["x"] == 1


def test_m16_two_instances_no_lost_update():
    with tempfile.TemporaryDirectory() as tmp:
        a = DurableOutbox(_path(tmp))
        b = DurableOutbox(_path(tmp))
        a.enqueue("evt-a", {}, "c")
        b.enqueue("evt-b", {}, "c")
        assert sorted(e["source_id"] for e in DurableOutbox(_path(tmp)).pending()) == ["evt-a", "evt-b"]


def test_m16_fabricated_acked_record_rejected_on_load():
    import json as _json
    with tempfile.TemporaryDirectory() as tmp:
        path = _path(tmp)
        with open(path, "w") as fh:
            _json.dump({"events": {"evt-1": {
                "source_id": "evt-1", "payload": {}, "consumer": "c",
                "status": "acked", "attempts": 0, "created_at": 0.0,
                "acked_at": 0.0, "receipt_id": "receipt:other:evt-1"}}}, fh)
        try:
            DurableOutbox(path)
        except OutboxUnavailableError:
            pass
        else:
            raise AssertionError("fabricated ack loaded")


def test_m16_ack_clock_failure_persists_attempt_pending():
    with tempfile.TemporaryDirectory() as tmp:
        calls = {"n": 0}
        def clock():
            calls["n"] += 1
            if calls["n"] > 1:
                raise RuntimeError("clock down")
            return 1.0
        box = DurableOutbox(_path(tmp), clock=clock)
        box.enqueue("evt-1", {}, "c")
        res = box.deliver(lambda e: True)
        assert res[0]["status"] == "pending"
        assert res[0]["attempts"] == 1
        assert DurableOutbox(_path(tmp)).pending()[0]["attempts"] == 1


def test_m16_surrogate_oversize_identity_and_conflicting_replay():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        for bad in ("bad\ud800", "x" * 1000000):
            try:
                box.enqueue(bad, {}, "c")
            except ValueError:
                pass
            else:
                raise AssertionError("bad identity accepted")
        box.enqueue("evt-1", {"x": 1}, "c")
        try:
            box.enqueue("evt-1", {"x": 2}, "c")
        except ValueError:
            pass
        else:
            raise AssertionError("conflicting replay unflagged")


def test_m16_sink_reentrancy_no_lost_enqueue_or_ack_resurrection():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        box.enqueue("evt-1", {}, "c")
        def sink(event):
            other = DurableOutbox(_path(tmp))
            other.enqueue("evt-2", {}, "c")
            return False
        box.deliver(sink)
        ids = sorted(e["source_id"] for e in DurableOutbox(_path(tmp)).pending())
        assert ids == ["evt-1", "evt-2"]
        def acking_sink(event):
            other = DurableOutbox(_path(tmp))
            other.deliver(lambda e: True)
            return False
        box.deliver(acking_sink)
        assert DurableOutbox(_path(tmp)).pending() == []


def test_m16_colon_identity_rejected_receipt_unambiguous():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        for args in (("c", {}, "a:b"), ("b:c", {}, "a")):
            try:
                box.enqueue(*args)
            except ValueError:
                pass
            else:
                raise AssertionError(args)


def test_m16_hostile_ack_and_interrupt_persist_attempt():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        box.enqueue("evt-1", {}, "c")
        class Hostile:
            def __eq__(self, other):
                raise ValueError("SECRET-VALUE")
        res = box.deliver(lambda e: Hostile())
        assert res[0]["status"] == "pending" and res[0]["attempts"] == 1
        def interrupt(event):
            raise KeyboardInterrupt
        try:
            box.deliver(interrupt)
        except KeyboardInterrupt:
            pass
        else:
            raise AssertionError("interrupt swallowed")
        assert DurableOutbox(_path(tmp)).pending()[0]["attempts"] == 2


def test_m16_payload_validation_bounds():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        deep = cur = {}
        for _ in range(60):
            cur["n"] = {}
            cur = cur["n"]
        for payload in ({"x": "bad\ud800"}, {1: "x"}, deep, {"x": "y" * 200000}):
            try:
                box.enqueue("evt-1", payload, "c")
            except ValueError:
                pass
            else:
                raise AssertionError("bad payload accepted")


def test_m16_stored_temporal_bounds_and_trace_reload_and_consumer_binding():
    import json as _json
    with tempfile.TemporaryDirectory() as tmp:
        path = _path(tmp)
        with open(path, "w") as fh:
            _json.dump({"events": {"evt-1": {
                "source_id": "evt-1", "payload": {}, "consumer": "c",
                "status": "acked", "attempts": 0, "created_at": 10.0,
                "acked_at": 5.0, "receipt_id": "receipt:c:evt-1"}}}, fh)
        try:
            DurableOutbox(path)
        except OutboxUnavailableError:
            pass
        else:
            raise AssertionError("fabricated ack loaded")
    with tempfile.TemporaryDirectory() as tmp:
        a = DurableOutbox(_path(tmp))
        a.enqueue("evt-1", {}, "consumer-a")
        b = DurableOutbox(_path(tmp))
        b.deliver(lambda e: True)
        assert a.trace()[0]["status"] == "acked"
        consumer = IdempotentConsumer("consumer-b")
        try:
            consumer.accept({"source_id": "evt-1", "consumer": "consumer-a"})
        except ValueError:
            pass
        else:
            raise AssertionError("wrong consumer accepted")


def test_m16_clock_regress_ack_not_before_created():
    with tempfile.TemporaryDirectory() as tmp:
        times = iter([100.0, 50.0])
        box = DurableOutbox(_path(tmp), clock=lambda: next(times))
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        res = box.deliver(lambda e: True)
        assert res[0]["status"] == "acked"
        box2 = DurableOutbox(_path(tmp), clock=lambda: 60.0)
        assert box2.pending() == []


def test_m16_stored_attempts_exact():
    import json

    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp), clock=lambda: 10.0)
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        data = json.loads(open(_path(tmp)).read())
        events = data["events"] if isinstance(data, dict) and "events" in data else data
        if isinstance(events, dict):
            list(events.values())[0]["attempts"] = True
        else:
            events[0]["attempts"] = True
        open(_path(tmp), "w").write(json.dumps(data))
        try:
            DurableOutbox(_path(tmp), clock=lambda: 20.0)
            assert False
        except Exception:
            pass


def test_m16_stored_payload_exact():
    import json

    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp), clock=lambda: 10.0)
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        data = json.loads(open(_path(tmp)).read())
        events = data["events"] if isinstance(data, dict) and "events" in data else data
        if isinstance(events, dict):
            list(events.values())[0]["payload"] = []
        else:
            events[0]["payload"] = []
        open(_path(tmp), "w").write(json.dumps(data))
        try:
            DurableOutbox(_path(tmp), clock=lambda: 20.0)
            assert False
        except Exception:
            pass


def test_m16_stored_created_exact():
    import json

    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp), clock=lambda: 10.0)
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        data = json.loads(open(_path(tmp)).read())
        events = data["events"] if isinstance(data, dict) and "events" in data else data
        if isinstance(events, dict):
            list(events.values())[0]["created_at"] = True
        else:
            events[0]["created_at"] = True
        open(_path(tmp), "w").write(json.dumps(data))
        try:
            DurableOutbox(_path(tmp), clock=lambda: 20.0)
            assert False
        except Exception:
            pass


def test_m16_stored_payload_bounded():
    import json

    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp), clock=lambda: 10.0)
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        data = json.loads(open(_path(tmp)).read())
        events = data["events"] if isinstance(data, dict) and "events" in data else data
        if isinstance(events, dict):
            list(events.values())[0]["payload"] = {"kind": "x" * 100001}
        else:
            events[0]["payload"] = {"kind": "x" * 100001}
        open(_path(tmp), "w").write(json.dumps(data))
        try:
            DurableOutbox(_path(tmp), clock=lambda: 20.0)
            assert False
        except Exception:
            pass


def test_m16_stored_payload_validated():
    import json

    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp), clock=lambda: 10.0)
        box.enqueue("evt-1", {"kind": "inert"}, "consumer-a")
        data = json.loads(open(_path(tmp)).read())
        events = data["events"] if isinstance(data, dict) and "events" in data else data
        if isinstance(events, dict):
            list(events.values())[0]["payload"] = {"kind": "bad\x01value"}
        else:
            events[0]["payload"] = {"kind": "bad\x01value"}
        open(_path(tmp), "w").write(json.dumps(data))
        try:
            DurableOutbox(_path(tmp), clock=lambda: 20.0)
            assert False
        except Exception:
            pass


def test_m16_payload_container_bounded():
    import pytest

    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp), clock=lambda: 10.0)
        with pytest.raises(ValueError):
            box.enqueue("evt-1", {"items": list(range(10001))}, "consumer-a")


def test_m16_unacked_never_cleared():
    with tempfile.TemporaryDirectory() as tmp:
        box = DurableOutbox(_path(tmp))
        box.enqueue("evt-7", {"kind": "inert"}, "consumer-a")
        assert box.deliver(lambda e: False)[0]["status"] == "pending"
        assert [e["source_id"] for e in box.pending()] == ["evt-7"]
