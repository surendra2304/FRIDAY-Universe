"""UTP-009 probe: exactly once, tenant isolation, ambiguity, residuals."""
import sys
sys.path.insert(0, "Cortex")
from cortex.decision.lead_followup import LeadFollowupStore

store = LeadFollowupStore()
store.create_lead(tenant_id="tenant-a", lead_id="lead-1",
                  spoken_name="Asha")
store.create_lead(tenant_id="tenant-a", lead_id="lead-2",
                  spoken_name="Ravi")
checks = []
r = store.schedule_followup(tenant_id="tenant-a", event_id="evt-1",
                            spoken_name="Asha", due_at=1000)
store.schedule_followup(tenant_id="tenant-a", event_id="evt-1",
                        spoken_name="Asha", due_at=1000)
checks.append(("exactly one follow-up after replay",
               len(store.read_back(tenant_id="tenant-a")
                   ["followups"]) == 1))
checks.append(("unrelated tenant sees nothing",
               store.read_back(tenant_id="tenant-b")
               == {"status": "ok", "leads": [], "followups": []}))
checks.append(("conflicting replay signalled",
               store.schedule_followup(tenant_id="tenant-a",
                                       event_id="evt-1", lead_id="lead-2",
                                       due_at=1000)["status"] == "conflict"))
checks.append(("lead/name mismatch conflict",
               store.schedule_followup(tenant_id="tenant-a",
                                       event_id="evt-m", lead_id="lead-1",
                                       spoken_name="Ravi",
                                       due_at=1000)["status"] == "conflict"))
store.create_lead(tenant_id="tenant-a", lead_id="lead-3",
                  spoken_name="Ａｓｈａ")
checks.append(("fullwidth duplicate ambiguous, no change",
               store.schedule_followup(tenant_id="tenant-a",
                                       event_id="evt-2",
                                       spoken_name="Asha", due_at=1000)
               ["status"] == "clarification_required"))
checks.append(("whitespace/huge-int typed",
               not store.schedule_followup(tenant_id=" ", event_id="e",
                                           spoken_name="Asha",
                                           due_at=10**400)["complete"]))
checks.append(("1M-char tenant refused",
               not store.create_lead(tenant_id="x" * 1000000,
                                     lead_id="l",
                                     spoken_name="N")["complete"]))


class Hostile(str):
    def strip(self, *a, **k):
        raise RuntimeError("boom")


checks.append(("hostile strip refused typed",
               not store.create_lead(tenant_id=Hostile("tenant-a"),
                                     lead_id="x",
                                     spoken_name="N")["complete"]))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
