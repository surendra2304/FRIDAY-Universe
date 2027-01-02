"""UTP-217: one-time mock approval bound to the exact planned action.

Disposable fixture only: fake clock, fixture identities, typed no-op
counter, no external action and no outbound messenger.
"""

import math

import pytest

from sentinel.core.policy.one_time_approval import (
    NoOpCounter,
    OneTimeApprovalStore,
    action_digest,
)

ACTION = {
    "action_id": "fixture-action-1",
    "actor_id": "fixture-actor",
    "action_type": "mock_noop",
    "arguments": {"target": "fixture-target", "amount": 1},
}


def _store(approvers=("fixture-approver",)):
    return OneTimeApprovalStore(authorized_approvers=list(approvers))


def _approved_store():
    store = _store()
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
    for changed in (
        {**ACTION, "arguments": {"target": "other", "amount": 1}},
        {**ACTION, "arguments": {"target": "fixture-target", "amount": True}},
        {**ACTION, "arguments": {"target": "fixture-target", "amount": 1.0}},
    ):
        result = store.execute(grant_id, changed, now=120.0, counter=counter)
        assert result["executed"] is False
        assert result["state"] == "changed_action"
    assert counter.count == 0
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


def test_approval_replay_bound_to_grant_and_approver():
    store = _store()
    first_grant = store.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    second_grant = store.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    first = store.approve(
        first_grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=110.0,
    )
    replay = store.approve(
        first_grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=111.0,
    )
    assert first["approved"] is True
    assert replay == {"grant_id": first_grant["grant_id"],
                      "state": "approved", "approved": True,
                      "replayed": True}
    # Same event on another grant, even by an unauthorized approver,
    # never returns the first grant's approved receipt.
    other = store.approve(
        second_grant["grant_id"], approver_id="mallory",
        event_id="fixture-event-1", now=111.0,
    )
    assert other["approved"] is False
    assert other["state"] == "unauthorized_approver"
    reused = store.approve(
        second_grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=111.0,
    )
    assert reused["approved"] is False
    assert reused["state"] == "event_id_reused"


def test_unauthorized_first_use_does_not_poison_event():
    store = _store()
    grant = store.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    poison = store.approve(
        grant["grant_id"], approver_id="mallory",
        event_id="fixture-event-1", now=110.0,
    )
    assert poison["approved"] is False
    receipt = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=111.0,
    )
    assert receipt["approved"] is True
    assert receipt["replayed"] is False


def test_replay_after_use_no_longer_claims_approved():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    store.execute(grant_id, ACTION, now=120.0, counter=counter)
    replay = store.approve(
        grant_id, approver_id="fixture-approver",
        event_id="fixture-event-1", now=121.0,
    )
    assert replay["replayed"] is True
    assert replay["state"] == "used"
    assert replay["approved"] is False


def test_clock_must_be_finite_and_bounded():
    store = _store()
    for ttl in (math.nan, math.inf, -math.inf, True, 0, -1, 10**400,
                8 * 24 * 3600):
        with pytest.raises(ValueError):
            store.create_grant(ACTION, now=100.0, ttl_seconds=ttl)
    for now in (math.nan, math.inf, True, "100", None):
        with pytest.raises(ValueError):
            store.create_grant(ACTION, now=now, ttl_seconds=60.0)
    grant = store.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    receipt = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=math.nan,
    )
    assert receipt["state"] == "invalid_clock"
    assert receipt["approved"] is False
    store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=110.0,
    )
    counter = NoOpCounter()
    result = store.execute(grant["grant_id"], ACTION, now=math.nan,
                           counter=counter)
    assert result["state"] == "invalid_clock"
    assert counter.count == 0


def test_identity_fields_validated_and_canonicalised():
    store = _store()
    for action in (
        {**ACTION, "action_id": "  "},
        {**ACTION, "actor_id": None},
        {**ACTION, "action_type": ""},
        {**ACTION, "action_id": "\ud800"},
        {**ACTION, "action_id": "x" * 129},
        {**ACTION, "arguments": None},
        {**ACTION, "arguments": []},
        "not-a-mapping",
        {**ACTION, "extra": 1},
    ):
        with pytest.raises(ValueError):
            store.create_grant(action, now=100.0, ttl_seconds=60.0)
    # Padded identity canonicalises to the same envelope.
    padded = {**ACTION, "action_id": " fixture-action-1 "}
    assert action_digest(padded) == action_digest(ACTION)
    with pytest.raises(ValueError):
        action_digest({**ACTION, "arguments": None})
    assert action_digest({**ACTION, "arguments": {}}) != action_digest(ACTION)


