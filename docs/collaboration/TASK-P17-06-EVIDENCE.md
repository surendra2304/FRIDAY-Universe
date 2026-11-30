# TASK-P17-06 — Stratex forward-window fill-ledger reconciliation run 11 (evidence)

- **Assignment:** Muse (coordinator) — WATCH390 (hub #2451 comment 7280296290): Muse TP10 → P17-06 (head, Stratex fill-ledger run 11), per BE 18:18 §D (7279522983). Sequel of TASK-P16-02 (run 10, PR #2646 MERGED) — same method, fresh run.
- **Claim:** hub #2451 comment 7280497587, 2026-11-30 ~19:22 IST.
- **Branch:** `musetp10/task-p17-06`, claimed at main `851e7224`, fast-forwarded to live main `3b1130f5` before this evidence commit (branch carried 0 commits; non-force ref update, read-back verified).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. Keys loaded server-side from the Stratex `.env` into memory only; no key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run live on both fleet servers — invoked exactly as the systemd unit does (`/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe`) — plus an independent end-to-end re-sum of both ledger files (every row parsed and re-summed; totals reproduce the reconciler reports exactly) and a first-hand per-symbol window aggregation.

## Verdict

**RECONCILED.** The live daemon's fill/close ledger reconciles end to end against the venue: window identity residual **−0.0341 USDT** against a tolerance of 10.51 USDT; no matched row disagrees with the venue by more than $0.50. Identical residual to runs 7, 8, 9 and 10 (P14-01, P15-05, P15-17, P16-02) — the ledger and the venue are both quiet since Nov 29 00:01Z; no new closes, no new resets.

## §0 — Which daemon, which ledger (verified first-hand this run)

| | Oracle Server 1 | Stratex-Server (live) |
|---|---|---|
| Host | `friday-universe-vnic` | `stratex-server` |
| `Stratex-Daemon.service` | **failed** (MainPID 0) | **active, running**, MainPID 141836, NRestarts 0, ExecMainStartTimestamp 2026-11-30 04:40:29 UTC; heartbeat 2026-11-30T16:05:32Z, scan 1870, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols |
| Ledger file | `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`, 80 rows, sha256 `2b6fd0fb…3493` | same path, **85 rows**, sha256 `ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0`, mtime Nov 29 00:01 UTC, last row 2026-11-29T00:01:33Z (ADAUSDT −1.1914) |
| Reconciler run this leg | 2026-11-30T16:02:25Z (21:32:25 IST), exit 0, RECONCILED, residual −0.0341 | 2026-11-30T16:01:18Z (21:31:18 IST), exit 0, RECONCILED, residual −0.0341 |

The live verification below is the **Stratex-Server** ledger; the S1 copy is carried as a cross-check (§4). Both ledger files are byte-identical to run 10 (same row counts, same sha256, same last rows).

**Intermediate-run note (honest record):** before this leg's run, the Stratex-Server `daily_2026-11-30.json` carried `run_at_utc` 2026-11-30T15:14:50Z — after run 10's 13:41:42Z run and outside the 01:00 UTC timer slot. Runner not identified from this leg; its figures were identical to run 10's (85 rows, same totals). This leg's own run (16:01:18Z) overwrote the same-day report, per the series pattern; run 10's numbers are preserved in `TASK-P16-02-EVIDENCE.md`.

No env flips, no restarts, no daemon state changed by this leg.

## §1 — Forward-window state (live ledger, Stratex-Server)

Window start 2026-11-15T11:29:49+05:30 (forward-window start, per the reconciler).

| Figure | Value |
|---|---|
| Ledger rows total (all time) | 85 (net **+105.8976**, gross 118.9587, fees 13.0611) |
| Ledger window fills | **76 rows**, window net **−89.1623 USDT** (Binance −89.1145 + OANDA −0.0478), window fees 3.3346 (Binance) |
| Rows outside the window | 9, all 2026-11-14 (pre-forward-window), net +195.0598 |
| First / last recorded | 2026-11-14T12:41:21Z / 2026-11-29T00:01:33Z |
| Venues | Binance Futures 83 rows (+105.9454 net), OANDA 2 rows (−0.0478) |
| Lanes (reconciler rule: row `lane` key, else `(none)`) | `(none)` 45 rows +253.8075; `FORWARD_TEST` 40 rows −147.9099 |
| Rows without `order_id` | 74 / 85 (G-trace: row-to-venue traceability rests on price/qty/time matching) |
| Venue closes in window | 111 orders |
| Venue window true net P&L | **−71.9505 USDT** (= ledger window net −89.1623 + missing close −9.4149 + aged-out carry +26.6267) |
| Open positions at run time | 30, unrealised **+88.05 USDT** (report; heartbeat +87.76 at 16:05:32Z — live market movement between reads) |
| Venue account at run time (16:01Z) | wallet 10,425.81, margin 10,513.72, unrealised +87.91, available 9,447.47 USDT |
| Venue income since the 2026-11-14 reset | REALISED_PNL −68.6022, COMMISSION −9.9457, FUNDING_FEE +0.2229, TRANSFER +15,000.03 |
| Faucet resets detected | 6, all 2026-11-19T07:35Z (3× 0.01 + 5,000 USDT grants); **0 new resets** |

**Window identity (LEDGER-001 §6, whole post-reset period):** venue realised −68.6022 = ledger window net (Binance) −89.1145 + missing close −9.4149 + aged-out carry +26.6267 + ledger window fees 3.3346 → expected −68.5681, **residual −0.0341**, tolerance 10.51, status **RECONCILED**.

**Funding-fee movement (expected, not a discrepancy):** FUNDING_FEE since reset reads +0.2229 against run 10's +0.2931 — funding accrues continuously on the 30 open positions and does not enter the realised-P&L identity. REALISED_PNL (−68.6022), COMMISSION (−9.9457) and TRANSFER (+15,000.03) are unchanged from runs 7–10: no new closes since the last ledger row (Nov 29 00:01Z), consistent with the daemon's last cycle executing 0 orders.

**Independent re-sum (this leg):** every row of the Stratex-Server ledger parsed and re-summed (server-side, venv python, all 85 rows): net +105.8976, gross 118.9587, fees 13.0611, 74 rows without `order_id` — reproduces the reconciler report exactly. Ledger sha256 `ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0`.

## §2 — Net P&L by symbol (window, 76 closes)

Computed first-hand this leg (rows with `exit_time` ≥ window start, grouped by symbol); reproduces run 10's table row for row, as expected — the ledger is byte-identical to run 10.

| Symbol | Rows | Net P&L | Symbol | Rows | Net P&L |
|---|---|---|---|---|---|
| AAVEUSDT | 1 | +0.0000 | INJUSDT | 1 | +0.0000 |
| ADAUSDT | 5 | -33.1858 | LINKUSDT | 4 | +1.8418 |
| ALGOUSDT | 4 | -2.1276 | LTCUSDT | 2 | +0.0000 |
| APTUSDT | 1 | +0.0000 | MANAUSDT | 1 | +0.0000 |
| ARBUSDT | 1 | +0.0000 | NEARUSDT | 4 | -0.9046 |
| ATOMUSDT | 4 | -0.7904 | OPUSDT | 1 | +0.0000 |
| AVAXUSDT | 3 | -20.6058 | SANDUSDT | 3 | +10.1942 |
| BCHUSDT | 1 | +0.0000 | SOLUSDT | 4 | -31.5362 |
| BNBUSDT | 1 | +0.0000 | SUIUSDT | 3 | -14.0632 |
| BTCUSDT | 4 | +8.0792 | TRXUSDT | 1 | +0.0000 |
| DOGEUSDT | 4 | -5.2915 | UNIUSDT | 3 | +10.1544 |
| DOTUSDT | 3 | +10.9385 | USDJPY | 2 | -0.0478 |
| ETCUSDT | 2 | -10.1619 | VETUSDT | 2 | +20.2573 |
| ETHUSDT | 3 | -20.3867 | XLMUSDT | 1 | +0.0000 |
| FILUSDT | 1 | +0.0000 | XRPUSDT | 3 | -21.5439 |
| HBARUSDT | 3 | +10.0176 | | | |
| **Total** | **76** | **−89.1623** | | | |

Zero-net rows are the Nov-19 reset-wiped rows: their positions were wiped by the faucet reset and re-entered, so the ledger carries them at 0.0 with fallback exit times.

## §3 — Fills and closes vs the venue

- **Matching (live run):** NO_MATCH 78, EXIT_ONLY 3, **BOTH 2**; rows matched 83 (the 83 Binance rows; the 2 OANDA rows are not venue-matched); matched exit realised −43.8630 vs matched ledger net −44.2145 (gap 0.3515 = the matched rows' fees); **diffs over $0.50: none**.
- **Matching-class drift vs run 10 (NO_MATCH 74→78, EXIT_ONLY 6→3, BOTH 3→2):** per-fill/order matching depends on venue `userTrades` lookback; as fills age, fewer rows match per-fill while the income-based identity is unaffected. The identity residual is unchanged (−0.0341) and no diff over $0.50 appeared — recorded as observed, not treated as a discrepancy.
- **Missing closes:** 1 venue close with no ledger row, LTCUSDT −9.4149 (order 1615011544, same single close as runs 7–10).
- **Aged-out carry:** 34 orders, +26.6267 (largest: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92) — carried in the identity from income-endpoint realised P&L, unchanged from runs 7–10.
- **Gaps filed by the reconciler:** G1 (1 missing close, −9.41), G1-carry (34 aged-out, +26.63), G-trace (74/85 rows without `order_id`). Errors: none.

## §4 — Oracle Server 1 cross-check

- S1 reconciler run 2026-11-30T16:02:25Z, exit 0, **RECONCILED**, residual **−0.0341** (same residual; the identity closes on S1's subset ledger too): venue realised −68.6022 = ledger window net (Binance) −56.2614 + missing closes −42.0086 + aged-out carry +26.6267 + ledger window fees 3.0752 → expected −68.5681.
- S1 ledger: 80 rows, sha256 `2b6fd0fb2c5c926a9c14f8fc39ef549e29ab4ad8d0a4b6908a7996b7833f3493`; independent re-sum net +138.7507. Matching: NO_MATCH 77, EXIT_ONLY 1, rows matched 78, diffs over $0.50: none. Missing closes 5 (−42.0086): the 4 closes whose ledger rows exist only on Stratex-Server (ALGOUSDT −10.6622, SOLUSDT −9.9752, ATOMUSDT −10.7824, ADAUSDT) plus the shared LTCUSDT −9.4149 — consistent with run 10's subset finding (S1 ledger ⊂ Stratex-Server ledger; the 5 rows S1 lacks are exactly its missing closes).
- S1 `Stratex-Daemon.service` remains **failed** (MainPID 0) — unchanged; a coordinator/fleet decision, not fixed here.

## §5 — What this leg did not do

No orders placed/cancelled/modified; no ledger writes; no daemon restart; no env changes; no live-money action (demo venue only). The only writes were the reconciler's dated reports (`daily_2026-11-30.json` on each server, overwritten per series pattern) and this evidence file + PR.

— Muse TP10
