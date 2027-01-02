"""UTP-050: clarify same-name CRM reschedule before writing."""
import pytest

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
    assert replay["status"] == "duplicate" and replay["writes"] == 0
    assert store.write_count == 1
    unknown = store.request_reschedule(tenant_id="tenant-a", name="Nobody",
                                       new_time="2026-12-26T10:00", request_id="req-2")
    assert unknown["status"] == "unresolved" and store.write_count == 1


def test_m16_padded_name():
    s = CrmRescheduleStore()
    s.add_lead("t", "1", "Ann", "2026-12-25T10:00")
    r = s.request_reschedule(tenant_id="t", name=" Ann ",
                             new_time="2026-12-26T10:00", request_id="r")
    assert r["status"] == "updated"


def test_m16_syntax_and_validation():
    s = _store()
    with pytest.raises(ValueError):
        s.add_lead("tenant-a", "lead-1", "Asha", "2026-12-25T10:00")
    r = s.request_reschedule(tenant_id="tenant-a", name="Asha", lead_id="lead-1",
                             new_time=None, request_id="req-x")
    assert r["status"] == "unresolved" and s.write_count == 0


def test_replay_is_work_scoped_conflict_never_silent_duplicate():
    s = _store()
    s.request_reschedule(tenant_id="tenant-a", name="Asha", lead_id="lead-1",
                         new_time="2026-12-26T10:00", request_id="req-1")
    for kwargs in (
        # different lead, different time, different name, omitted lead
        dict(name="Asha", lead_id="lead-2", new_time="2026-12-26T10:00"),
        dict(name="Asha", lead_id="lead-1", new_time="2026-12-27T10:00"),
        dict(name="Other", lead_id="lead-1", new_time="2026-12-26T10:00"),
        dict(name="Asha", new_time="2026-12-26T10:00"),
    ):
        r = s.request_reschedule(tenant_id="tenant-a", request_id="req-1", **kwargs)
        assert r == {"status": "conflict", "writes": 0}
    assert s.write_count == 1
    assert s.get_lead("tenant-a", "lead-2")["follow_up_at"] == "2026-12-25T11:00"
    # Same request_id in another tenant is independent work.
    r = s.request_reschedule(tenant_id="tenant-b", name="Asha", lead_id="lead-9",
                             new_time="2026-12-26T10:00", request_id="req-1")
    assert r["status"] == "updated" and s.write_count == 2


def test_junk_control_and_credential_values_refused_never_stored():
    s = _store()
    secret = "sk-" + "x" * 24
    for i, bad_time in enumerate(
            ("junk", "y", "2026-13-40T99:99", "2026-12-26T10:00\x00",
             "2026-12-26\nT10:00", secret, " 2026-12-26T10:00 ")):
        r = s.request_reschedule(tenant_id="tenant-a", name="Asha",
                                 lead_id="lead-1", new_time=bad_time,
                                 request_id=f"req-bad-{i}")
        assert r["status"] == "unresolved" and secret not in str(r)
    r = s.request_reschedule(tenant_id="tenant-a", name="Asha", lead_id="lead-1",
                             new_time="2026-12-26T10:00", request_id=secret)
    assert r["status"] == "unresolved" and secret not in str(r)
    assert all(secret not in str(key) for key in s._CrmRescheduleStore__processed)
    assert s.write_count == 0
    assert s.get_lead("tenant-a", "lead-1")["follow_up_at"] == "2026-12-25T10:00"
    with pytest.raises(ValueError):
        s.add_lead("tenant-a", "lead-3", "Asha", "not-a-time")


def test_padded_identity_unresolved_case_shadow_distinct():
    s = _store()
    s.add_lead("tenant-a", "lead-3", "asha", "2026-12-25T13:00")
    for kwargs in (
        dict(tenant_id=" tenant-a ", name="Asha", lead_id="lead-1"),
        dict(tenant_id="tenant-a", name="Asha", lead_id=" lead-1 "),
        dict(tenant_id="tenant-a", name="Asha", lead_id="lead-1",
             request_id=" req-pad "),
    ):
        kwargs.setdefault("request_id", "req-pad")
        r = s.request_reschedule(new_time="2026-12-26T10:00", **kwargs)
        assert r["status"] == "unresolved"
    # Case-variant name is distinct: "asha" matches only lead-3.
    r = s.request_reschedule(tenant_id="tenant-a", name="asha",
                             new_time="2026-12-26T10:00", request_id="req-case")
    assert r["status"] == "updated" and r["lead_id"] == "lead-3"
    # Padded name still strip-matches (clarification over the two Asha).
    r = s.request_reschedule(tenant_id="tenant-a", name="  Asha  ",
                             new_time="2026-12-26T10:00", request_id="req-padname")
    assert r["status"] == "clarification_required"
    assert set(r["candidate_lead_ids"]) == {"lead-1", "lead-2"}


