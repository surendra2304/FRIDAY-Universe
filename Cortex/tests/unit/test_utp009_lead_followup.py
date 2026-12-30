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


# --- Residual regressions (verdict 8075005084) ---

def test_conflicting_replay_signalled_and_changes_nothing():
    store = _store()
    store.create_lead(tenant_id="tenant-a", lead_id="lead-2",
                      spoken_name="Ravi")
    first = store.schedule_followup(tenant_id="tenant-a", event_id="evt-1",
                                    lead_id="lead-1", due_at=1000)
    assert first["complete"]
    for kw in (dict(lead_id="lead-2", due_at=1000),
               dict(lead_id="lead-1", due_at=2000),
               dict(spoken_name="Ravi", due_at=1000)):
        out = store.schedule_followup(tenant_id="tenant-a",
                                      event_id="evt-1", **kw)
        assert out["status"] == "conflict", kw
        assert out["complete"] is False
    same = store.schedule_followup(tenant_id="tenant-a", event_id="evt-1",
                                   spoken_name="Asha", due_at=1000)
    assert same["complete"] and same["replayed"] is True
    followups = store.read_back(tenant_id="tenant-a")["followups"]
    assert len(followups) == 1 and followups[0]["lead_id"] == "lead-1"
    assert followups[0]["due_at"] == 1000


def test_lead_id_spoken_name_mismatch_conflict():
    store = _store()
    store.create_lead(tenant_id="tenant-a", lead_id="lead-2",
                      spoken_name="Ravi")
    out = store.schedule_followup(tenant_id="tenant-a", event_id="evt-m",
                                  lead_id="lead-1", spoken_name="Ravi",
                                  due_at=1000)
    assert out["status"] == "conflict" and out["complete"] is False
    assert store.read_back(tenant_id="tenant-a")["followups"] == []
    ok = store.schedule_followup(tenant_id="tenant-a", event_id="evt-m",
                                 lead_id="lead-1", spoken_name="asha",
                                 due_at=1000)
    assert ok["complete"] and ok["lead_id"] == "lead-1"


def test_fullwidth_and_combining_names_are_ambiguous():
    store = LeadFollowupStore()
    store.create_lead(tenant_id="t", lead_id="a", spoken_name="Ａｓｈａ")
    store.create_lead(tenant_id="t", lead_id="b", spoken_name="Asha")
    out = store.schedule_followup(tenant_id="t", event_id="e",
                                  spoken_name="Asha", due_at=1)
    assert out["status"] == "clarification_required"
    assert store.read_back(tenant_id="t")["followups"] == []
    store2 = LeadFollowupStore()
    store2.create_lead(tenant_id="t", lead_id="a", spoken_name="José")
    store2.create_lead(tenant_id="t", lead_id="b", spoken_name="José")
    out2 = store2.schedule_followup(tenant_id="t", event_id="e",
                                    spoken_name="José", due_at=1)
    assert out2["status"] == "clarification_required"
    # Fullwidth spelling still resolves a unique lead.
    store3 = LeadFollowupStore()
    store3.create_lead(tenant_id="t", lead_id="a", spoken_name="Ａｓｈａ")
    out3 = store3.schedule_followup(tenant_id="t", event_id="e",
                                    spoken_name="Asha", due_at=1)
    assert out3["complete"] and out3["lead_id"] == "a"


def test_oversized_and_hostile_identities_refused_typed():
    store = _store()
    huge = "x" * 1000000
    assert store.create_lead(tenant_id=huge, lead_id="l",
                             spoken_name="N")["complete"] is False
    assert store.create_lead(tenant_id="t", lead_id=huge,
                             spoken_name="N")["complete"] is False
    assert store.schedule_followup(tenant_id=huge, event_id="e",
                                   lead_id="lead-1",
                                   due_at=1)["complete"] is False
    assert store.read_back(tenant_id=huge)["status"] == "invalid_request"

    class Hostile(str):
        def strip(self, *a, **k):
            raise RuntimeError("boom")

    for kw in (dict(tenant_id=Hostile("tenant-a"), lead_id="x",
                    spoken_name="N"),
               dict(tenant_id="tenant-a", lead_id=Hostile("x"),
                    spoken_name="N"),
               dict(tenant_id="tenant-a", lead_id="x",
                    spoken_name=Hostile("N"))):
        assert store.create_lead(**kw)["complete"] is False
    out = store.schedule_followup(tenant_id=Hostile("tenant-a"),
                                  event_id="e", lead_id="lead-1", due_at=1)
    assert out["complete"] is False
    assert store.read_back(tenant_id="tenant-a")["leads"] == ["lead-1"]


def test_credential_shaped_identity_refused_never_echoed():
    store = LeadFollowupStore()
    secret = "sk-" + "a1" * 20
    out = store.create_lead(tenant_id=secret, lead_id="l", spoken_name="N")
    assert out["complete"] is False and secret not in repr(out)
    out = store.create_lead(tenant_id="t", lead_id=secret, spoken_name="N")
    assert out["complete"] is False and secret not in repr(out)
    assert store.read_back(tenant_id=secret)["leads"] == []
    # Benign lookalike still works.
    ok = store.create_lead(tenant_id="secretary-1", lead_id="lead-1",
                           spoken_name="Asha")
    assert ok["complete"] is True


def test_surrogate_control_and_invalid_selector_fail_closed():
    store = _store()
    assert store.create_lead(tenant_id="\ud800t", lead_id="l",
                             spoken_name="N")["complete"] is False
    assert store.create_lead(tenant_id="t\x00x", lead_id="l",
                             spoken_name="N")["complete"] is False
    # Supplied-but-invalid selector must not fall through to the other.
    out = store.schedule_followup(tenant_id="tenant-a", event_id="e",
                                  lead_id=" ", spoken_name="Asha",
                                  due_at=1)
    assert out["complete"] is False
    out = store.schedule_followup(tenant_id="tenant-a", event_id="e",
                                  lead_id="lead-1", spoken_name=" ",
                                  due_at=1)
    assert out["complete"] is False
    assert store.read_back(tenant_id="tenant-a")["followups"] == []


def test_m16_credential_variants_never_created():
    import json as _json
    store = LeadFollowupStore()
    for bad in ("%74oken", "key", "auth", "pwd", "\u0301\u0302"):
        result = store.create_lead(tenant_id="t1", lead_id=bad, spoken_name="Ann")
        assert result["status"] != "created", bad
        assert bad not in _json.dumps(result), bad


def test_m16_separator_double_percent_homoglyph_secret_refused():
    import json as _json
    store = LeadFollowupStore()
    for bad in ("s.e.c.r.e.t-1", "%2573ecret-1", "s\u0435cret-1", "secret1", "token1"):
        result = store.create_lead(tenant_id="t1", lead_id=bad, spoken_name="Ann")
        assert result["complete"] is False, bad
        assert bad not in _json.dumps(result), bad


def test_muse11_residual_variants_shadow():
    for bad in ("akia123","aiza123","sk-ab1"):
        out=LeadFollowupStore().create_lead(tenant_id="t1",lead_id=bad,spoken_name="Ana")
        assert out["status"]=="invalid_request" and bad not in str(out)
    s=LeadFollowupStore()
    assert s.create_lead(tenant_id="t1",lead_id="secretary-1",spoken_name="Ana")["status"]=="created"
    s=LeadFollowupStore()
    s.create_lead(tenant_id="t1",lead_id="lead-1",spoken_name="Ana")
    s.create_lead(tenant_id="t1",lead_id="lead_1",spoken_name="Ana")
    assert s.read_back(tenant_id="t1")["leads"]==["lead-1"]
