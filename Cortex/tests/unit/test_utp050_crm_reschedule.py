"""UTP-050: clarify same-name CRM reschedule before writing."""
from cortex_api.crm_reschedule import CrmRescheduleStore


def _store():
    store = CrmRescheduleStore()
    store.add_lead("tenant-a", "lead-1", "Asha", "2026-12-25T10:00")
    store.add_lead("tenant-a", "lead-2", "Asha", "2026-12-25T11:00")
    store.add_lead("tenant-b", "lead-9", "Asha", "2026-12-25T12:00")
    return store


def test_ambiguous_name_zero_writes_then_clarified_one_update():
    store = _store()
    r1 = store.request_reschedule(tenant_id="tenant-a", name="Asha",
                                  new_time="2026-12-26T10:00", request_id="req-1")
    assert r1["status"] == "clarification_required"
    assert set(r1["candidate_lead_ids"]) == {"lead-1", "lead-2"}
    assert store.write_count == 0
    r2 = store.request_reschedule(tenant_id="tenant-a", name="Asha",
                                  lead_id="lead-2",
                                  new_time="2026-12-26T10:00", request_id="req-1")
    assert r2["status"] == "updated" and store.write_count == 1
    assert store.get_lead("tenant-a", "lead-2")["follow_up_at"] == "2026-12-26T10:00"
    assert store.get_lead("tenant-a", "lead-1")["follow_up_at"] == "2026-12-25T10:00"
    assert store.get_lead("tenant-b", "lead-9")["follow_up_at"] == "2026-12-25T12:00"


def test_replay_no_additional_update_unknown_unresolved():
    store = _store()
    store.request_reschedule(tenant_id="tenant-a", name="Asha", lead_id="lead-2",
                             new_time="2026-12-26T10:00", request_id="req-1")
    replay = store.request_reschedule(tenant_id="tenant-a", name="Asha",
                                      lead_id="lead-2",
                                      new_time="2026-12-26T10:00", request_id="req-1")
    assert replay["status"] == "duplicate" and store.write_count == 1
    unknown = store.request_reschedule(tenant_id="tenant-a", name="Nobody",
                                       new_time="2026-12-26T10:00", request_id="req-2")
    assert unknown["status"] == "unresolved" and store.write_count == 1


def test_m16_padded_name():
    from cortex_api.crm_reschedule import CrmRescheduleStore
    s=CrmRescheduleStore(); s.add_lead("t","1","Ann","x")
    assert s.request_reschedule(tenant_id="t",name=" Ann ",new_time="y",request_id="r")["status"]=="updated"


def test_m16_syntax_and_validation():
    import pytest
    s = _store()
    with pytest.raises(ValueError):
        s.add_lead("tenant-a", "lead-1", "Asha", "x")
    r = s.request_reschedule(tenant_id="tenant-a", name="Asha", lead_id="lead-1",
                             new_time=None, request_id="req-x")
    assert r["status"] == "unresolved" and s.write_count == 0


def test_m16_ambiguous_never_writes():
    store = _store()
    result = store.request_reschedule(
        tenant_id="tenant-a", name="Asha",
        new_time="2026-12-27T10:00", request_id="req-amb")
    assert result["status"] == "clarification_required"
    assert store.write_count == 0
