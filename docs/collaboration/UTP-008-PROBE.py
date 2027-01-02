"""UTP-008 probe: approval bound to exact proposed action (local fixture).

Run from repo root: PYTHONPATH=Sentinel python3 docs/collaboration/UTP-008-PROBE.py
Baseline (main 3b214f45): classify_approval exists, but no entry point ties
classification -> auto/prompt -> exact-action approval -> counted execution
with receipts (ModuleNotFoundError: sentinel.gatekeeper.approval_binding).
"""
import sys
sys.path.insert(0, "Sentinel")
from sentinel.gatekeeper.approval_binding import ApprovalBindingGate, ProposedAction

runs, prompts = [], []
now = [1000.0]
gate = ApprovalBindingGate(executor=lambda a: runs.append(a.action_id),
                           prompt_sink=prompts.append, ttl_seconds=60,
                           clock=lambda: now[0])
low = ProposedAction("act-low-1", "read status report", "fixture:report", "LOW")
high = ProposedAction("act-high-1", "deploy release", "fixture:release", "HIGH")
checks = []
r = gate.submit(low); checks.append(("low auto once, no prompt", r.executions == 1 and not prompts))
r = gate.submit(low); checks.append(("low replay zero", r.executions == 0 and runs == ["act-low-1"]))
r = gate.submit(high); checks.append(("high one prompt, zero pre-approval runs",
                                      r.prompt_emitted and len(prompts) == 1 and runs == ["act-low-1"]))
altered = ProposedAction("act-high-1", "deploy release", "fixture:other", "HIGH")
r = gate.approve(altered); checks.append(("altered target zero", r.status == "denied" and r.executions == 0))
r = gate.approve(high); checks.append(("matching approval one no-op, receipt action ID",
                                       r.executions == 1 and r.action_id == "act-high-1"))
r = gate.approve(high); checks.append(("approval replay zero", r.executions == 0))
amb = ProposedAction("act-amb-1", "frobnicate widget", "fixture:x", "LOW")
r = gate.submit(amb); checks.append(("ambiguous cannot auto-approve",
                                     r.status == "pending_prompt" and r.executions == 0))
now[0] += 61
r = gate.approve(amb); checks.append(("expired/unanswered zero", r.status == "expired" and r.executions == 0))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)} PASS runs={runs} prompts={len(prompts)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
