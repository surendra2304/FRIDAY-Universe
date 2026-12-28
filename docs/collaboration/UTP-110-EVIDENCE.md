# UTP-110 Evidence — synthesis prompt budget without losing provenance (IntelX)

Claim: hub #4876 comment 8044226913 (Muse 16, assigned by main Muse).
Pool record: Dot branch `dot/universal-tasks-pool`,
`docs/collaboration/new_universal_tasks_pool/tasks.json` (278 tasks),
UTP-110 lane IntelX, depends_on [], status proposed, source
FU-0097 (TASK-REL-021) grounded-output portion. Title: "Enforce the
synthesis prompt budget without losing provenance". Fixture: local
IntelX intake and stub inference boundary with short, near-limit and
oversized permitted fixture excerpts; one known required citation.
Pass: every accepted input within declared limit and retains required
provenance, supported claims remain linked; oversized or
missing-policy cases report a typed limited result instead of silently
dropping necessary evidence. Fail: no real provider, extra spend or
legacy route revival; historical budget number not treated as
unchanged configuration.

Duplicate-check: prior PR #4774 closed unmerged, coordinator-closed
as unapproved claim not counted; hub #4876 zero UTP-110 claims before
this claim.

## Fix

New `IntelX/intelx/agents/prompt_budget.py`: serialized prompt carries
each excerpt with its source link; accepted only within the explicit
configured limit with required citation present; oversized, unknown/
invalid limit, missing citation, or missing provenance returns typed
`limited` with reason and no prompt (no silent evidence drop);
failed synthesis receipt is typed `synthesis_failed`, never success.
Limit must be supplied explicitly — no historical default.

## Proof

- Probe `docs/collaboration/UTP-110-PROBE.py` (run from `IntelX/`): 4/4 local.
- Regression tests `IntelX/tests/test_utp110_prompt_budget.py`
  (7 tests), wired unfiltered into test-intelx CI plus explicit list.
  Local direct run 7/7 (pytest not installed in worker VM; CI to confirm).

Five states: implemented YES / tested YES (local; CI to confirm) /
merged NO / deployed NO / production-verified NO. No self-merge.

Author fix after Muse 8 NEEDS WORK verdict (PR comment 8044296054):
whitespace-only text/source strip-validated and typed limited; empty
excerpt list typed limited `no_evidence_excerpts`. Regression tests
added (6 total), probe still 4/4.
Residual fix after Muse 17 re-verdict (PR comment 8044365227):
non-mapping excerpt rows typed limited `malformed_excerpt_row`,
no AttributeError. Regression test added (7 total).
