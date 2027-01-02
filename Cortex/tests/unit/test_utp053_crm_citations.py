"""UTP-053: cited CRM intelligence only to subscribed test tenants."""

import pytest

from cortex_upgrade.crm_intelligence import (
    CrmIntelligenceIntake,
    CrmIntelligenceRejected,
    SubscriptionStore,
)

ITEM_A = {
    "event_id": "evt-a",
    "topic": "pipeline",
    "source": "intelx://fixture/source-a",
    "observed_at": "2026-12-24T10:00:00Z",
    "payload": {"headline": "A"},
}
ITEM_B = {
    "event_id": "evt-b",
    "topic": "churn",
    "source": "intelx://fixture/source-b",
    "observed_at": "2026-12-24T11:00:00Z",
    "payload": {"headline": "B"},
}


def _intake():
    store = SubscriptionStore()
    store.subscribe("tenant-a", ["pipeline"])
    store.subscribe("tenant-b", ["churn"])
    return CrmIntelligenceIntake(store)


def test_each_subscribed_tenant_gets_exactly_its_item():
    intake = _intake()
    intake.deliver(ITEM_A)
    intake.deliver(ITEM_B)
    inbox_a = intake.inbox("tenant-a")
    inbox_b = intake.inbox("tenant-b")
    assert [i.event_id for i in inbox_a] == ["evt-a"]
    assert [i.event_id for i in inbox_b] == ["evt-b"]
    assert inbox_a[0].source == ITEM_A["source"]
    assert inbox_a[0].observed_at == ITEM_A["observed_at"]
    assert inbox_b[0].source == ITEM_B["source"]
    assert inbox_b[0].observed_at == ITEM_B["observed_at"]
    assert intake.inbox("unlisted-tenant") == []
    assert intake.receipt_count("unlisted-tenant") == 0


def test_replay_leaves_receipt_counts_unchanged():
    intake = _intake()
    intake.deliver(ITEM_A)
    intake.deliver(ITEM_B)
    before = (intake.receipt_count("tenant-a"), intake.receipt_count("tenant-b"))
    intake.deliver(ITEM_A)
    after = (intake.receipt_count("tenant-a"), intake.receipt_count("tenant-b"))
    assert before == after == (1, 1)
    assert len(intake.inbox("tenant-a")) == 1


def test_missing_or_ambiguous_subscription_fails_closed():
    store = SubscriptionStore()
    with pytest.raises(CrmIntelligenceRejected):
        store.subscribe("tenant-a", [])
    store.subscribe("tenant-a", ["pipeline"])
    with pytest.raises(CrmIntelligenceRejected):
        store.subscribe("tenant-a", ["churn"])
    intake = CrmIntelligenceIntake(SubscriptionStore())
    assert intake.deliver(ITEM_A) == []


def test_uncited_or_undated_item_rejected():
    intake = _intake()
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "source": ""})
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "observed_at": ""})


def test_bare_string_topics_rejected_not_shredded():
    store = SubscriptionStore()
    with pytest.raises(CrmIntelligenceRejected):
        store.subscribe("tenant-a", "pipeline")
    with pytest.raises(CrmIntelligenceRejected):
        store.subscribe("tenant-a", [True])
    assert store.allows("tenant-a", "p") is False


def test_garbage_observed_at_rejected():
    intake = _intake()
    for bad in ("not-a-date", "2026-13-99T99:99:99Z", "yesterday"):
        with pytest.raises(CrmIntelligenceRejected):
            intake.deliver({**ITEM_A, "observed_at": bad})


def test_m16_non_mapping_raw_and_payload_rejected():
    intake = _intake()
    for bad in (None, [1], "x"):
        with pytest.raises(CrmIntelligenceRejected):
            intake.deliver(bad)
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "payload": [1]})


def test_m16_payload_deepcopy_and_conflict():
    intake = _intake()
    item = {**ITEM_A, "payload": {"nested": {"x": 1}}}
    intake.deliver(item)
    item["payload"]["nested"]["x"] = 99
    assert intake.inbox("tenant-a")[0].payload["nested"]["x"] == 1
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "source": "intelx://other"})


def test_m16_conflicting_payload_replay_rejected():
    intake = _intake()
    intake.deliver(ITEM_A)
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "payload": {"headline": "changed"}})


def test_m16_subscribe_nul_topic_rejected():
    import pytest
    from cortex_upgrade.crm_intelligence import CrmIntelligenceRejected, SubscriptionStore

    with pytest.raises(CrmIntelligenceRejected):
        SubscriptionStore().subscribe("tenant-1", ["topic\x00x"])


def test_m16_unsubscribed_never_receives():
    intake = _intake()
    intake.deliver(ITEM_A)
    assert intake.inbox("tenant-b") == []
    assert intake.receipt_count("tenant-b") == 0
