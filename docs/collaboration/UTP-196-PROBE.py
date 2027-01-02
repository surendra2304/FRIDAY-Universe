"""UTP-196 probe. Run from Cortex/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from cortex_upgrade.call_permission import CallPermissionLedger
except ImportError:
    CallPermissionLedger = None
check("call permission API exists", CallPermissionLedger is not None)
if CallPermissionLedger:
    grant = {"status": "granted", "tenant_id": "tenant-a",
             "action": "reschedule"}
    led = CallPermissionLedger()
    r = led.submit(tenant_id="tenant-a", call_id="c1",
                   transcript="move it maybe",
                   candidates=["reschedule", "cancel"], permission=grant)
    check("ambiguous: none before clarification",
          r["outcome"] is None and led.actions_for("tenant-a") == [])
    r = led.clarify(tenant_id="tenant-a", call_id="c1",
                    corrected_action="reschedule", permission=grant)
    check("corrected: one action",
          r["status"] == "action_recorded"
          and len(led.actions_for("tenant-a")) == 1)
    retry = led.submit(tenant_id="tenant-a", call_id="c1",
                       transcript="retry", interpreted_action="cancel",
                       permission=grant)
    check("retries: same receipt", retry == r)
    check("other tenant untouched",
          led.actions_for("tenant-b") == []
          and led.outcome_for("tenant-b", "c1") is None)
    led2 = CallPermissionLedger()
    r2 = led2.submit(tenant_id="tenant-a", call_id="c9",
                     transcript="approved, done",
                     interpreted_action=None, permission=grant)
    check("transcript is not result",
          r2["outcome"] is None and r2["transcript_is_result"] is False)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
