"""UTP-217 probe: one-time mock approval, exact action. Run from Sentinel/."""
import math
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from sentinel.core.policy.one_time_approval import (
        NoOpCounter,
        OneTimeApprovalStore,
    )
except ImportError:
    OneTimeApprovalStore = None

check("one-time approval API exists", OneTimeApprovalStore is not None)
if OneTimeApprovalStore:
    action = {
        "action_id": "fixture-action-1",
        "actor_id": "fixture-actor",
        "action_type": "mock_noop",
        "arguments": {"target": "fixture-target", "amount": 1},
    }
    store = OneTimeApprovalStore(authorized_approvers=["fixture-approver"])
    grant = store.create_grant(action, now=100.0, ttl_seconds=60.0)
    other = store.create_grant(action, now=100.0, ttl_seconds=60.0)
    poison = store.approve(
        grant["grant_id"], approver_id="mallory",
        event_id="fixture-event-1", now=109.0,
    )
    receipt = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=110.0,
    )
    replay = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=111.0,
    )
    cross = store.approve(
        other["grant_id"], approver_id="mallory",
        event_id="fixture-event-1", now=111.0,
    )
    counter = NoOpCounter()
    changed = store.execute(
        grant["grant_id"],
        {**action, "arguments": {"target": "other", "amount": 1}},
        now=120.0, counter=counter,
    )
    exact = store.execute(grant["grant_id"], action, now=121.0, counter=counter)
    again = store.execute(grant["grant_id"], action, now=122.0, counter=counter)
    print(receipt, changed, exact, again, "counter", counter.count)
    check("unauthorized event use does not poison",
          poison["approved"] is False and receipt["approved"] is True)
    check("approval replay same grant", replay["replayed"] is True
          and replay["grant_id"] == receipt["grant_id"])
    check("cross-grant replay never approved", cross["approved"] is False)
    check("changed arguments no-op", changed["executed"] is False
          and changed["state"] == "changed_action")
    check("exact grant executes once", exact["executed"] is True
          and again["executed"] is False and counter.count == 1)

    try:
        store.create_grant(action, now=100.0, ttl_seconds=math.inf)
        clock_ok = False
    except ValueError:
        clock_ok = True
    check("non-finite ttl refused", clock_ok)

    expired_store = OneTimeApprovalStore(
        authorized_approvers=["fixture-approver"])
    expired_grant = expired_store.create_grant(
        action, now=100.0, ttl_seconds=60.0)
    expired_store.approve(
        expired_grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-9", now=110.0,
    )
    expired = expired_store.execute(
        expired_grant["grant_id"], action, now=160.0, counter=counter)
    check("expired envelope no-op", expired["executed"] is False
          and expired["state"] == "expired" and counter.count == 1)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
