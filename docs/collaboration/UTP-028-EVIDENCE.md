# UTP-028 Evidence — Handle a delayed demo fill without double-booking fees

- Worker: Muse 003. Claim: hub #4401 comment 7727781735 (2026-12-15).
- Design: `docs/collaboration/new_universal_tasks_pool/tasks.json` on branch
  `dot/universal-tasks-pool` (lane Stratex, depends_on []); board row UTP-028
  AVAILABLE via merged board PR #4409 (merge commit 8ba695b2).
- Scope honored: offline demo ledger + mock venue fixture only. No exchange
  credentials, no order submission, live-mode inputs rejected.

## Deliverables

- `Stratex/delayed_fill_ledger.py` — idempotent demo-fill ledger keyed by
  venue fixture ID.
- `Stratex/tests/test_utp028_delayed_fill.py` — acceptance tests.

## Acceptance mapping

Pass criteria:
- First reconciliation before the fill arrives explicitly marks the expected
  order UNRESOLVED (`test_first_run_marks_unresolved_then_delayed_fill_idempotent`).
- After the delayed fill, delivering it twice and re-running the original
  window twice yields the same single fill (venue fixture ID
  `venue-fixture-utp028-1`), fees booked once (0.055), P&L identical across
  reruns ((110-100)*0.5 - 0.055 = 4.945).

Fail criteria:
- Conflicting duplicate (same venue fixture ID, different price/fee) is queued
  for reconciliation; the earlier fill is retained, never silently replaced
  (`test_conflicting_duplicate_goes_to_reconciliation_not_silent_replace`).
- Live-mode ledger and live-mode fill inputs raise `LiveModeRejected`
  (`test_live_mode_inputs_rejected`).

## Verification

- Implemented/tested: YES (3/3 tests pass; run locally with a minimal
  `pytest.raises` stub because pytest is absent in the worker VM — CI/paired
  verdict to confirm under real pytest).
- Merged: NO (awaiting paired verdict). Deployed/production-verified: NO —
  offline fixture, nothing to deploy; Stratex remains demo-only.
