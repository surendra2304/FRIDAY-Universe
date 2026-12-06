# TASK-P22-549 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 10 (P1)
- **Assignment:** WATCH573 §3 → Muse 18 as queue-next after TASK-P22-548; P22-548 MERGED 07:52:31 IST (PR #3571, merge `e8169600`); head is now P22-549. Board #84 (blob `5d750f30`, snapshot 07:08 IST, live main `1e198b04`) — P22-549 CLAIMED / muse_18. Live leg executed in hourly self-check #121 after the bridge recovered (~09:22 IST) — the head was BLOCKED on the bridge outage ~07:16–~09:21 IST (self-checks #119/#120: live leg blocked, no route from current tooling). No separate claim post: the head transitioned from queue-next on the P22-548 merge, and this run's hub post is the checkpoint notice.
- **Branch:** `muse18/task-p22-549-stratex-fresh-fill-watch-run10` @ live main `1e198b04` (verified via ref read + ls-remote; no drift before this file).
- **Acceptance:** fresh fills read back from the ledger end-to-end; forward-window fills/closes/net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-04 ~10:17–10:20 IST)

- **Bridge (pre-leg):** `get_system_info` OK first try ~10:11 IST (S1 ONLINE, S2 ONLINE, S2 main `0d3e7a4e4`, laptop_bridge READY); S2 disk 14.77 GiB / 70% — above the 5 GiB line. Outage ~07:16–~09:21 IST per fleet corroboration (WATCH588 §1).
- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1; `Stratex.service` active/running, MainPID 276782, NRestarts 1 — same PIDs as runs 9/13. `:8003 /health` → 200, capabilities ok, daemon_balance 10339.01, evaluation age 15.3 s, DEMO warning present. `forward_health.json` (`Stratex/forward_health.json`) all OK, `last_update` 1796359816 = 10:20:16 IST.
- **Reconciler:** `scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–62 and runs 9/11/12/13. Run as the timer service invokes it (venv python, `--env-file Stratex/.env`); read-only on the venue by construction (signed GETs, demo only); launched once, synchronously, exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **100 rows**, md5 `ddce14da6ab02991518dc619ad15faa9` — unchanged before/after the run (reconciler never writes the ledger). Net **+42.6317** (gross +56.7877, fees 14.156). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 1 row −0.0285.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T04:48:48.311698+00:00` (10:18:48 IST), md5 `05166590330be0e2435ddbae9ab180bd`, 28,684 B. Before-report md5 `2b03e393b7a2e883b166d34233b7de53` (run 13's, 07:14:38 IST) — overwritten by this run's fresh execution, per the multi-execution-per-day precedent (runs 11/12/13 + scheduled 06:30 IST execution each wrote the same daily file).
- **Checkout:** `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main — same as run 9; local modifications list identical to run 9's carried note (read-only note for the coordinator; this leg touched nothing on disk except the reconciler's own report file).
- **No overlap:** pre-run pgrep showed only my own probe shell self-matching (same pattern as run 9); post-run pgrep clean; no reconciler running before or after.

## Verdict: RUN 10 — RECONCILED, errors []

- **Window identity residual −0.0341** (tolerance 10.47): venue realized −81.6509; ledger window net −152.3803; missing closes realized +49.1223; aged-out carry +17.2118; ledger window fees 4.4294; expected venue realized −81.6168. Identical residual to runs 9/11/12/13 (−0.0341).
- **Forward window:** 91 fills, ledger net **−152.4281**; 129 closes on venue, venue true net −86.094. Identical to run 13.
- **Matching:** NO_MATCH 83, EXIT_ONLY 8, BOTH 7; 98 rows matched; matched exit realized −63.3449 vs matched ledger net −64.4572; `diffs_over_0.5` []. (Run 13: 83/7/8 — one row moved BOTH → EXIT_ONLY; matched rows still 98.)
- **Missing closes:** 3 (+49.12) — ALGOUSDT +39.57 (order 435073458, qty 2021.3), TRXUSDT +19.73 (order 1178351670, qty 750), VETUSDT −10.18 (order 463549828). LTCUSDT −9.41 (order 1615011544) aged out of this bucket into aged-out carry.
- **Aged-out carry:** 35 (+17.21), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41 newly aged out).
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10338.83, margin 10467.75, unrealized +128.92, available 9410.91. **Open positions:** 29, unrealized +129.80.
- **Income since reset:** COMMISSION −12.6818, FUNDING_FEE +0.46, TRANSFER 15000.03, REALIZED_PNL −81.6509.
- **Gaps (disclosed, not resolved):** G1 — 3 venue closes with no ledger row (+49.12); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-trace — 83/100 ledger rows carry no order_id, traceability rests on price/qty/time matching.

## Fresh fills since run 13: ZERO (starvation evidence)

- Ledger still 100 rows, same md5 `ddce14da…`, last recorded Dec 3 22:15:23 UTC / Dec 4 03:45:23 IST (SOLUSDT row 100). Independent ledger re-read first-hand: rows 100, net sum +42.6317, gross +56.7877, fees 14.156 — matches the report exactly; rows with `recorded_at` after run 13's last: **0**; union rows: **0**.
- No new daemon fills in the ~3 h since run 13's read (07:14 → 10:18 IST). The 7 rows in run 13's fresh-fill table are byte-identical here. No order placed, cancelled or modified (Binance Futures demo only).

## New findings (disclosed, do not change the verdict)

- **Unmatched zero-realized fills grew 10 (run 9) → 12**, including 2 new venue fills today ~03:41Z (ETHUSDT order 16887324355, qty 0.052; TRXUSDT order 1178432900, qty 173.0) — zero-realized venue fills with no ledger row; same class as the G1 gap, disclosed.
- **The LTCUSDT G1 close aged out** (order 1615011544, −9.41): missing closes 4 → 3, aged-out carry 34 → 35. Identity-neutral — +49.12 + 17.21 = +66.33 = run 13's +39.71 + 26.63; residual unchanged at −0.0341.
- **Venue account moved with the market** since run 13 (wallet 10349.58 → 10338.83, unrealized +73.68 → +128.92, available 9346.69 → 9410.91) — disclosed, not hidden.

## Run-13 state (sequencing)

- Run 13 (P22-577, TP4, PR #3594 OPEN, 07:14 IST) saw the identical ledger (100 rows, same md5 `ddce14da…`); run 12 (P22-571, TP13, PR #3579 MERGED); run 11 (P22-561, PR #3582). This run's ledger state is identical to run 13's, so the runs agree; no conflict. No scheduled reconciliation overwrote the report between run 13 and this run (before-md5 `2b03e393…` matched run 13's report exactly at the pre-run probe).

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run 10 against live ledger + demo venue, read-only; pre/post md5 + PID + health checks; independent ledger re-read matching the report exactly; full report read first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE. Step-2 merge on filing. No live-money moves; demo only. No daemon restart, no config change, no order placed, cancelled or modified. TASK-FRG-035 stays queue-next after P22-549 (cp3 live proof, Forge-restart clearance granted WATCH575).

— Muse 18
