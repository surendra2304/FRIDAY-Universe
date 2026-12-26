#!/usr/bin/env python3
"""UTP-053 probe: cited CRM intelligence only to subscribed tenants.

Standalone, stdlib-only. Run from the repo root:
    python3 docs/collaboration/UTP-053-PROBE.py
Prints one line per check and exits non-zero on any failure.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Cortex"))

from cortex_upgrade.crm_intelligence import (  # noqa: E402
    CrmIntelligenceIntake,
    CrmIntelligenceItem,
    CrmIntelligenceRejected,
    DeliveryReceipt,
    SubscriptionStore,
)

FAKE = "sk-" + "A" * 24
ITEM = {
    "event_id": "evt-a",
    "topic": "pipeline",
    "source": "intelx://fixture/source-a",
    "observed_at": "2026-12-24T10:00:00Z",
    "payload": {"headline": "A"},
}

RESULTS = []


def check(name, condition):
    RESULTS.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)


def rejected(fn):
    try:
        fn()
    except CrmIntelligenceRejected:
        return True
    except BaseException:
        return False
    return False


def intake():
    store = SubscriptionStore()
    store.subscribe("tenant-a", ["pipeline"])
    store.subscribe("tenant-b", ["churn"])
    return CrmIntelligenceIntake(store), store


def main():
    box, _ = intake()
    receipts = box.deliver(ITEM)
    check("only subscribed tenant receives",
          [r.tenant_id for r in receipts] == ["tenant-a"]
          and box.inbox("tenant-b") == []
          and box.inbox("unlisted") == [])
    check("source/observed preserved",
          receipts[0].source == ITEM["source"]
          and receipts[0].observed_at == ITEM["observed_at"])
    box.deliver(ITEM)
    check("replay idempotent",
          box.receipt_count("tenant-a") == 1
          and len(box.inbox("tenant-a")) == 1)
    check("conflicting replay rejected, state unchanged",
          rejected(lambda: box.deliver(
              {**ITEM, "source": "intelx://fixture/other"}))
          and box.receipt_count("tenant-a") == 1)

    box, _ = intake()
    check("credential-shaped fields refused whole",
          all(rejected(lambda f=f: box.deliver({**ITEM, f: FAKE}))
              for f in ("event_id", "topic", "source"))
          and rejected(lambda: box.deliver(
              {**ITEM, "payload": {"x": FAKE}}))
          and box.inbox("tenant-a") == [])
    check("shadow credential spellings refused",
          rejected(lambda: box.deliver(
              {**ITEM, "source": "s\u0435cret=abcdefgh"}))
          and rejected(lambda: box.deliver(
              {**ITEM, "payload": {"x": "secret%3Dabcdefgh"}}))
          and rejected(lambda: box.deliver(
              {**ITEM, "source": "s.e.c.r.e.t-abcdefgh"})))
    check("benign look-alikes route",
          all(box.deliver({**ITEM, "event_id": e})
              for e in ("secretary-1", "tokenizer-1", "task-1",
                        "risk-1", "token-1")))
    check("combining-marks-only identity refused",
          rejected(lambda: SubscriptionStore().subscribe(
              "\u0301\u0302", ["pipeline"])))

    store = SubscriptionStore()
    try:
        store.subscribe(FAKE, ["pipeline"])
        echoed = True
    except CrmIntelligenceRejected as exc:
        echoed = FAKE in str(exc)
    check("secret tenant refused and never echoed", not echoed)

    store = SubscriptionStore()
    store.subscribe("tenant-b", ["pipeline"])
    box = CrmIntelligenceIntake(store)
    box.deliver(ITEM)
    store.subscribe("tenant-a", ["pipeline"])
    atomic = rejected(lambda: box.deliver(
        {**ITEM, "source": "intelx://fixture/other"}))
    check("deliver atomic across tenants",
          atomic and box.receipt_count("tenant-a") == 0
          and box.inbox("tenant-a") == [])

    calls = []

    class Hostile:
        def __repr__(self):
            calls.append("repr")
            raise RuntimeError("caller text")

        def __deepcopy__(self, memo):
            calls.append("deepcopy")
            raise KeyboardInterrupt("caller text")

    box, _ = intake()
    check("hostile payload never invoked",
          rejected(lambda: box.deliver(
              {**ITEM, "payload": {"x": Hostile()}}))
          and calls == [])
    check("lone surrogate payload refused",
          rejected(lambda: box.deliver(
              {**ITEM, "payload": {"x": "bad\ud800"}})))

    store = SubscriptionStore()
    store.subscribe("caf\u00e9", ["pipeline"])
    check("shadow identity is the same identity",
          store.allows("cafe\u0301", "pipeline")
          and rejected(lambda: store.subscribe("cafe\u0301", ["churn"])))
    check("direct construction cannot forge state",
          rejected(lambda: CrmIntelligenceItem(
              event_id=FAKE, topic="pipeline", source=ITEM["source"],
              observed_at=ITEM["observed_at"], payload={}))
          and rejected(lambda: DeliveryReceipt(
              tenant_id="tenant-a", event_id="evt-a", topic="pipeline",
              source=FAKE, observed_at="junk")))

    failed = [name for name, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
