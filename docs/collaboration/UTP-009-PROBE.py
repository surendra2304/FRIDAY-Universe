"""UTP-009 probe: exactly once, tenant isolation, ambiguity."""
import sys
sys.path.insert(0, "Cortex")
from cortex.decision.lead_followup import LeadFollowupStore

store = LeadFollowupStore()
store.create_lead(tenant_id="tenant-a", lead_id="lead-1",
                  spoken_name="Asha")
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
store.create_lead(tenant_id="tenant-a", lead_id="lead-2",
                  spoken_name="Asha")
checks.append(("ambiguous name clarification, no change",
               store.schedule_followup(tenant_id="tenant-a",
                                       event_id="evt-2",
                                       spoken_name="Asha", due_at=1000)
               ["status"] == "clarification_required"))
checks.append(("whitespace/huge-int typed",
               not store.schedule_followup(tenant_id=" ", event_id="e",
                                           spoken_name="Asha",
                                           due_at=10**400)["complete"]))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
