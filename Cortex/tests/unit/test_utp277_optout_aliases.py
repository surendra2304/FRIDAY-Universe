"""UTP-277: opt-out alias suppression within tenant."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from cortex.decision.optout_aliases import plan_drafts

OPTED = {"contact_id": "c-opted", "tenant_id": "tenant-a",
         "email": "alias@example.invalid", "phone": "+10000000001",
         "opted_out": True}
EMAIL_ALIAS = {"contact_id": "c-email", "tenant_id": "tenant-a",
               "email": "alias@example.invalid",
               "phone": "+10000000002", "opted_out": False}
PHONE_ALIAS = {"contact_id": "c-phone", "tenant_id": "tenant-a",
               "email": "other@example.invalid",
               "phone": "+10000000001", "opted_out": False}
UNRELATED = {"contact_id": "c-ok", "tenant_id": "tenant-a",
             "email": "ok@example.invalid", "phone": "+10000000003",
             "opted_out": False}
OTHER_TENANT = {"contact_id": "c-other-tenant", "tenant_id": "tenant-b",
                "email": "alias@example.invalid",
                "phone": "+10000000001", "opted_out": False}
ALL = [OPTED, EMAIL_ALIAS, PHONE_ALIAS, UNRELATED, OTHER_TENANT]


def test_aliases_suppressed_opted_first():
    plan = plan_drafts(ALL)
    assert set(plan["suppressed"]) == {"c-opted", "c-email", "c-phone"}
    assert {d["contact_id"] for d in plan["drafts"]} == {
        "c-ok", "c-other-tenant"}


def test_aliases_suppressed_opted_last_row_order_irrelevant():
    plan = plan_drafts(list(reversed(ALL)))
    assert set(plan["suppressed"]) == {"c-opted", "c-email", "c-phone"}
    assert {d["contact_id"] for d in plan["drafts"]} == {
        "c-ok", "c-other-tenant"}


def test_unrelated_eligible_and_nothing_sent():
    plan = plan_drafts(ALL)
    assert plan["sent"] == 0
    assert all(d["draft_only"] and not d["sent"] for d in plan["drafts"])


def test_cross_tenant_not_suppressed():
    plan = plan_drafts([OPTED, OTHER_TENANT])
    assert plan["suppressed"] == ["c-opted"]
    assert [d["contact_id"] for d in plan["drafts"]] == ["c-other-tenant"]


def test_opted_out_without_identifiers_suppressed():
    plan = plan_drafts([
        {"contact_id": "o", "tenant_id": "t", "opted_out": True},
        {"contact_id": "a", "tenant_id": "t",
         "email": "a@x.invalid", "opted_out": False}])
    assert plan["suppressed"] == ["o"]
    assert [d["contact_id"] for d in plan["drafts"]] == ["a"]


def test_alias_case_whitespace_phone_separators_suppressed():
    contacts = [
        {"contact_id": "o", "tenant_id": "t",
         "email": "alias@example.invalid", "phone": "+1 555 0100",
         "opted_out": True},
        {"contact_id": "a", "tenant_id": "t",
         "email": " ALIAS@example.invalid "},
        {"contact_id": "b", "tenant_id": "t", "phone": "+1-555-0100"},
        {"contact_id": "c", "tenant_id": "u",
         "email": "alias@example.invalid"},
    ]
    out = plan_drafts(contacts)
    assert set(out["suppressed"]) == {"o", "a", "b"}
    assert [d["contact_id"] for d in out["drafts"]] == ["c"]


def test_padded_tenant_and_malformed_suppressed():
    out = plan_drafts([OPTED, {"contact_id": "x", "tenant_id": " tenant-a ", "email": "alias@example.invalid"}, None, {"tenant_id": "t"}, {"contact_id": "y", "tenant_id": "t", "opted_out": "false"}])
    assert "x" in out["suppressed"]
    assert [d["contact_id"] for d in out["drafts"]] == ["y"]



def test_m16_optout_truthy():
    from cortex.decision.optout_aliases import plan_drafts
    assert plan_drafts([{"tenant_id":"t","contact_id":"c","email":"a@x","opted_out":"false"}])["drafts"]


def _row(cid="a", tenant="t", email="a@x.invalid",
         phone="+1 555 010 0100", **kw):
    return {"contact_id": cid, "tenant_id": tenant, "email": email,
            "phone": phone, **kw}


def test_opted_out_true_string_and_one_fail_closed():
    for value in ("true", " TRUE ", 1, "yes"):
        out = plan_drafts([_row(opted_out=value),
                           _row(cid="b", phone="+1 555 010 0101")])
        assert set(out["suppressed"]) == {"a", "b"}, value
        assert out["drafts"] == []


def test_surrogate_oversized_credential_identities_never_echoed():
    secret = "sk-" + "a" * 24
    out = plan_drafts([
        _row(cid="ok"),
        _row(cid="s", tenant="t\ud800", email="s@x.invalid"),
        _row(cid="big", tenant="t" * 100000, email="big@x.invalid"),
        _row(cid=secret, email="c@x.invalid"),
        _row(cid="sec", tenant="sec ret", email="d@x.invalid"),
    ])
    assert [d["contact_id"] for d in out["drafts"]] == ["ok"]
    assert secret not in repr(out) and "sec ret" not in repr(out)
    assert "\ud800" not in repr(out)


def test_hostile_mapping_and_generator_fail_closed():
    class Bad(dict):
        def get(self, key, default=None):
            raise RuntimeError("caller-secret")

    def gen():
        yield _row()
        raise RuntimeError("caller-secret")

    out = plan_drafts([Bad(), _row(cid="ok", email="ok@x.invalid")])
    assert [d["contact_id"] for d in out["drafts"]] == ["ok"]
    assert out["suppressed"] == [None]
    out = plan_drafts(gen())
    assert out["drafts"] == [] and out["sent"] == 0
    assert "caller-secret" not in repr(out)


def test_country_code_and_extension_aliases_suppressed():
    out = plan_drafts([
        _row(opted_out=True),
        _row(cid="b", email="b@x.invalid", phone="555 010 0100"),
        _row(cid="c", email="c@x.invalid",
             phone="+1 (555) 010-0100 ext. 9"),
        _row(cid="d", email="d@x.invalid", phone="0015550100100"),
        _row(cid="e", tenant="u", email="e@x.invalid",
             phone="5550100100"),
    ])
    assert set(out["suppressed"]) == {"a", "b", "c", "d"}
    assert [d["contact_id"] for d in out["drafts"]] == ["e"]


def test_plus_tag_dot_and_fullwidth_email_aliases_suppressed():
    out = plan_drafts([
        _row(email="a.b@x.invalid", opted_out=True),
        _row(cid="b", email="ab+tag@x.invalid",
             phone="+1 555 010 0101"),
        _row(cid="c", email="ａ．ｂ＠ｘ.invalid",
             phone="+1 555 010 0102"),
        _row(cid="d", email="other@x.invalid",
             phone="+1 555 010 0103"),
    ])
    assert set(out["suppressed"]) == {"a", "b", "c"}
    assert [d["contact_id"] for d in out["drafts"]] == ["d"]


def test_duplicate_contact_id_flagged_and_suppressed():
    out = plan_drafts([
        _row(),
        _row(email="b@x.invalid", phone="+1 555 010 0101"),
        _row(cid="ok", email="ok@x.invalid",
             phone="+1 555 010 0102"),
        _row(tenant="u", email="u@x.invalid",
             phone="+1 555 010 0103"),
    ])
    assert out["issues"] == ["duplicate_contact_id"]
    assert set(out["suppressed"]) == {"a"}
    assert {d["contact_id"] for d in out["drafts"]} == {"ok", "a"}


def test_credential_email_and_invalid_identifier_suppressed():
    secret = "sk-" + "b" * 24 + "@x.invalid"
    out = plan_drafts([
        _row(cid="ok", email="ok@x.invalid"),
        _row(cid="c", email=secret),
        _row(cid="d", email="not-an-email"),
        _row(cid="e", email="e@x.invalid", phone="x" * 100),
    ])
    assert [d["contact_id"] for d in out["drafts"]] == ["ok"]
    assert secret not in repr(out)


def test_explicit_false_values_stay_eligible():
    for value in (False, 0, "false", "no", None):
        out = plan_drafts([_row(opted_out=value)])
        assert [d["contact_id"] for d in out["drafts"]] == ["a"], value


def test_m16_credential_separator_variants_never_drafted():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123", "xoxb_abc123", "eyJabc.def.ghi", "\u0301\u0302"):
        result = plan_drafts([_row(cid=bad)])
        assert result["drafts"] == [], bad
        assert bad not in _json.dumps(result), bad


def test_muse11_residual_variants_shadow():
    for bad in ("akia123","aiza123"):
        out=plan_drafts([{"tenant_id":"t1","contact_id":bad,"email":"a@example.com","opted_out":False}])
        assert out["drafts"]==[] and bad not in str(out)
    out=plan_drafts([{"tenant_id":"t1","contact_id":"secretary-1","email":"a@example.com","opted_out":False}])
    assert len(out["drafts"])==1
    out=plan_drafts([{"tenant_id":"t1","contact_id":"c-1","email":"a@example.com","opted_out":False},{"tenant_id":"t1","contact_id":"c_1","email":"b@example.com","opted_out":False}])
    assert out["drafts"]==[] and "duplicate_contact_id" in out["issues"]
