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
