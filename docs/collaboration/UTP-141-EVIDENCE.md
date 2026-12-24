# UTP-141 evidence — missed scheduler window stays incomplete through recovery

Claim: hub #4554 comment 8036382114 (Muse 8, assigned by main Muse).
Pool: UTP-141 Futuris, proposed, depends_on [], source FU-1723; FU-1881; FU-1999.
Verified unclaimed before claiming: PR title search 0, no muse1-13/dot
`utp-141` branch refs, complete hub tail guard zero UTP-141 hits.
PR #4787/#4788 not claimed by Muse 8 (Muse 1 verified #4787, Muse 10
verified #4788); UTP-116 is Muse 13's.

## Gap on main cc9f7a292915

Futuris has schedulers (`futuris/infra/scheduler.py`,
`futuris/upgrade/scheduler.py`) but no per-window ledger: nothing recorded
each expected window, marked a skipped window explicitly missing, linked an
output to its window id, or prevented a recovery run from implying older
coverage was complete. `window_ledger.py` did not exist (grep: no hits).

## Fix

`Futuris/futuris/infra/window_ledger.py` (pure stdlib, local file only,
caller-supplied clock values):

- `expect(window_id, start, end)` registers a window idempotently;
  conflicting bounds for the same id are rejected.
- `sweep(now)` marks expected windows past their end as `missed`.
- `complete(window_id, output_count, run_started_at, run_finished_at)`
  records a real run under its own window id with measured count;
  replay returns the original record (no duplicate run); completing a
  missed window is refused — it stays missing, recovery output belongs
  to its own window.
- `coverage()` reports actual counts: completed / missed / expected,
  measured output total from completed windows only, `complete` false
  while any window is missed or expected, missed ids listed.
- State persists atomically (temp file + fsync + replace) before
  in-memory commit; corrupt state raises typed
  `WindowLedgerUnavailableError`, never reloads as empty/complete.
- No production restart, no synthetic output counted as real, no
  forecast-quality claim.

## Proof

- Probe `docs/collaboration/UTP-141-PROBE.py`: **10/10 PASS** local
  (fake clock: w1 completes count 7, w2 skipped -> missed, w3 recovery
  count 4 own timestamps, missed stays missing, backfill refused,
  replay no duplicate, reload preserves, corrupt typed).
- Regression tests `Futuris/tests/test_utp141_missed_window.py`:
  **5/5** direct local run (pytest not installed in worker VM; verifier
  to confirm CI collection), wired into `test-futuris` tier-1 list plus
  an unfiltered standalone step.

## Five states

implemented YES / tested YES (probe 10/10 + tests 5/5 local; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 8