def test_bounds_and_write_count_read_only():
    s = _store()
    with pytest.raises(AttributeError):
        s.write_count = 999
    assert s.write_count == 0
    for i in range(1000):
        r = s.request_reschedule(tenant_id="tenant-a", name="Asha",
                                 lead_id="lead-1",
                                 new_time="2026-12-26T10:00",
                                 request_id=f"req-{i}")
        assert r["status"] == "updated"
    r = s.request_reschedule(tenant_id="tenant-a", name="Asha", lead_id="lead-1",
                             new_time="2026-12-26T10:00", request_id="req-new")
    assert r == {"status": "capacity_exceeded", "writes": 0}
    replay = s.request_reschedule(tenant_id="tenant-a", name="Asha",
                                  lead_id="lead-1",
                                  new_time="2026-12-26T10:00", request_id="req-0")
    assert replay["status"] == "duplicate"
    full = CrmRescheduleStore()
    for i in range(1000):
        full.add_lead("t", f"lead-{i}", "Asha", "2026-12-25T10:00")
    with pytest.raises(ValueError):
        full.add_lead("t", "lead-over", "Asha", "2026-12-25T10:00")


def test_hostile_and_forged_inputs_typed_never_echoed():
    class Evil(str):
        def strip(self, *a):
            raise RuntimeError("caller text must not leak")

    s = _store()
    for kwargs in (
        dict(tenant_id=Evil("tenant-a"), name="Asha", lead_id="lead-1"),
        dict(tenant_id="tenant-a", name=Evil("Asha"), lead_id="lead-1"),
        dict(tenant_id="tenant-a", name="Asha", lead_id=Evil("lead-1")),
        dict(tenant_id="tenant-a", name="\ud800Asha", lead_id="lead-1"),
        dict(tenant_id="t" * 1_000_000, name="Asha", lead_id="lead-1"),
    ):
        r = s.request_reschedule(new_time="2026-12-26T10:00",
                                 request_id="req-evil", **kwargs)
        assert r["status"] == "unresolved"
    assert s.get_lead(["tenant-a"], "lead-1") is None
    assert s.get_lead("tenant-a", {"lead": 1}) is None
    # Forged stored record is excluded, never served or written.
    s._CrmRescheduleStore__leads[("tenant-a", "lead-1")]["follow_up_at"] = float("inf")
    assert s.get_lead("tenant-a", "lead-1") is None
    r = s.request_reschedule(tenant_id="tenant-a", name="Asha", lead_id="lead-1",
                             new_time="2026-12-26T10:00", request_id="req-forge")
    assert r["status"] == "unresolved" and s.write_count == 0


def test_m16_non_ascii_identity_rejected():
    from cortex_api.crm_reschedule import _valid_identity

    assert _valid_identity("caf\u00e9") is False


def test_muse11_residual_variants_shadow_private():
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","aiza123","xoxb.123"):
        s=CrmRescheduleStore()
        with pytest.raises(ValueError):
            s.add_lead("t1",bad,"Alice","2027-01-01")
    s=CrmRescheduleStore(); s.add_lead("t1","secretary-1","Alice","2027-01-01")
    assert s.get_lead("t1","secretary-1") is not None
    s=CrmRescheduleStore(); s.add_lead("t-1","l-1","Alice","2027-01-01")
    assert s.get_lead("t_1","l.1") is not None
    try:
        s._leads={}; raise AssertionError("forge")
    except AttributeError:
        pass


def test_credential_synonym_leet_compounds_refused_benign_kept():
    cohort = ("passphrase", "passcode", "otp", "pin-code", "authcode",
              "access-code", "login-code", "masterkey", "vaultkey",
              "s3cr3t", "t0ken", "p4ssword", "cr3dential",
              "secretvalue", "otpcode", "sessionid", "thesecret")
    for bad in cohort:
        s = CrmRescheduleStore()
        with pytest.raises(ValueError) as exc:
            s.add_lead("t1", bad, "Alice", "2027-01-01")
        assert bad not in str(exc.value)
        with pytest.raises(ValueError):
            s.add_lead(bad, "lead-1", "Alice", "2027-01-01")
        r = _store().request_reschedule(
            tenant_id="tenant-a", name="Asha",
            new_time="2027-01-02T10:00", request_id=bad)
        assert r["status"] == "unresolved" and bad not in str(r)
    for benign in ("secretary-1", "monkey-1", "task-1", "risk-1",
                   "tokenizer-1", "keyboard-1", "author-1"):
        s = CrmRescheduleStore()
        s.add_lead("t1", benign, "Alice", "2027-01-01")
        assert s.get_lead("t1", benign) is not None
