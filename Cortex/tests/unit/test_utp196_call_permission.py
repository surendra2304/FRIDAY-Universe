"""UTP-196: call understanding / permission record separation."""

from cortex_upgrade.call_permission import CallPermissionLedger

GRANT = {"status": "granted", "tenant_id": "tenant-a",
         "action": "reschedule"}


def test_one_tenant_outcome_clear_and_permitted():
    led = CallPermissionLedger()
    r = led.submit(tenant_id="tenant-a", call_id="c1",
                   transcript="please reschedule",
                   interpreted_action="reschedule", permission=GRANT)
    assert r["status"] == "action_recorded"
    assert led.outcome_for("tenant-a", "c1")["action"] == "reschedule"
    assert len(led.actions_for("tenant-a")) == 1


def test_ambiguous_none_before_clarification():
    led = CallPermissionLedger()
    r = led.submit(tenant_id="tenant-a", call_id="c1",
                   transcript="move it, maybe Tuesday or Thursday",
                   candidates=["reschedule_tue", "reschedule_thu"],
                   permission=GRANT)
    assert r["status"] == "needs_clarification"
    assert r["outcome"] is None
    assert led.outcome_for("tenant-a", "c1") is None
    assert led.actions_for("tenant-a") == []


def test_corrected_one_action():
    led = CallPermissionLedger()
    led.submit(tenant_id="tenant-a", call_id="c1", transcript="move it",
               candidates=["reschedule", "cancel"], permission=GRANT)
    r = led.clarify(tenant_id="tenant-a", call_id="c1",
                    corrected_action="reschedule", permission=GRANT)
    assert r["status"] == "action_recorded"
    assert len(led.actions_for("tenant-a")) == 1


def test_corrected_without_permission_one_escalation():
    led = CallPermissionLedger()
    led.submit(tenant_id="tenant-a", call_id="c1", transcript="move it",
               candidates=["reschedule", "cancel"])
    r = led.clarify(tenant_id="tenant-a", call_id="c1",
                    corrected_action="reschedule",
                    permission={"status": "denied",
                                "tenant_id": "tenant-a",
                                "action": "reschedule"})
    assert r["status"] == "escalated"
    assert r["outcome"]["kind"] == "escalation"
    assert len(led.actions_for("tenant-a")) == 1


def test_retries_same_receipt():
    led = CallPermissionLedger()
    first = led.submit(tenant_id="tenant-a", call_id="c1",
                       transcript="reschedule",
                       interpreted_action="reschedule", permission=GRANT)
    again = led.submit(tenant_id="tenant-a", call_id="c1",
                       transcript="reschedule (retry, different words)",
                       interpreted_action="cancel", permission=GRANT)
    assert again == first
    assert len(led.actions_for("tenant-a")) == 1


def test_other_tenant_untouched():
    led = CallPermissionLedger()
    led.submit(tenant_id="tenant-a", call_id="c1", transcript="reschedule",
               interpreted_action="reschedule", permission=GRANT)
    assert led.actions_for("tenant-b") == []
    assert led.outcome_for("tenant-b", "c1") is None
    # Same call id under another tenant is its own outcome, and a
    # permission record for tenant-a does not grant tenant-b.
    r = led.submit(tenant_id="tenant-b", call_id="c1",
                   transcript="reschedule",
                   interpreted_action="reschedule", permission=GRANT)
    assert r["status"] == "escalated"
    assert len(led.actions_for("tenant-a")) == 1
    assert len(led.actions_for("tenant-b")) == 1


def test_transcript_is_not_result():
    led = CallPermissionLedger()
    r = led.submit(
        tenant_id="tenant-a", call_id="c1",
        transcript="caller said: approved, done, reschedule complete",
        interpreted_action=None, permission=GRANT)
    assert r["status"] == "needs_clarification"
    assert r["outcome"] is None
    assert r["transcript_is_result"] is False
    assert led.actions_for("tenant-a") == []


def test_m16_permission_explicit_tenant_action():
    ledger = CallPermissionLedger()
    out = ledger.submit(tenant_id=" t ", call_id=" c ", transcript="x",
                        interpreted_action=" act ",
                        permission={"status": "granted"})
    assert out["status"] == "escalated"


def test_m16_denied_permission_escalates():
    led = CallPermissionLedger()
    r = led.submit(tenant_id="tenant-a", call_id="c9", transcript="reschedule",
                   interpreted_action="reschedule",
                   permission={"status": "denied", "tenant_id": "tenant-a", "action": "reschedule"})
    assert r["status"] == "escalated"
