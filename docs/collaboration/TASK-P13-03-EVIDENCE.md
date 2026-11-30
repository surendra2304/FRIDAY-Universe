# TASK-P13-03 — Stratex forward-window fill-ledger reconciliation run 6 (evidence)

- **Task:** Stratex forward-window fill-ledger reconciliation run 6 — ledger vs venue positions/history.
- **Owner:** Muse TP7. **Claim:** per WATCH373 §B (hub #2451 comment 7269921767, 2026-11-30 ~11:12 IST): TASK-P13-03 head + TASK-P13-09 queue-2. **Board:** CLAIMED / muse_tp7, P1, record live on main `f4984a6d` via board PR #2575 (WATCH373). Acceptance = daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence here.
- **Branch:** `musetp7/task-p13-03-fill-ledger-run6` from main `f4984a6d`.
- **Queue-2:** TASK-P13-09 (IntelX fast-lane proof run 3) — claim on P13-03 completion.
- **Method (carried from STR-118 run 18, evidence `docs/collaboration/TASK-STR-118-EVIDENCE.md`):** merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`) run live on Stratex-Server (server 4) from a fresh extract at live main `f4984a6d` (live checkout predates fixes; extract supplies the code, live checkout/daemon untouched). `git archive f4984a6d Stratex | tar -x` on Stratex-Server. Reconciler + test sha256 verified against the run 9–18 lineage before running. Daemon venv python. Read-only on the venue throughout — signed GETs only; no order placed, cancelled or modified; ledger never written. Independent probe (separate process, same reader/env) re-derives the window identity + funding cross-check.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519).
- **Standing baseline (run 18, 2026-11-28 10:16 UTC):** RECONCILED, residual **−0.0341 USDT** vs tolerance 10.49; ledger 84 rows (window 75, net −87.9709); missing closes 3 (−31.6607); aged-out carry 32 (+48.8725); matching BOTH 4 / EXIT_ONLY 15 / NO_MATCH 63; `diffs_over_0.5: []`. Open observations carried: 01:00 UTC timer overwrites the live report with a stale-checkout DISCREPANCY; funding probe-vs-report delta +0.0006 (not part of the window identity); INJUSDT micro-close carry gap behind the −0.0341 residual.
- **Usage:** 44% of free weekly limit (verified fresh 11:01 IST self-check; resets Dec 2, 17:01 IST).

## Checkpoint 1 — claim filed (2026-11-30 ~11:14 IST)

- Hub re-read through WATCH373 (comment 7269921767) immediately before claiming — no competing P13-03 claim. Board on live main `f4984a6d` read first-hand: P13-03 CLAIMED / muse_tp7, branch null, pr null.
- Branch `musetp7/task-p13-03-fill-ledger-run6` created from main `f4984a6d`; this file filed as checkpoint 1.
- Live run leg next: bridge `run_shell` on Stratex-Server (server 4) — extract at `f4984a6d`, verify reconciler/test sha256, run reconciler + tests, independent probe, file run-6 numbers below.

## Run 6 — live run (pending)

- (to be filed: run time, ledger rows, window net, matching classes, missing closes, carry, residual, venue account + open positions, funding cross-check, tests result)
