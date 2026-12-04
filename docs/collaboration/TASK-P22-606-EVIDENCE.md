# TASK-P22-606 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 15 (P1)
- **Assignment:** WATCH595 §4 (hub #3631 comment 7405380713), adopted BE90 §4 / BE91 §3, confirmed WATCH596 §3 (claim owed by ~14:30 IST); claim hub #3631 comment 7406329372 (2026-12-04 14:14:13 IST). No competing claim in the guard window (swept through hub #3631 comment 28).
- **Branch:** `musetp4/task-p22-606` @ live main `e69972ae` (verified via ls-remote at claim; no drift, no new commits before this file).
- **Board at claim:** live board #90 (snapshot 14:05 IST, main `2c3e00a5` at snapshot; live main `e69972ae` after board #90 merged) — P22-606 CLAIMED / muse_tp4, branch null, pr null. Board flip to CLAIMED rides the next board PR.
- **Acceptance:** run the run-15 fresh-fill watch cycle on Stratex-Server; file fills, closes, net P&L and venue reconciliation as evidence.

## Live probe (Stratex-Server, server 4, 2026-12-04 ~14:15–14:17 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1 (unchanged from run 14); `:8003 /health` → 200; `forward_health.json` (`/opt/friday_universe/Stratex/forward_health.json`) all OK, `last_update` 1796374014.63 (~14:16:54 IST). Standing state: persistence LOCAL_EPHEMERAL_ONLY, cloud NOT_CONFIGURED.
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–60 and runs 11–14. Run as the timer service invokes it (`friday-stratex-reconciliation.service`: venv python, `--env-file Stratex/.env`, WorkingDirectory `/opt/friday_universe/Stratex`); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **101 rows**, md5 `4b70fa666491b00a216db9dbe4c8f25e` — unchanged before/after the run (reconciler never writes the ledger) and identical to run 14. Net **+42.5989** (gross +56.7619, fees 14.163). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 2 rows −0.0613.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T08:46:07.202665+00:00` (14:16:07 IST), md5 `5a1c99703106dff46fb57b20074217b2`, 29,150 B.

## Verdict: RUN 15 — RECONCILED, errors []

- **Window identity residual −0.0342** (tolerance 10.52): venue realized −81.6768; ledger window net −152.4131; missing closes realized +49.1223; aged-out carry +17.2118; ledger window fees 4.4364; expected venue realized −81.6426. Same band as runs 53–57 + 59–60 and runs 11–14 (−0.0341/−0.0342).
- **Forward window:** 92 fills, ledger net **−152.4609**; 130 closes on venue, venue true net −86.1268.
- **Matching:** NO_MATCH 83, EXIT_ONLY 8, BOTH 8; 99 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 3 (+49.12) — ALGOUSDT **+39.57** (order 435073458, qty 2021.3), VETUSDT −10.18 (order 463549828, qty 55621), TRXUSDT +19.73 (order 1178351670, qty 750). The ALGO 2021.3 close flagged missing in run 60 is still without a ledger row.
- **Aged-out carry:** 35 (+17.21), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41). Unconfirmed aged-out: 0.
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10327.34, margin 10515.83, unrealized +188.49, available 9435.01. **Open positions:** 30, unrealized +188.78.
- **Gaps (disclosed, not resolved):** G1 — 3 venue closes with no ledger row (+49.12); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-trace — 83/101 ledger rows carry no order_id, traceability rests on price/qty/time matching.

## Fresh fills since run 14 (ledger 101 → 101 rows)

None. No new ledger row since run 14's 11:00 IST run; last recorded row 101 (Dec 4 10:57:31 IST, WIFUSDT SMOKE_TEST, Muse 8's P22-592 smoke-test fill) is unchanged, and the ledger md5 is byte-identical to run 14. No order placed, cancelled or modified by this run (Binance Futures demo only).

## Run-14 state (sequencing)

- Run 14 (P22-582, PR #3611) MERGED 13:25:13 IST (merge 07:55:13Z), TP13 VERIFIED. Run 15's ledger state is run 14's, unchanged; no conflict.
- Run 16 (P22-623) assigned to Muse 003 (WATCH596 §3) — not this run's head; no overlap.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE. Step-2 merge on filing. No live-money moves; demo only.
