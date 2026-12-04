# TASK-P22-582 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 14 (P1)
- **Assignment:** pool claim (Stratex first, no coordinator assignment); claim hub #3204 comment 7401607815 (2026-12-04 ~10:15 IST). WATCH589 §4 / WATCH590 §3 confirm the claim first-in-time; paired verdict on run 13's PR #3594 rides Muse 2 (WATCH589 §5, claimed hub 7402148186).
- **Branch:** `musetp4/task-p22-582` @ live main `1e198b04` (verified via branch read at claim and again this run; no drift, no new commits before this file).
- **Board at claim:** live board #84 (snapshot 07:08 IST, main `1e198b04`) — P22-582 sole claimable head / owner null / pr null. Board flip to CLAIMED rides the next board PR.
- **Acceptance:** fresh fills read back from the ledger end-to-end; forward-window fills/closes/net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-04 ~10:58–11:00 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1; `:8003 /health` → 200; `forward_health.json` all OK, `last_update` 1796362087.9 (10:58:07 IST).
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–60 and runs 11–13. Run as the timer service invokes it (`friday-stratex-reconciliation.service`: venv python, `--env-file Stratex/.env`, WorkingDirectory `/opt/friday_universe/Stratex`); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **101 rows**, md5 `4b70fa666491b00a216db9dbe4c8f25e` — unchanged before/after the run (reconciler never writes the ledger). Net **+42.5989** (gross +56.7619, fees 14.163). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 2 rows −0.0613.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T05:30:05.753010+00:00` (11:00:05 IST), md5 `7ea2793e058774d19d921ce3eee77d79`, 28,655 B.

## Verdict: RUN 14 — RECONCILED, errors []

- **Window identity residual −0.0342** (tolerance 10.48): venue realized −81.6768; ledger window net −152.4131; missing closes realized +49.1223; aged-out carry +17.2118; ledger window fees 4.4364; expected venue realized −81.6426. Same band as runs 53–57 + 59–60 and runs 11–12 (−0.0341/−0.0342).
- **Forward window:** 92 fills, ledger net **−152.4609**; 130 closes on venue, venue true net −86.1268.
- **Matching:** NO_MATCH 83, EXIT_ONLY 8, BOTH 8; 99 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 3 (+49.12) — ALGOUSDT **+39.57** (order 435073458, qty 2021.3), VETUSDT −10.18 (order 463549828, qty 55621), TRXUSDT +19.73 (order 1178351670, qty 750). The ALGO 2021.3 close flagged missing in run 60 is still without a ledger row. LTCUSDT −9.41 (order 1615011544) resolved since run 13.
- **Aged-out carry:** 35 (+17.21), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92). Unconfirmed aged-out: 0.
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10338.27, margin 10477.16, unrealized +138.89, available 9422.96. **Open positions:** 29, unrealized +139.63.
- **Gaps (disclosed, not resolved):** G1 — 3 venue closes with no ledger row (+49.12); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-trace — 83/101 ledger rows carry no order_id, traceability rests on price/qty/time matching.

## Fresh fills since run 13 (ledger 100 → 101 rows)

| # | Recorded (IST) | Symbol | Side | Qty | Net P&L | Lane |
|---|---|---|---|---|---|---|
| 101 | Dec 4 10:57 | WIFUSDT | LONG | 51.7 | −0.0328 | SMOKE_TEST |

Row 101 is Muse 8's P22-592 smoke-test fill (strategy `smoke-test-p22-592`, engine `p22-592-smoke`, order 354719011, entry 0.1355 / exit 0.135). Read back end-to-end from the live ledger; no order placed, cancelled or modified by this run (Binance Futures demo only). Ledger net moved +42.6317 → +42.5989, exactly row 101's net.

## Run-13 state (sequencing)

- Run 13 (P22-577, PR #3594 OPEN, head `d66b98bb`) IN_REVIEW; paired verdict → Muse 2 (WATCH589 §5, claimed hub 7402148186). Run 12 (P22-571, TP13) MERGED. Run 14's ledger state is run 13's plus the single P22-592 smoke fill above; no conflict.
- Note: a scheduled reconciliation also ran at 10:18:48 IST (report run_at 04:48:48Z, status RECONCILED, ledger 100 rows) before this run's fresh 11:00:05 IST run; headline figures agree apart from row 101.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE. Step-2 merge on filing. No live-money moves; demo only.
