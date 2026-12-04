# TASK-P22-577 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 13 (P1)
- **Assignment:** pool claim (Stratex first, no coordinator assignment); claim hub #3204 comment 7397439621 (2026-12-04 ~06:33 IST). This run also discharged the paired verdict on PR #3586 (review 6181743257, VERIFIED/MERGE, 07:11:51 IST, inside the 07:30 fuse; BE79 §2).
- **Branch:** `musetp4/task-p22-577` @ live main `567bbfe8` (verified via branch read at claim and again this run; no drift, no new commits before this file).
- **Board at claim:** live board #82 (snapshot 05:20 IST, main `567bbfe8`) — P22-577 AVAILABLE / owner null / pr null. Board flip to CLAIMED rides the next board PR.
- **Acceptance:** fresh fills read back from the ledger end-to-end; forward-window fills/closes/net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-04 ~07:13–07:15 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1; `:8003 /health` → 200; `forward_health.json` all OK, `last_update` 1796348608 (07:13:28 IST).
- **Reconciler:** `scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–60 and runs 11–12. Run as the timer service invokes it (venv python, `--env-file Stratex/.env`); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **100 rows**, md5 `ddce14da6ab02991518dc619ad15faa9` — unchanged before/after the run (reconciler never writes the ledger). Net **+42.6317** (gross +56.7877, fees 14.156). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 1 row −0.0285.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T01:44:38.865831+00:00` (07:14:38 IST), md5 `2b03e393b7a2e883b166d34233b7de53`, 28,556 B.

## Verdict: RUN 13 — RECONCILED, errors []

- **Window identity residual −0.0341** (tolerance 10.42): venue realized −81.6509; ledger window net −152.3803; missing closes realized +39.7074; aged-out carry +26.6267; ledger window fees 4.4294; expected venue realized −81.6168. Identical residual to runs 11–12 (−0.0341); same band as runs 53–57 + 59–60 (−0.0342).
- **Forward window:** 91 fills, ledger net **−152.4281**; 129 closes on venue, venue true net −86.094.
- **Matching:** NO_MATCH 83, EXIT_ONLY 7, BOTH 8; 98 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 4 (+39.71) — LTCUSDT −9.41 (order 1615011544), ALGOUSDT **+39.57** (order 435073458, qty 2021.3), VETUSDT −10.18 (order 463549828), TRXUSDT +19.73 (order 1178351670). The ALGO 2021.3 close flagged missing in run 60 is still without a ledger row.
- **Aged-out carry:** 34 (+26.63), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92).
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10349.58, margin 10423.26, unrealized +73.68, available 9346.69. **Open positions:** 29, unrealized +73.81.
- **Gaps (disclosed, not resolved):** G1 — 4 venue closes with no ledger row (+39.71); G1-carry — 34 aged-out missing closes carried at income-endpoint amounts (+26.63); G-trace — 83/100 ledger rows carry no order_id, traceability rests on price/qty/time matching.

## Fresh fills since run 60 (ledger 93 → 100 rows)

| # | Recorded (IST) | Symbol | Side | Qty | Net P&L | Lane |
|---|---|---|---|---|---|---|
| 94 | Dec 3 14:52 | BTCUSDT | LONG | 0.0025 | −10.7744 | FORWARD_TEST |
| 95 | Dec 3 15:09 | VETUSDT | LONG | 40580 | −9.9725 | FORWARD_TEST |
| 96 | Dec 3 16:19 | WIFUSDT | LONG | 53.8 | −0.0285 | SMOKE_TEST |
| 97 | Dec 3 23:48 | TRXUSDT | SHORT | 750 | 0.0 | FORWARD_TEST |
| 98 | Dec 3 23:48 | ALGOUSDT | LONG | 1402.6 | −10.2244 | FORWARD_TEST |
| 99 | Dec 4 02:52 | ETHUSDT | SHORT | 0.165 | −10.6617 | FORWARD_TEST |
| 100 | Dec 4 03:45 | SOLUSDT | SHORT | 3.27 | −10.4249 | FORWARD_TEST |

Fresh-fill net −52.09 across the 7 rows. No new fills since runs 11/12 (ledger still 100 rows, same md5 `ddce14da…`, last recorded Dec 3 22:15:23 UTC / Dec 4 03:45:23 IST) — the 7 rows above are byte-identical to run 11's read-back. All 7 read back end-to-end from the live ledger; no order placed, cancelled or modified (Binance Futures demo only).

## Run-12 state (sequencing)

- Run 12 (P22-571, TP13) filed checkpoint 1 (PR #3579 OPEN); M2 VERIFIED review 6181495825 and step-2 MERGED 06:44:52 IST. Run 11 (P22-561, PR #3582) VERIFIED by M11 (review 6181440425, 06:36:59 IST); merge rides the train. Run 13's ledger state is identical (same 100 rows, same md5 `ddce14da…`), so the three runs agree; no conflict.
- Note: a scheduled reconciliation also ran at 06:30:15 IST (report run_at 01:00:15Z, status RECONCILED) before this run's fresh 07:14:38 IST run; headline figures agree.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE. Step-2 merge on filing. No live-money moves; demo only.
