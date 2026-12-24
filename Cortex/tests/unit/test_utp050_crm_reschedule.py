"""UTP-050: same-name CRM reschedule clarifies before writing."""

from datetime import datetime, timezone

from cortex_api.crm_reschedule import CrmRescheduleService, LeadFollowUp

T0 = datetime(2026, 12, 24, 10, 0, tzinfo=timezone.utc)
T1 = datetime(2026, 12, 25, 11, 30, tzinfo=timezone.utc)
T2 = datetime(2026, 12, 26, 9, 0, tzinfo=timezone.utc)


def make_service() -> CrmRescheduleService:
    return CrmRescheduleService(
        [
            LeadFollowUp("tenant-a", "lead-1", "Asha Rao", T0),
            LeadFollowUp("tenant-a", "lead-2", "asha  rao", T0),
            LeadFollowUp("tenant-b", "lead-9", "Asha Rao", T0),
        ]
    )


def test_same_name_without_clarification_writes_nothing():
    svc = make_service()
    receipt = svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1"
    )
    assert receipt.status == "clarification_required"
    assert receipt.writes == 0
    assert receipt.candidate_lead_ids == ["lead-1", "lead-2"]
    assert svc.write_log == []
    assert svc.get("tenant-a", "lead-1").follow_up_at == T0
    assert svc.get("tenant-a", "lead-2").follow_up_at == T0


def test_clarified_request_updates_exactly_one_lead():
    svc = make_service()
    svc.request_reschedule(tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1")
    receipt = svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1", lead_id="lead-2"
    )
    assert receipt.status == "updated"
    assert receipt.writes == 1
    assert receipt.lead_id == "lead-2"
    assert svc.get("tenant-a", "lead-2").follow_up_at == T1
    assert svc.get("tenant-a", "lead-1").follow_up_at == T0
    assert svc.get("tenant-b", "lead-9").follow_up_at == T0
    assert len(svc.write_log) == 1


def test_replay_same_request_id_creates_no_additional_update():
    svc = make_service()
    svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1", lead_id="lead-1"
    )
    replay = svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1", lead_id="lead-1"
    )
    assert replay.status == "updated"
    assert replay.writes == 0
    assert len(svc.write_log) == 1
    assert svc.get("tenant-a", "lead-1").follow_up_at == T1


def test_replay_with_different_parameters_is_conflict_without_write():
    svc = make_service()
    svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1", lead_id="lead-1"
    )
    conflict = svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=T2, request_id="req-1", lead_id="lead-2"
    )
    assert conflict.status == "conflict"
    assert conflict.writes == 0
    assert len(svc.write_log) == 1
    assert svc.get("tenant-a", "lead-2").follow_up_at == T0


def test_lead_id_outside_tenant_candidates_writes_nothing():
    svc = make_service()
    receipt = svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-2", lead_id="lead-9"
    )
    assert receipt.status == "clarification_required"
    assert receipt.writes == 0
    assert svc.write_log == []
    assert svc.get("tenant-b", "lead-9").follow_up_at == T0


def test_unique_name_updates_without_clarification_and_unknown_name_does_not():
    svc = CrmRescheduleService([LeadFollowUp("tenant-a", "lead-1", "Meera", T0)])
    ok = svc.request_reschedule(tenant_id="tenant-a", name="meera", new_time=T1, request_id="r1")
    assert ok.status == "updated" and ok.writes == 1
    missing = svc.request_reschedule(
        tenant_id="tenant-a", name="Nobody", new_time=T1, request_id="r2"
    )
    assert missing.status == "not_found" and missing.writes == 0
    assert len(svc.write_log) == 1


def test_invalid_inputs_write_nothing():
    svc = make_service()
    naive = svc.request_reschedule(
        tenant_id="tenant-a", name="Asha Rao", new_time=datetime(2026, 12, 25), request_id="r3",
        lead_id="lead-1",
    )
    assert naive.status == "invalid" and naive.writes == 0
    blank = svc.request_reschedule(tenant_id="", name="Asha Rao", new_time=T1, request_id="r4")
    assert blank.status == "invalid" and blank.writes == 0
    assert svc.write_log == []
