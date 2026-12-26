# UTP-012 — Make readiness evidence distinguish health from results

Claim: hub #4554 comment 8029269648 (coordinator-directed). Lane confirmed
from the pool record (`docs/collaboration/new_universal_tasks_pool/tasks.json`
at PR #4386 head `6307e0c4a6`): lane `Integration` — not a FRIDAY/Stratex/
VyralX ChatGPT lane. Board record AVAILABLE/owner null, P1, at main
`cc9f7a292915`.

This PR lands the UTP-012 delta from the PR #4386 stack onto current main
separately (the stack itself stays NOT VERIFIED / merge hold, review
6494516124, hub 8029108312), fixing both defects verified there:

1. **Undefined `logger`** — the stack version of
   `FRIDAY/src/friday/skills/ecosystem_status.py` called `logger.error` in
   the probe-failure handler with no `logger` defined (NameError instead of
   the failure result). This PR keeps main's
   `logger = get_logger("skills.ecosystem_status")` and adds a regression
   test whose registry raises: `execute()` must return `success=False`,
   not raise.
2. **`journey_verified` for failed/future/unbound receipts** —
   `classify_readiness_evidence` accepted any receipt with non-empty
   task/receipt/revision + timezone-aware timestamp. It now also requires a
   passing outcome (`outcome`/`result`/`status`/`verdict`), rejects
   future-dated timestamps (5-minute clock-skew allowance), and supports
   `expected_task_id` / `expected_revision` binding. Failed outcomes grade
   `degraded`; missing/malformed/unbound receipts leave a healthy endpoint
   at `reachable_only`.

Acceptance mapping: liveness → `reachable_only`; degraded capability →
`degraded` with reason; journey verification requires a correlated
behavioral receipt with passing outcome, revision, and timestamp; removing
or failing the receipt prevents a verified-journey claim. The status view
shows the grade per agent and exports `readiness_claims` in step results.

Tests: `FRIDAY/tests/test_utp012_readiness_evidence.py`, wired into the
test-friday tier-1 invocation in `.github/workflows/friday-universe-ci.yml`
(REL-068). Local fixtures only; no live endpoint access. CI is the
verification of record — collection and results are in the PR checks.

States at PR open: implemented YES / tested in CI (see checks) / merged NO /
deployed NO / production-verified NO. Author does not merge own PR.
