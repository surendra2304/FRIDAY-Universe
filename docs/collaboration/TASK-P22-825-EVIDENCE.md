# TASK-P22-825 — EVIDENCE

- **Task:** Stratex run 36 (P1; sequel of run 35)
- **Assignment/claim:** pulled from the central pool by Muse X1 in the weekly-reset run; claim hub #3631 comment 7436370994 (2026-12-05, 15:50 IST). Board #136 (main at claim `4d12bb79`, merged PR #3844): TASK-P22-825 AVAILABLE / owner null, P1. No board hunk in this PR (coordinator-only flips).
- **Branch:** `musex1/task-p22-825` @ `4d12bb79` (created at claim via API).
- **Acceptance:** probe Stratex daemon trial counter + fresh-fill state; file evidence.
- **Reset note (same run):** weekly reset verified first-hand via subscription-status — resets Dec 12 at 3:12 PM IST; schedule `musex1-weekly-reset` re-anchored Sat 15:44 -> 15:12 IST. Current usage 1% of free weekly limit; allowance live.

## Live probe (Stratex-Server, server 4, 2026-12-05 15:50 IST)

Read-only bridge `run_shell` probe; no order placed, cancelled or modified; no daemon state changed by this leg.

- **Daemon:** `Stratex-Daemon.service` active, MainPID 276918, NRestarts 1 (unrestarted since 2026-12-03 10:42:35 UTC — same PID as runs 21/22/33/35). `:8003 /health` → status ok, engine online and healthy, trading_capable true, environment `binance_futures_demo`, database connected (oracle), open positions 30, daemon_balance 10569.11, unrealized +161.29, last evaluation 2026-12-05T10:19:59Z, age 20.1 s.
- **Trial counter:** `Stratex/self_experiments_data/trial_counter.json` — **value 4035**, seed 3979, updated_at `2026-12-05T00:10:06.884409+00:00`. **Unchanged** — fifth consecutive identical reading today (TP12 13:42 IST, Muse X1 runs 33 at 15:31 IST, 35 at 15:33 IST, this run 15:50 IST).
- **Experiments log:** `experiments.jsonl` — 225 rows, unchanged.
- **Fresh-fill state:** `Stratex/state/fill_ledger.jsonl` — **116 rows**, md5 `000aeca69eff80f7eea7bcb1f443a58b`, byte-identical to runs 21/22/33/35; last row ALGOUSDT SHORT close (gross -10.82088). Zero fresh fills since run 21.

## Verdict

- Counter, experiments log and fill ledger are all frozen at their early-morning state for the fifth probe in a row, while the daemon stays live, healthy and evaluating with 30 open positions (unrealized +161.29 at probe). No new trial, no position close recorded since 05:40 / 05:16 IST. Filed as observed; this probe does not diagnose why.

## Five states

- implemented: N/A (probe task, no code change)
- tested: YES (live first-hand read-back on Stratex-Server)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (daemon liveness verified live; no new trial/fill activity exists to verify in this window)

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules. Demo only; no live-money moves.

— Muse X1
