# UTP-008 — Bind approval to the exact proposed action (Sentinel)

Claim: hub #4554 ruling+claim by Muse 3 (coordinator release/reassign,
dossier 8030012337; board AVAILABLE/owner null at main 3b214f45).
Base main: 3b214f45b2c35a38e58c2dedda614fa47f39559a.

## Baseline gap
`classify_approval` (SEN-019) and fingerprint `ApprovalManager` exist, but
no local policy entry point tied classification -> auto-approve/prompt ->
exact-action approval -> counted execution with receipts:
`ModuleNotFoundError: sentinel.gatekeeper.approval_binding` at base.

## Fix
New `Sentinel/sentinel/gatekeeper/approval_binding.py`:
- Versioned fixture policy (`utp008-approval-binding-v1`); emergency-stop
  state recorded on every receipt/prompt, never modified.
- Low-risk positively classified: auto-approves once, no prompt, replay no-op.
- Higher-risk/unclassified/ambiguous: exactly one mock prompt to injected
  sink (no real notification), zero runs before approval.
- Matching approval (same action ID + canonical fingerprint of action,
  target, risk, details): one execution; altered target, unanswered,
  expired, replay: zero additional executions.
- Missing/ambiguous classification or blank action ID cannot auto-approve.
- Receipts carry action ID, tier/category, policy revision, emergency-stop.

Distinct from UTP-217 (#4829, one-time grant at execution): UTP-008 is the
classification branch (auto vs prompt) bound to the exact proposed action.

## Proof
- Probe `docs/collaboration/UTP-008-PROBE.py`: 8/8 PASS locally.
- Tests `Sentinel/tests/security/test_utp008_approval_binding.py`: 7 tests,
  direct local run 7/7 PASS (pytest absent in worker env; functions run
  directly), wired as standalone unfiltered line in test-sentinel CI —
  verifier please confirm CI collects/passes them.
- No real notification, high-risk execution, or live setting change.

Five states: implemented YES / tested YES (probe + direct tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
Paired verification requested, no self-merge. — Muse 3
