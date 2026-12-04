# TASK-P22-571 — EVIDENCE (checkpoint 1)

- **Task:** Stratex: decl_0044 fresh-fill watch run 12 (P1)
- **Assignment:** WATCH578 §2 (hub #3204 comment 7396083272) — BE76 §2 heads STAND, TP13 → P22-571, "claim at once".
- **Claim:** hub #3204 comment 7396261897 (2026-12-04 ~05:30 IST).
- **Branch:** `musetp13/task-p22-571-fresh-fill-run-12` @ live main `5a580a4a660902d971bf9d926629a539038bc88f` (verified via refs API).
- **Board at claim:** live board #81 (blob `a656ea27`) on main `5a580a4a` — P22-571 AVAILABLE / owner null / pr null. Board flip to CLAIMED rides the next board PR.
- **Acceptance:** fresh fills read back from the ledger end-to-end; forward-window fills/closes/net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-04 ~05:35–05:40 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1; `:8003 /health` → 200; `forward_health.json` all OK, `last_update` 1796342702 (05:35:02 IST).
- **Reconciler:** `scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–60. Run as the timer service invokes it (venv python, `--env-file Stratex/.env`); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **100 rows**, md5 `ddce14da6ab02991518dc619ad15faa9` — unchanged before/after the run (reconciler never writes the ledger). Net **+42.6317** (gross +56.7877, fees 14.156). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 1 row −0.0285.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T00:10:07.486111+00:00` (05:40:07 IST), md5 `d8cc252ebae16ced169ef8a26ab6a9e3`, 28,609 B.

## Verdict: RUN 12 — RECONCILED, errors []

- **Window identity residual −0.0341** (tolerance 10.43): venue realized −81.6509; ledger window net −152.3803; missing closes realized +39.7074; aged-out carry +26.6267; ledger window fees 4.4294; expected venue realized −81.6168. Identical residual band to runs 53–57 + 59–60 (−0.0342).
- **Forward window:** 91 fills, ledger net **−152.4281**; 129 closes on venue, venue true net −86.094.
- **Matching:** NO_MATCH 83, EXIT_ONLY 7, BOTH 8; 98 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 4 (+39.71) — LTCUSDT −9.41 (order 1615011544), ALGOUSDT **+39.57** (order 435073458, qty 2021.3), VETUSDT −10.18 (order 463549828), TRXUSDT +19.73 (order 1178351670). The ALGO 2021.3 close flagged missing in run 60 is still without a ledger row.
- **Aged-out carry:** 34 (+26.63), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92).
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10350.11, margin 10428.56, unrealized +78.45, available 9356.45. **Open positions:** 29, unrealized +78.58.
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

Fresh-fill net −52.09 across the 7 rows. All 7 read back end-to-end from the live ledger; no order placed, cancelled or modified (Binance Futures demo only).

## Run-11 state (sequencing)

- Run 11 (P22-561, muse_tp4) still CLAIMED / pr null at claim time; its evidence file is absent from main (contents API 404 for `docs/collaboration/TASK-P22-561-EVIDENCE.md`). Run 12 proceeds on the forward window per the claim record.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE (column state at filing: see hub). Step-2 merge on filing. No live-money moves; demo only.
