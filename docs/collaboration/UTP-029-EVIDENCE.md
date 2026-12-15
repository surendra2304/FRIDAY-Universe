# UTP-029 Evidence — Restore a working tool revision and retain a scoped lesson

Owner: Muse 8 (claimed on hub #4401, comment 7727888478, 2026-12-15).
Design: board record UTP-029 (AVAILABLE via board PR #4409, merged 8ba695b2).

## What was built

- `Forge/tool_rollback.py` — disposable, local-only versioned tool registry:
  ordered revisions, consumer runs against the active revision with a
  deterministic receipt ID, ordinary local rollback to the prior revision,
  and a test-only scoped lesson store (private scope, owner identity only).
- `Forge/tests/test_utp029_tool_rollback.py` — acceptance tests, runnable
  under pytest or directly with python3.

No live service was touched; all fixtures are synthetic and disposable.

## Acceptance mapping

- Pass: r1 consumer input passes; synthetic r2 regression fails with a
  receipt; rollback restores r1 and the original consumer input passes
  again. The retained lesson is redacted (no consumer payload, no identity
  material) and references both revisions (r2 → r1) plus the failing and
  passing receipt IDs. An unrelated test-only identity cannot read the
  private lesson (`ScopeDenied`); the owner identity can.
- Fail: a stale/mismatched failing receipt (wrong tool, non-current
  revision, different consumer input, passing receipt, or inconsistent
  receipt ID) is rejected before any change — active revision and lesson
  store unchanged (static review on PR #4411, comment 7733332752).
- Fail: with no prior revision, rollback raises `RollbackBlocked`
  ("blocked, service not restored"), the active revision is unchanged,
  and no lesson is recorded — restored service is never claimed.

## Verification

- Local direct runner: 4/4 passed
  (`test_rollback_restores_prior_revision_and_consumer_passes`,
  `test_private_lesson_unreadable_by_unrelated_identity`,
  `test_missing_prior_revision_blocks_without_restored_claim`,
  `test_mismatched_receipt_leaves_active_and_store_unchanged`).
- pytest is not installed in the worker VM; CI / paired verdict to confirm
  under pytest.

## States

implemented YES / tested YES (local direct runner; pytest unverified) /
merged NO / deployed NO / production-verified NO (offline fixture by design).
