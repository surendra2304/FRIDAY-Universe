"""UTP-050 probe: same-name CRM reschedule clarifies before writing.

Run from repo root: python3 docs/collaboration/UTP-050-PROBE.py
Disposable tenant, synthetic leads only; no real calendar/customer action.
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Cortex/apps/api/src"))

from cortex_api.crm_reschedule import CrmRescheduleService, LeadFollowUp  # noqa: E402

T0 = datetime(2026, 12, 24, 10, 0, tzinfo=timezone.utc)
T1 = datetime(2026, 12, 25, 11, 30, tzinfo=timezone.utc)

svc = CrmRescheduleService(
    [
        LeadFollowUp("tenant-a", "lead-1", "Asha Rao", T0),
        LeadFollowUp("tenant-a", "lead-2", "Asha Rao", T0),
        LeadFollowUp("tenant-b", "lead-9", "Asha Rao", T0),
    ]
)
checks = []

r = svc.request_reschedule(tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1")
checks.append(("ambiguous name -> clarification, zero writes",
               r.status == "clarification_required" and r.writes == 0 and not svc.write_log))
checks.append(("candidates are both same-name leads",
               r.candidate_lead_ids == ["lead-1", "lead-2"]))

r = svc.request_reschedule(
    tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1", lead_id="lead-2"
)
checks.append(("clarified -> exactly one update, right lead/time",
               r.status == "updated" and r.writes == 1
               and svc.get("tenant-a", "lead-2").follow_up_at == T1))
checks.append(("other lead and unrelated tenant unchanged",
               svc.get("tenant-a", "lead-1").follow_up_at == T0
               and svc.get("tenant-b", "lead-9").follow_up_at == T0))

r = svc.request_reschedule(
    tenant_id="tenant-a", name="Asha Rao", new_time=T1, request_id="req-1", lead_id="lead-2"
)
checks.append(("replay same request_id -> no additional update",
               r.writes == 0 and len(svc.write_log) == 1))

for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
