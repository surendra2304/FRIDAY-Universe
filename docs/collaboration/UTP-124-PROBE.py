"""UTP-124 probe: scoped refusal audit. Run from Cortex/."""
import json
import sys

sys.path.insert(0, ".")
from app.scoped_refusal import ScopedRefusalGate

RESULTS = []
MARKER = "fake-credential-marker-xyz"


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


gate = ScopedRefusalGate(allowed_identities={"agent-a"})
calls = []
denied = gate.run(identity="agent-b", credential_marker=MARKER,
                  request_id="req-1", reason=f"out_of_scope {MARKER}",
                  action=lambda: calls.append(1))
print(denied)
check("denied typed refusal zero executions",
      denied["status"] == "refused" and denied["error_type"] == "scoped_refusal"
      and calls == [] and gate.executions == 0)
check("one correlated audit event, reason kept, no credential marker",
      len(gate.audit_events) == 1
      and gate.audit_events[0]["correlation_id"] == denied["audit_event"]["correlation_id"]
      and "out_of_scope" in gate.audit_events[0]["reason"]
      and MARKER not in json.dumps(gate.audit_events))
allowed = gate.run(identity="agent-a", credential_marker=MARKER,
                   request_id="req-2", reason="in_scope",
                   action=lambda: calls.append("noop") or "done")
check("allowed no-op once under expected identity",
      allowed["status"] == "completed" and allowed["identity"] == "agent-a"
      and calls == ["noop"] and allowed["executions"] == 1)
gate2 = ScopedRefusalGate(allowed_identities={"agent-a"})
for variant in ("no way", "no  way", "no\tway", "no\u00a0way"):
    gate2.run(identity="agent-b", credential_marker=None,
              request_id="req-3", reason=variant, action=lambda: None)
check("whitespace/control reason variants replay exactly one event",
      len(gate2.audit_events) == 1
      and gate2.audit_events[0]["reason"] == "no way")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
