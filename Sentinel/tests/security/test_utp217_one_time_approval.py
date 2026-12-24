"""UTP-217: one-time mock approval bound to the exact planned action.

Disposable fixture only: fake clock, fixture identities, typed no-op
counter, no external action and no outbound messenger.
"""

from sentinel.core.policy.one_time_approval import (
    NoOpCounter,
    OneTimeApprovalStore,
)

ACTION = {
    "action_id": "fixture-action-1",
    "actor_id": "fixture-actor",
    "action_type": "mock_noop",
    "arguments": {"target": "fixture-target", "amount": 1},
}


def _approved_store():
    store = OneTimeApprovalStore(authorized_approvers=["fixture-approver"])
    grant = store.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    receipt = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=110.0,
    )
    assert receipt["approved"] is True
    return store, grant["grant_id"]


def test_exact_valid_grant_executes_once_only():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    first = store.execute(grant_id, ACTION, now=120.0, counter=counter)
    replay = store.execute(grant_id, ACTION, now=121.0, counter=counter)
    assert first["executed"] is True
    assert replay["executed"] is False
    assert replay["state"] == "already_used"
    assert counter.count == 1
    assert counter.executed_action_ids == ["fixture-action-1"]


def test_changed_arguments_are_noop_and_do_not_consume():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    changed = {**ACTION, "arguments": {"target": "other", "amount": 1}}
    result = store.execute(grant_id, changed, now=120.0, counter=counter)
    assert result["executed"] is False
    assert result["state"] == "changed_action"
    assert counter.count == 0
    # The exact envelope can still use the grant, once.
    exact = store.execute(grant_id, ACTION, now=121.0, counter=counter)
    assert exact["executed"] is True
    assert counter.count == 1


def test_expired_envelope_is_clear_noop():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    result = store.execute(grant_id, ACTION, now=160.0, counter=counter)
    assert result["executed"] is False
    assert result["state"] == "expired"
    assert counter.count == 0


def test_approval_replay_creates_no_new_grant_or_delivery():
    store = OneTimeApprovalStore(authorized_approvers=["fixture-approver"])
    grant = store.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    first = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=110.0,
    )
    replay = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=111.0,
    )
    assert first["approved"] is True
    assert replay["approved"] is True
    assert replay["replayed"] is True
    assert replay["grant_id"] == first["grant_id"]


def test_unrecognized_and_unauthorized_are_noops():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    unknown = store.execute("grant-9999", ACTION, now=120.0, counter=counter)
    assert unknown["executed"] is False
    assert unknown["state"] == "unknown_grant"

    other = OneTimeApprovalStore(authorized_approvers=["fixture-approver"])
    grant = other.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    receipt = other.approve(
        grant["grant_id"], approver_id="mixed-identity",
        event_id="fixture-event-2", now=110.0,
    )
    assert receipt["approved"] is False
    result = other.execute(
        grant["grant_id"], ACTION, now=120.0, counter=counter
    )
    assert result["executed"] is False
    assert counter.count == 0


def test_audit_carries_fixture_ids_only():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    store.execute(grant_id, ACTION, now=120.0, counter=counter)
    assert store.audit
    for record in store.audit:
        assert set(record) == {
            "grant_id", "action_id", "actor_id", "approver_id",
            "terminal_state",
        }
        assert "fixture-target" not in str(record.values())
