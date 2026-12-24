"""UTP-114 probe: persisted outbox event kept until consumer ack.

Run from repo root: python3 docs/collaboration/UTP-114-PROBE.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "IntelX"))
from intelx.feed.outbox_ack import (DurableOutbox, IdempotentConsumer,
                                    OutboxUnavailableError)

checks = []


def check(name, cond):
    checks.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), name)


with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "outbox.json")
    clock = [100.0]
    box = DurableOutbox(path, clock=lambda: clock[0])
    ev = box.enqueue("evt-114", {"kind": "inert"}, "consumer-a")
    check("enqueue persisted pending", ev["status"] == "pending"
          and os.path.exists(path))

    # Temporary failure: sink down, send attempt is not delivery.
    def boom(event):
        raise ConnectionError("sink down")

    res = box.deliver(boom)
    check("failed sink leaves pending",
          res[0]["status"] == "pending"
          and res[0]["reason"] == "sink_failed:ConnectionError")

    # Restart fixture sender with ack still blocked.
    clock[0] = 200.0
    box = DurableOutbox(path, clock=lambda: clock[0])
    check("pending survives restart",
          [e["source_id"] for e in box.pending()] == ["evt-114"])
    res = box.deliver(lambda e: False)
    check("blocked ack stays pending", res[0]["status"] == "pending")

    # Restore sink: one logical item accepted and acknowledged.
    consumer = IdempotentConsumer("consumer-a")
    res = box.deliver(consumer.accept)
    check("ack is terminal with receipt",
          res[0]["status"] == "acked"
          and res[0]["receipt_id"] == "receipt:consumer-a:evt-114")
    check("no pending after ack", box.pending() == [])

    # Replay source event after ack: no second receipt / logical item.
    again = box.enqueue("evt-114", {"kind": "inert"}, "consumer-a")
    check("replay returns acked original", again["status"] == "acked")
    check("replay delivers nothing new", box.deliver(consumer.accept) == [])
    check("consumer logical count one", consumer.logical_count == 1)
    trace = box.trace()
    check("trace stable id consumer terminal",
          trace[0]["source_id"] == "evt-114"
          and trace[0]["consumer"] == "consumer-a"
          and trace[0]["status"] == "acked")

    # Corrupt store never reloads as empty.
    with open(path, "w") as fh:
        fh.write("{broken")
    try:
        DurableOutbox(path)
        check("corrupt reload typed", False)
    except OutboxUnavailableError:
        check("corrupt reload typed", True)

passed = sum(1 for _, ok in checks if ok)
print(f"UTP-114 PROBE {passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
