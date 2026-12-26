"""UTP-009: exactly one tenant-scoped follow-up, replay-safe."""

from cortex.decision.lead_followup import LeadFollowupStore


def _store():
    store = LeadFollowupStore()
    assert store.create_lead(tenant_id="tenant-a", lead_id="lead-1",
                             spoken_name="Asha")["complete"]
    return store


def test_exactly_one_followup_replay_and_tenant_isolation():
    store = _store()
    first = store.schedule_followup(tenant_id="tenant-a",
                                    event_id="evt-1",
                                    spoken_name="Asha", due_at=1000)
    replay = store.schedule_followup(tenant_id="tenant-a",
                                     event_id="evt-1",
                                     spoken_name="Asha", due_at=1000)
    assert first["complete"] and replay["replayed"] is True
    view_a = store.read_back(tenant_id="tenant-a")
    assert view_a["leads"] == ["lead-1"]
    assert len(view_a["followups"]) == 1
    assert view_a["followups"][0]["lead_id"] == "lead-1"
    view_b = store.read_back(tenant_id="tenant-b")
    assert view_b["leads"] == [] and view_b["followups"] == []


def test_ambiguous_spoken_name_changes_nothing():
    store = _store()
    store.create_lead(tenant_id="tenant-a", lead_id="lead-2",
                      spoken_name="Asha")
    result = store.schedule_followup(tenant_id="tenant-a",
                                     event_id="evt-2",
                                     spoken_name="Asha", due_at=1000)
    assert result["status"] == "clarification_required"
    assert result["complete"] is False
    assert store.read_back(tenant_id="tenant-a")["followups"] == []
    by_id = store.schedule_followup(tenant_id="tenant-a",
                                    event_id="evt-2", lead_id="lead-2",
                                    due_at=1000)
    assert by_id["complete"] and by_id["lead_id"] == "lead-2"


def test_whitespace_and_huge_int_rejected_typed():
    store = _store()
    for kw in (dict(tenant_id=" ", event_id="e", spoken_name="Asha",
                    due_at=1),
               dict(tenant_id="tenant-a", event_id=" ",
                    spoken_name="Asha", due_at=1),
               dict(tenant_id="tenant-a", event_id="e",
                    spoken_name=" ", due_at=1),
               dict(tenant_id="tenant-a", event_id="e",
                    spoken_name="Asha", due_at=10**400),
               dict(tenant_id="tenant-a", event_id="e",
                    spoken_name="Asha", due_at=float("nan"))):
        result = store.schedule_followup(**kw)
        assert result["complete"] is False, kw
    assert store.create_lead(tenant_id=" ", lead_id="x",
                             spoken_name="y")["complete"] is False
    assert store.read_back(tenant_id="tenant-a")["followups"] == []


def test_spoken_name_case_insensitive_and_ambiguous_case():
    store = _store()
    out = store.schedule_followup(tenant_id="tenant-a", event_id="evt-case",
                                  spoken_name="asha", due_at=1000)
    assert out["complete"] is True
    store.create_lead(tenant_id="tenant-a", lead_id="lead-2",
                      spoken_name="ASHA")
    amb = store.schedule_followup(tenant_id="tenant-a", event_id="evt-amb",
                                  spoken_name="Asha", due_at=1000)
    assert amb["status"] == "clarification_required"


def test_m16_far_future_due_rejected():
    store = LeadFollowupStore()
    store.create_lead(tenant_id="t", lead_id="l", spoken_name="A")
    out = store.schedule_followup(tenant_id="t", event_id="e", lead_id="l",
                                  due_at=99999999999)
    assert out["complete"] is False


def test_m16_replay_event_other_tenant_isolated():
    store = _store()
    store.create_lead(tenant_id="tenant-b", lead_id="lead-1", spoken_name="Asha")
    a = store.schedule_followup(tenant_id="tenant-a", event_id="evt-x", spoken_name="Asha", due_at=1000)
    b = store.schedule_followup(tenant_id="tenant-b", event_id="evt-x", spoken_name="Asha", due_at=1000)
    assert a["complete"] and b["complete"] and b.get("replayed") is not True
    assert len(store.read_back(tenant_id="tenant-b")["followups"]) == 1
