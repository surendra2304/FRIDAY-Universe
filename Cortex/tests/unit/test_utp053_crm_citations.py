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


# --- Muse 002 fix regressions (claim 8094020792, verdict 8092488639) ---

_FAKE_CREDENTIAL = "sk-" + "A" * 24


def test_credential_shaped_fields_refused_whole_never_echoed():
    intake = _intake()
    for field in ("event_id", "topic", "source"):
        with pytest.raises(CrmIntelligenceRejected) as excinfo:
            intake.deliver({**ITEM_A, field: _FAKE_CREDENTIAL})
        assert _FAKE_CREDENTIAL not in str(excinfo.value)
    with pytest.raises(CrmIntelligenceRejected) as excinfo:
        intake.deliver({**ITEM_A, "payload": {"x": _FAKE_CREDENTIAL}})
    assert _FAKE_CREDENTIAL not in str(excinfo.value)
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "payload": {_FAKE_CREDENTIAL: "x"}})
    assert intake.inbox("tenant-a") == []
    assert intake.receipt_count("tenant-a") == 0


def test_shadow_credential_spellings_refused():
    intake = _intake()
    shadows = [
        "s\u0435cret=abcdefgh",          # Cyrillic homoglyph
        "\uff53\uff45\uff43\uff52\uff45\uff54-abcdefgh",  # fullwidth
        "secret%3Dabcdefgh",              # percent-encoded assignment
        "s.e.c.r.e.t-abcdefgh",           # split marker
        "api_key=abcdefgh",
        "https://user:passw0rd@fixture.invalid/x",
    ]
    for shadow in shadows:
        with pytest.raises(CrmIntelligenceRejected):
            intake.deliver({**ITEM_A, "source": shadow})
        with pytest.raises(CrmIntelligenceRejected):
            intake.deliver({**ITEM_A, "payload": {"x": shadow}})


def test_benign_lookalikes_still_route():
    intake = _intake()
    for event_id in ("secretary-1", "tokenizer-1", "task-1", "risk-1",
                     "token-1", "api-key-1", "password-1"):
        receipts = intake.deliver({**ITEM_A, "event_id": event_id})
        assert [r.event_id for r in receipts] == [event_id]


def test_combining_marks_only_identities_refused():
    store = SubscriptionStore()
    with pytest.raises(CrmIntelligenceRejected):
        store.subscribe("\u0301\u0302", ["pipeline"])
    intake = _intake()
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "event_id": "\u0301\u0302"})
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "topic": "\u0301"})


def test_secret_tenant_never_echoed_in_ambiguous_error():
    store = SubscriptionStore()
    with pytest.raises(CrmIntelligenceRejected) as excinfo:
        store.subscribe(_FAKE_CREDENTIAL, ["pipeline"])
    assert _FAKE_CREDENTIAL not in str(excinfo.value)
    store.subscribe("tenant-a", ["pipeline"])
    with pytest.raises(CrmIntelligenceRejected) as excinfo:
        store.subscribe("tenant-a", ["churn"])
    assert "tenant-a" not in str(excinfo.value)


def test_deliver_is_atomic_across_tenants():
    store = SubscriptionStore()
    store.subscribe("tenant-b", ["pipeline"])
    intake = CrmIntelligenceIntake(store)
    intake.deliver(ITEM_A)
    store.subscribe("tenant-a", ["pipeline"])
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "source": "intelx://fixture/other"})
    # tenant-a sorts first and would have been mutated by the old code.
    assert intake.receipt_count("tenant-a") == 0
    assert intake.inbox("tenant-a") == []
    assert intake.receipt_count("tenant-b") == 1


def test_hostile_payload_objects_never_invoked():
    calls = []

    class Hostile:
        def __repr__(self):
            calls.append("repr")
            raise RuntimeError("caller text " + _FAKE_CREDENTIAL)

        def __deepcopy__(self, memo):
            calls.append("deepcopy")
            raise KeyboardInterrupt("caller text " + _FAKE_CREDENTIAL)

    intake = _intake()
    with pytest.raises(CrmIntelligenceRejected) as excinfo:
        intake.deliver({**ITEM_A, "payload": {"x": Hostile()}})
    assert calls == []
    assert _FAKE_CREDENTIAL not in str(excinfo.value)
    assert intake.inbox("tenant-a") == []


def test_payload_lone_surrogate_and_controls_refused():
    intake = _intake()
    for bad in ("bad\ud800", "bad\x00x", "bad\u200bx"):
        with pytest.raises(CrmIntelligenceRejected):
            intake.deliver({**ITEM_A, "payload": {"x": bad}})


def test_shadow_identities_are_the_same_identity():
    store = SubscriptionStore()
    store.subscribe("caf\u00e9", ["pipeline"])
    assert store.allows("cafe\u0301", "pipeline") is True
    assert store.allows(" caf\u00e9 ", " pipeline ") is True
    with pytest.raises(CrmIntelligenceRejected):
        store.subscribe("cafe\u0301", ["churn"])
    # Case remains significant, as stated in the module docstring.
    assert store.allows("CAF\u00c9", "pipeline") is False


def test_direct_construction_cannot_forge_state():
    from cortex_upgrade.crm_intelligence import (
        CrmIntelligenceItem,
        DeliveryReceipt,
    )

    with pytest.raises(CrmIntelligenceRejected):
        CrmIntelligenceItem(
            event_id=_FAKE_CREDENTIAL, topic="pipeline",
            source="intelx://fixture/source-a",
            observed_at="2026-12-24T10:00:00Z", payload={},
        )
    with pytest.raises(CrmIntelligenceRejected):
        DeliveryReceipt(
            tenant_id="tenant-a", event_id="evt-a", topic="pipeline",
            source=_FAKE_CREDENTIAL, observed_at="junk",
        )
    item = CrmIntelligenceItem(
        event_id="evt-a", topic="pipeline",
        source="intelx://fixture/source-a",
        observed_at="2026-12-24T10:00:00Z",
        payload={"nested": {"x": 1}},
    )
    with pytest.raises(TypeError):
        item.payload["nested"]["x"] = 99


def test_payload_bounds_and_exact_types():
    intake = _intake()
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "payload": {"x": {1, 2}}})
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "payload": {"x": float("nan")}})
    deep = current = {}
    for _ in range(12):
        current["x"] = {}
        current = current["x"]
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "payload": deep})
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "payload": {"x": "y" * 5000}})


def test_unknown_fields_and_ambiguous_timestamp_refused():
    intake = _intake()
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({**ITEM_A, "tenant_id": "unlisted-tenant"})
    with pytest.raises(CrmIntelligenceRejected):
        intake.deliver({
            **ITEM_A,
            "observed_timestamp": "2026-12-24T12:00:00Z",
        })


def test_muse11_residual_variants_shadow():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        with pytest.raises(CrmIntelligenceRejected):
            SubscriptionStore().subscribe(bad, ["pipeline"])
    store = SubscriptionStore(); store.subscribe("secretary-1", ["pipeline"])
    store.subscribe("tenant-1", ["pipeline"])
    with pytest.raises(CrmIntelligenceRejected):
        store.subscribe("tenant_1", ["churn"])
