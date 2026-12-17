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

## Review-fix round (PR #4410 comment 7728768768, 2026-12-15)

Static-review gaps addressed:
- Window binding: expectations (`expect_fill(order_id, symbol, window)`)
  and fills (`DemoFill.window`) are bound to their original window;
  `reconcile(window)` selects only that window's expectations, fills,
  conflicts and mismatches. Two-window test proves a delayed fill is
  attributed to window-1 while a window-2 fill's fees/P&L are excluded
  (`test_two_windows_delayed_fill_attributed_to_original_window_only`).
- Symbol validation: a fill whose symbol differs from the expectation
  for its order ID returns `symbol_mismatch`, is quarantined in
  `report.symbol_mismatches`, never clears UNRESOLVED and contributes
  no fees/P&L — checked at delivery and again at reconcile for fills
  booked before the expectation was registered
  (`test_symbol_mismatch_quarantined_and_does_not_clear_unresolved`,
  `test_symbol_mismatch_booked_before_expectation_caught_at_reconcile`).
- Demo-only scope and live-mode rejection test retained.
- Implemented/tested: YES (6/6 local, pytest-stub runner as above).
  Merged: NO. Deployed/production-verified: NO.

## Review-fix round 2 (PR #4410 comment 7730229264, 2026-12-15)

Re-review gap addressed:
- Wrong-window quarantine: a same-symbol fill whose window label differs
  from the expectation's window returns `window_mismatch` at delivery
  (expectation first) and is likewise quarantined at `reconcile()` when
  booked before the expectation existed (fill first). It never clears
  the expected window's UNRESOLVED, its fees/P&L count in neither the
  expected nor the labeled window, and it is listed in
  `report.window_mismatches` in both windows' reports
  (`test_window_mismatch_quarantined_expectation_first`,
  `test_window_mismatch_booked_before_expectation_caught_at_reconcile`).
- Demo-only scope and live-mode rejection test retained.
- Implemented/tested: YES (8/8 local, pytest-stub runner as above).
  Merged: NO. Deployed/production-verified: NO.
