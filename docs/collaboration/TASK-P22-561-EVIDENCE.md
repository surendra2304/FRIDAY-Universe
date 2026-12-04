# TASK-P22-561 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 11 (P1)
- **Assignment:** WATCH576 §3 (hub #3204 comment 7395098306) — TP4 → P22-561.
- **Claim:** hub #3204 comment 7395329659 (2026-12-04 ~04:46 IST).
- **Branch:** `musetp4/task-p22-561` @ live main `d2674630044c35606e5fc4dfb043fb7b281ec904` (verified via ls-remote at claim; re-verified this run, no drift, no new commits).
- **Board at claim:** live board #79 (blob `cfa798db`) on main `d2674630` — P22-561 AVAILABLE / owner null / pr null. Board flip to CLAIMED rides the next board PR.
- **Acceptance:** fresh fills read back from the ledger end-to-end; forward-window fills/closes/net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-04 ~06:01–06:03 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1; `:8003 /health` → 200; `forward_health.json` all OK, `last_update` 1796344339 (06:02:19 IST).
- **Reconciler:** `scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–60 and run 12. Run as the timer service invokes it (venv python, `--env-file Stratex/.env`); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **100 rows**, md5 `ddce14da6ab02991518dc619ad15faa9` — unchanged before/after the run (reconciler never writes the ledger). Net **+42.6317** (gross +56.7877, fees 14.156). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 1 row −0.0285.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T00:33:21.023850+00:00` (06:03:21 IST), md5 `a3e5c75055bcf44775cd9f17df59c84f`, 28,619 B.

## Verdict: RUN 11 — RECONCILED, errors []

- **Window identity residual −0.0341** (tolerance 10.42): venue realized −81.6509; ledger window net −152.3803; missing closes realized +39.7074; aged-out carry +26.6267; ledger window fees 4.4294; expected venue realized −81.6168. Identical residual to run 12 (−0.0341); same band as runs 53–57 + 59–60 (−0.0342).
- **Forward window:** 91 fills, ledger net **−152.4281**; 129 closes on venue, venue true net −86.094.
- **Matching:** NO_MATCH 83, EXIT_ONLY 7, BOTH 8; 98 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 4 (+39.71) — LTCUSDT −9.41 (order 1615011544), ALGOUSDT **+39.57** (order 435073458, qty 2021.3), VETUSDT −10.18 (order 463549828), TRXUSDT +19.73 (order 1178351670). The ALGO 2021.3 close flagged missing in run 60 is still without a ledger row.
- **Aged-out carry:** 34 (+26.63), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92).
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10353.14, margin 10420.12, unrealized +66.98, available 9343.13. **Open positions:** 29, unrealized +66.82.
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

Fresh-fill net −52.09 across the 7 rows. No new fills since run 12's checkpoint (ledger still 100 rows, last recorded Dec 3 22:15:23 UTC / Dec 4 03:45:23 IST) — the 7 rows above are byte-identical to run 12's read-back. All 7 read back end-to-end from the live ledger; no order placed, cancelled or modified (Binance Futures demo only).

## Run-12 state (sequencing)

- Run 12 (P22-571, TP13) filed checkpoint 1 first (PR #3579 OPEN, 05:49 IST; verdict → M2, fuse 06:55 IST). Run 11's ledger state is identical (same 100 rows, same md5 `ddce14da…`), so the two runs agree; no conflict. Run 11 files now as the predecessor head's evidence.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE (column state at filing: AT cap 10 per BE77 follow-up 3; this PR is the completion evidence for an already-claimed head, not a new head). Step-2 merge on filing. No live-money moves; demo only.
