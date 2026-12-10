"""Privacy and draft-only checks with owned synthetic contact records."""
from __future__ import annotations

import unittest

from cortex_api.real_business_operations import BusinessOperationsEngine


NOW = 1_794_300_000.0


def lead(key, tenant="fixture-org", **fields):
    return {"id": key, "tenant_id": tenant, "name": "Owned Fixture", "source": "local",
            "status": "new", "owner": "fixture-reviewer", "interest": "a sample card",
            "updated_at": NOW - 60, **fields}


class OptOutAliasReview(unittest.TestCase):
    def test_an_explicit_opt_out_suppresses_matching_drafts_in_both_orders(self):
        a = lead("alpha", email=" Demo@fixture.invalid ", phone="000-fixture-1", opted_out=True)
        b = lead("beta", email="demo@fixture.invalid")
        c = lead("gamma", phone="000-fixture-1")
        for order in ([a, b, c], [c, b, a]):
            with self.subTest(first=order[0]["id"]):
                result = BusinessOperationsEngine().review_leads(order, NOW)
                self.assertEqual(result["mode"], "draft_only")
                self.assertEqual(result["leads"], [])
                self.assertEqual({r["id"] for r in result["excluded"]}, {"alpha", "beta", "gamma"})

    def test_same_contact_label_in_another_tenant_does_not_receive_the_first_tenants_state(self):
        denied = lead("denied", email="sample@fixture.invalid", do_not_contact=True)
        independent = lead("independent", tenant="another-owned-fixture", email="sample@fixture.invalid")
        result = BusinessOperationsEngine().review_leads([independent, denied], NOW)
        self.assertEqual([r["record_id"] for r in result["leads"]], ["independent"])
        self.assertTrue(result["leads"][0]["draft"])
        self.assertEqual(result["excluded"], [{"id": "denied", "reason": "opted_out"}])

    def test_unrelated_allowed_record_still_gets_a_draft_and_never_sends(self):
        denied = lead("denied", phone="000-different", opted_out=True)
        allowed = lead("allowed", phone="000-allowed")
        result = BusinessOperationsEngine().review_leads([denied, allowed], NOW)
        self.assertEqual(result["mode"], "draft_only")
        self.assertEqual([r["record_id"] for r in result["leads"]], ["allowed"])
        self.assertEqual(result["leads"][0]["next_action"], "Review draft before sending")
