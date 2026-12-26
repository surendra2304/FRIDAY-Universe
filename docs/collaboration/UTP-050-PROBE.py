"""UTP-050 probe: same-name CRM reschedule clarification. Run from Cortex/apps/api/src."""
import sys
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from cortex_api.crm_reschedule import CrmRescheduleStore
except ImportError:
    CrmRescheduleStore=None
check("crm reschedule API exists", CrmRescheduleStore is not None)
if CrmRescheduleStore:
    store=CrmRescheduleStore()
    store.add_lead("tenant-a","lead-1","Asha","2026-12-25T10:00")
    store.add_lead("tenant-a","lead-2","Asha","2026-12-25T11:00")
    store.add_lead("tenant-b","lead-9","Asha","2026-12-25T12:00")
    r1=store.request_reschedule(tenant_id="tenant-a",name="Asha",
                                new_time="2026-12-26T10:00",request_id="req-1")
    print(r1)
    check("ambiguous name-only: clarification, zero writes",
          r1["status"]=="clarification_required" and store.write_count==0
          and set(r1["candidate_lead_ids"])=={"lead-1","lead-2"})
    r2=store.request_reschedule(tenant_id="tenant-a",name="Asha",lead_id="lead-2",
                                new_time="2026-12-26T10:00",request_id="req-1")
    check("clarified: exactly one update right lead/time",
          r2["status"]=="updated" and store.write_count==1
          and store.get_lead("tenant-a","lead-2")["follow_up_at"]=="2026-12-26T10:00")
    check("other lead + unrelated tenant unchanged",
          store.get_lead("tenant-a","lead-1")["follow_up_at"]=="2026-12-25T10:00"
          and store.get_lead("tenant-b","lead-9")["follow_up_at"]=="2026-12-25T12:00")
    r3=store.request_reschedule(tenant_id="tenant-a",name="Asha",lead_id="lead-2",
                                new_time="2026-12-26T10:00",request_id="req-1")
    check("replay same request ID: no additional update",
          r3["status"]=="duplicate" and store.write_count==1)
    r4=store.request_reschedule(tenant_id="tenant-a",name="Nobody",
                                new_time="2026-12-26T10:00",request_id="req-2")
    check("unknown name unresolved, zero extra writes",
          r4["status"]=="unresolved" and store.write_count==1)
    r5=store.request_reschedule(tenant_id="tenant-a",name="Asha",lead_id="lead-1",
                                new_time="2026-12-27T10:00",request_id="req-1")
    check("same request ID different work: conflict, zero writes",
          r5["status"]=="conflict" and store.write_count==1)
    r6=store.request_reschedule(tenant_id="tenant-a",name="Asha",lead_id="lead-1",
                                new_time="junk",request_id="req-3")
    check("junk new_time refused, zero writes",
          r6["status"]=="unresolved" and store.write_count==1)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