def test_approvers_validated_and_normalised():
    for approvers in ("fixture-approver", None, 123, [123], [""],
                      ["\ud800"]):
        with pytest.raises(ValueError):
            OneTimeApprovalStore(authorized_approvers=approvers)
    store = OneTimeApprovalStore(
        authorized_approvers=[" fixture-approver "])
    grant = store.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    receipt = store.approve(
        grant["grant_id"], approver_id="fixture-approver",
        event_id="fixture-event-1", now=110.0,
    )
    assert receipt["approved"] is True
    # A bare string must not char-iterate into single-letter approvers.
    with pytest.raises(ValueError):
        OneTimeApprovalStore(authorized_approvers="boss")


def test_malformed_inputs_are_typed_echo_free_noops():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    assert store.approve([], approver_id="fixture-approver",
                         event_id="e", now=110.0)["state"] == "invalid_grant"
    assert store.approve(grant_id, approver_id="fixture-approver",
                         event_id=[], now=110.0)["state"] == "invalid_event"
    assert store.execute([], ACTION, now=120.0,
                         counter=counter)["state"] == "invalid_grant"
    for arguments in ({"x": object()}, {"x": math.nan}, {"x": math.inf},
                      {"x": 10**400}, {"x": "\ud800"}):
        with pytest.raises(ValueError):
            action_digest({**ACTION, "arguments": arguments})
        result = store.execute(
            grant_id, {**ACTION, "arguments": arguments},
            now=120.0, counter=counter)
        assert result["state"] == "invalid_action"
    assert counter.count == 0
    exact = store.execute(grant_id, ACTION, now=121.0, counter=counter)
    assert exact["executed"] is True


def test_counter_failure_does_not_consume_grant():
    store, grant_id = _approved_store()

    class FailingCounter:
        def execute(self, action_id):
            raise RuntimeError("caller-secret-text")

    result = store.execute(grant_id, ACTION, now=120.0,
                           counter=FailingCounter())
    assert result["executed"] is False
    assert result["state"] == "execution_failed"
    assert "caller-secret-text" not in str(result)
    assert "caller-secret-text" not in str(store.audit)
    counter = NoOpCounter()
    retry = store.execute(grant_id, ACTION, now=121.0, counter=counter)
    assert retry["executed"] is True
    assert counter.count == 1


def test_unrecognized_and_unauthorized_are_noops():
    store, grant_id = _approved_store()
    counter = NoOpCounter()
    unknown = store.execute("grant-9999", ACTION, now=120.0, counter=counter)
    assert unknown["executed"] is False
    assert unknown["state"] == "unknown_grant"
    other = _store()
    grant = other.create_grant(ACTION, now=100.0, ttl_seconds=60.0)
    receipt = other.approve(
        grant["grant_id"], approver_id="mixed-identity",
        event_id="fixture-event-2", now=110.0,
    )
    assert receipt["approved"] is False
    result = other.execute(grant["grant_id"], ACTION, now=120.0,
                           counter=counter)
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


def test_muse11_credential_approver_refused():
    for bad in ("akia123", "aiza123", "sk-ab1", "secrets-1"):
        with pytest.raises((ValueError, TypeError)):
            OneTimeApprovalStore(authorized_approvers=[bad])


def test_muse16_expiry_digest_and_baseexception():
    store, grant_id = _approved_store()
    replay = store.approve(
        grant_id, approver_id="fixture-approver",
        event_id="fixture-event-1", now=160.0)
    assert replay["approved"] is False
    assert replay["state"] == "expired"
    fresh = store.approve(
        grant_id, approver_id="fixture-approver",
        event_id="fixture-event-2", now=161.0)
    assert fresh["approved"] is False
    assert fresh["state"] == "expired"
    ligature = {**ACTION, "arguments": {"target": "\ufb01xture-target", "amount": 1}}
    assert action_digest(ligature) != action_digest(ACTION)
    store2, grant2 = _approved_store()
    class Boom:
        def execute(self, action_id):
            raise KeyboardInterrupt
    failed = store2.execute(grant2, ACTION, now=120.0, counter=Boom())
    assert failed["executed"] is False
    assert failed["state"] == "execution_failed"
    counter = NoOpCounter()
    retry = store2.execute(grant2, ACTION, now=121.0, counter=counter)
    assert retry["executed"] is True
    assert counter.count == 1
