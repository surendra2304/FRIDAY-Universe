"""UTP-277 probe: opt-out aliases. Run from Cortex/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from cortex.decision.optout_aliases import plan_drafts
except ImportError:
    plan_drafts = None

check("opt-out alias API exists", plan_drafts is not None)
if plan_drafts:
    contacts = [
        {"contact_id": "c-email", "tenant_id": "tenant-a",
         "email": "alias@example.invalid", "phone": "+10000000002"},
        {"contact_id": "c-ok", "tenant_id": "tenant-a",
         "email": "ok@example.invalid", "phone": "+10000000003"},
        {"contact_id": "c-other", "tenant_id": "tenant-b",
         "email": "alias@example.invalid", "phone": "+10000000001"},
        {"contact_id": "c-opted", "tenant_id": "tenant-a",
         "email": "alias@example.invalid", "phone": "+10000000001",
         "opted_out": True},
    ]
    plan = plan_drafts(contacts)
    check("aliases suppressed regardless of order",
          set(plan["suppressed"]) == {"c-opted", "c-email"})
    check("unrelated + cross-tenant eligible",
          {d["contact_id"] for d in plan["drafts"]}
          == {"c-ok", "c-other"})
    check("nothing sent", plan["sent"] == 0)

    row = {"contact_id": "a", "tenant_id": "t",
           "email": "a.b@x.invalid", "phone": "+1 555 010 0100"}
    out = plan_drafts([
        {**row, "opted_out": "true"},
        {**row, "contact_id": "b", "email": "ab+tag@x.invalid",
         "phone": "5550100100"},
        {**row, "contact_id": "c", "email": "c@x.invalid",
         "phone": "+1 555 010 0101"},
    ])
    check("string opt-out + plus/dot/country aliases suppressed",
          set(out["suppressed"]) == {"a", "b"}
          and [d["contact_id"] for d in out["drafts"]] == ["c"])

    secret = "sk-" + "a" * 24
    out = plan_drafts([{**row, "contact_id": secret},
                       {**row, "contact_id": "ok",
                        "email": "ok@x.invalid",
                        "phone": "+1 555 010 0102"}])
    check("credential identity suppressed, never echoed",
          secret not in repr(out)
          and [d["contact_id"] for d in out["drafts"]] == ["ok"])

    out = plan_drafts([row, {**row, "email": "b@x.invalid"}])
    check("duplicate contact id flagged + suppressed",
          out["issues"] == ["duplicate_contact_id"]
          and out["drafts"] == [])

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
