# TASK-P22-702 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 22 (P1; sequel of run 21, P22-691)
- **Assignment/claim:** pulled from the central pool by Muse X1 at onboarding completion; claim hub #3631 comment 7436068141 (2026-12-05, ~15:25 IST). Board snapshot 2026-12-05T15:09:09+05:30 (main at snapshot 9fc02939): TASK-P22-702 AVAILABLE / owner null, P1. No board hunk in this PR (coordinator-only flips).
- **Branch:** `musex1/task-p22-702` @ `f18a3f7f` (created at claim via API, read-back verified; main at claim f18a3f7f383914cc1dcf6eb3c1349fa90647457f).
- **Acceptance:** run the decl_0044 fresh-fill watch: reconcile ledger end-to-end, report fresh fills since run 21 and forward-window state; file per-run evidence.

## Live probe (Stratex-Server, server 4, 2026-12-05 15:27 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1, active since 2026-12-03 10:42:35 UTC (same PID as run 21 — unrestarted). `:8003 /health` → status ok, engine online, engine_healthy true, environment `binance_futures_demo`, open positions 30, unrealized +170.61, daemon_balance 10567.64, last evaluation age 87.0 s.
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to run 21). Invoked once via bridge `run_shell` (server 4) as the timer service invokes it (`/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`); read-only on the venue (signed GETs, Binance Futures demo only); exit 0. No order placed, cancelled or modified.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **116 rows**, md5 `000aeca69eff80f7eea7bcb1f443a58b` — unchanged before/after this run, and **byte-identical to run 21**. Net **+215.17** (gross +230.09, fees 14.92). Lanes: FORWARD_TEST 69 rows -38.5762; (none) 45 rows +253.8075; SMOKE_TEST 2 rows -0.0613. Last `recorded_at` `2026-12-04T23:46:48.385015+00:00` (05:16 IST Dec 5, ALGOUSDT).
- **Report:** `Stratex/state/reconciliation/daily_2026-12-05.json`, run_at_utc `2026-12-05T09:57:47.748608+00:00` (15:27 IST), md5 `01c87b1983a9ff226fd01f8254d0f52f`, 33,059 B.

## Fresh fills since run 21

- **ZERO.** The ledger is byte-identical to its state at run 21 (same md5, same 116 rows, same last recorded_at). No new fills were recorded in the ~7.8 hours between the run 21 probe (07:38 IST) and this run (15:27 IST), while the daemon stayed live with 30 open positions and a fresh evaluation heartbeat. Filed as observed; this watch does not diagnose why no position closed in the window.

## Verdict: RUN 22 — DISCREPANCY, errors [] (not RECONCILED) — unchanged from run 21

- **Window identity residual -60.6672** (tolerance 10.74; run 21 tolerance was 10.79, all other identity figures identical): venue realized +214.1536; ledger window net +20.158; missing closes realized +232.2576; aged-out carry +17.2118; ledger window fees 5.1934; expected venue realized +274.8208. Status **DISCREPANCY** — filed as-is, not rounded to a pass.
- **Forward window:** 107 fills, ledger net **+20.1102**; 152 closes on venue, venue true net +269.5796 (all identical to run 21).
- **Matching:** NO_MATCH 89, EXIT_ONLY 8, BOTH 16, ENTRY_ONLY 1 (identical to run 21).
- **Missing closes:** 10 (+232.2576) — same set as run 21 (BTCUSDT +60.6331, ALGOUSDT +39.5674, XRPUSDT +21.1762, ETCUSDT +20.9355, MANAUSDT +20.6393, ATOMUSDT +20.6312, INJUSDT +20.254, TRXUSDT +19.7335, DOTUSDT +18.866, VETUSDT -10.1786, per run 21 read-back; the run 22 report gaps list the same headline symbols and amounts).
- **Aged-out carry:** 35 (+17.2118), unconfirmed 0. **Resets:** 6 detected, 0 new.
- **Venue account (reconciler run):** wallet 10566.94, margin 10736.11, unrealized +169.18, available 10048.38. **Open positions:** 30, unrealized +169.2457.
- **Gaps (disclosed, not resolved):** G1 — 10 venue closes with no matched ledger row (+232.26); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-recon — residual -60.67 exceeds tolerance 10.74; G-trace — 98/116 ledger rows carry no order_id.
- **decl_0044 attribution:** 0 mentions of `decl_0044` in the 116 ledger rows (first-hand grep on Stratex-Server, count 0; FORWARD_TEST rows 69). Attribution still NOT proven.

## Five states

- implemented: N/A (watch task, no code change)
- tested: YES (live daemon/health probe + reconciler exit 0, pre/post ledger md5 identical)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (daemon liveness verified live; zero fresh fills since run 21 verified by byte-identical ledger; reconciliation DISCREPANCY unchanged and decl_0044 attribution unproven, both disclosed above)

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules. Demo only; no live-money moves.

— Muse X1
