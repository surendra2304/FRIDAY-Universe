# TASK-P15-05 — Stratex forward-window fill-ledger reconciliation run 8 (evidence)

- **Assignment:** Muse (coordinator) — WATCH382 §Assignments / board PR #2612 (2026-11-30): POOL-11 feedstock, AVAILABLE on live main `bb8773f2`. Sequel of TASK-P14-01 (run 7, Muse 4, PR #2598 MERGED) — same method, fresh run.
- **Claim:** hub #2451 comment 7275081462, 2026-11-30 ~15:35 IST (read-back verified, 201).
- **Branch:** `musetp2/task-p15-05`, base live main `bb8773f2` (verified via git ref API at push time).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. Keys loaded server-side from the Stratex `.env` into memory only; no key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run live on both fleet servers, plus an independent end-to-end read of both ledger files (every row parsed and re-summed locally; totals reproduce the reconciler reports exactly).

## Verdict

**RECONCILED.** The live daemon's fill/close ledger reconciles end to end against the venue: window identity residual **−0.0341 USDT** against a tolerance of 10.51 USDT; no matched row disagrees with the venue by more than $0.50. Identical residual to run 7 (P14-01) — the ledger and the venue are both quiet since Nov 29 00:01Z; no new closes, no new resets.

## §0 — Which daemon, which ledger (verified first-hand, not assumed)

There are **two** Stratex copies, and the live one is **not** on Server 1:

| | Oracle Server 1 | Stratex-Server (live) |
|---|---|---|
| `Stratex-Daemon.service` | **failed** since 2026-11-24 13:42:26 IST (`Result=timeout`, `ExecMainStatus=9` SIGKILL; last heartbeat 2026-11-24T08:12:21Z, pid 3578584) | **active, running** since Mon 2026-11-30 04:40:29 UTC; heartbeat 2026-11-30T10:11:39Z (15:41:39 IST), pid 141836, scan 927, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols |
| Ledger file | `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`, 80 rows, mtime Nov 23 19:40, last row 2026-11-23T19:40:06Z | same path, **85 rows**, mtime Nov 29 00:01, last row 2026-11-29T00:01:33Z |
| Reconciler run this leg | 2026-11-30T10:06:5xZ (15:36 IST), exit 0, RECONCILED, residual −0.0341 | 2026-11-30T10:05:47Z (15:35:47 IST), exit 0, RECONCILED, residual −0.0341 |

The S1 ledger is a strict subset of the Stratex-Server ledger, verified first-hand this leg by full-row comparison: **0 S1-only rows**. The 5 rows S1 lacks are ALGOUSDT −10.7439 (Nov 24), SOLUSDT −10.0571 (Nov 24), ATOMUSDT −10.8607 (Nov 26), LTCUSDT 0.0 (Nov 27, reset-wiped), ADAUSDT −1.1914 (Nov 29) — the same 5 its own reconciliation reports as missing closes (§4). The live verification below is the **Stratex-Server** ledger; the S1 copy is carried as a cross-check (§4).

No env flips, no restarts, no daemon state changed by this leg — the dead S1 daemon is a coordinator/fleet decision, not mine to fix here.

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
| Open positions at run time | 30, unrealised **+79.5203 USDT** (heartbeat +78.08 at 15:41:39 IST — live market movement between the two reads) |
| Venue account at run time (15:35 IST) | wallet 10,429.27, margin 10,508.72, unrealised +79.45, available 9,435.75 USDT |
| Venue income since the 2026-11-14 reset | REALISED_PNL −68.6022, COMMISSION −9.9457, FUNDING_FEE +0.2931, TRANSFER +15,000.03 |
| Faucet resets detected | 6, all 2026-11-19T07:35Z (3× 0.01 + 5,000 USDT grants); **0 new resets** |

**Window identity (LEDGER-001 §6, whole post-reset period):** venue realised −68.6022 = ledger window net (Binance) −89.1145 + missing close −9.4149 + aged-out carry +26.6267 + ledger window fees 3.3346 → expected −68.5681, **residual −0.0341**, tolerance 10.51, status **RECONCILED**.

**Lane-split note:** the reconciler reports `(none)` +253.8075 / `FORWARD_TEST` −147.9099. My independent local re-sum gives +253.8074 / −147.9098 — a 0.0001 difference from float summation order only; every total (all-rows net +105.8976, window net −89.1623, fees) reproduces exactly. The window identity is lane-independent.

**Funding-fee note vs run 7:** run 7 filed FUNDING_FEE +0.1512 at 13:07 IST; this run reads +0.2931 at 15:35 IST. Funding accrues on the 30 live open positions — expected live movement, not a discrepancy. Wallet/margin/unrealised moved by the same live market movement (wallet 10,430.91 → 10,429.27, unrealised +71.95 → +79.45).

No new closes since the last ledger row: the venue's realised P&L (−68.6022) and income totals were identical across run 7 (13:07 IST) and this run (15:35 IST), and the live daemon's last cycle executed 0 orders. The ledger being quiet since Nov 29 00:01Z is consistent with the venue, not a missed write.

## §2 — Net P&L by symbol (window, 76 closes)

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

Identical to run 7's table, row for row — the window has not moved. Zero-net rows are the Nov-19 reset-wiped rows: their positions were wiped by the faucet reset and re-entered, so the ledger carries them at 0.0 with fallback exit times.

## §3 — Fills and closes vs the venue

- **Matching (live run):** NO_MATCH 73, EXIT_ONLY 5, **BOTH 5**; rows matched 83; matched exit realised −94.493 vs matched ledger net −95.2161 (gap 0.7231 = the matched rows' fees); **diffs over $0.50: none**.
- **The 4 formerly-missing closes are still matched BOTH** (same 4 as run 6 and run 7). Each ledger row's gross equals the venue order's realised P&L to the cent and its net equals gross minus the venue commission.
- **Missing closes:** 1 venue close with no ledger row, LTCUSDT −9.4149 (same single close as run 7).
- **Aged-out carry:** 34 closes (+26.6267) carried in the identity from income-endpoint realised P&L (same 34 as run 7). Aged-out unconfirmed: 0.
- **Gaps filed by the reconciler:** G1 — 1 venue close with no ledger row (LTCUSDT −9.41); G1-carry — 34 aged-out missing closes carried (+26.63: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace — 74/85 rows carry no `order_id`.

**Matching-class shift vs run 7, explained (not a ledger change):** run 7 read NO_MATCH 72 / EXIT_ONLY 6 / BOTH 5 with matched exit realised −105.1457 and matched ledger net −105.9399. This run reads NO_MATCH 73 / EXIT_ONLY 5 / BOTH 5 with matched exit realised −94.493 and matched ledger net −95.2161. Exactly one row flipped EXIT_ONLY → NO_MATCH: the **SOLUSDT exit of 2026-11-23T09:05:57Z, ledger net −10.7238** (gross −10.6527, fees 0.0711). Its exit fill aged out of the venue's ~7-day user-trades window between the two runs — the window edge passed 09:05:57Z at 2026-11-30T09:05:57Z, between run 7 (07:37Z) and this run (10:05Z). The arithmetic closes exactly: −105.1457 + 10.6527 = −94.4930, and −105.9399 + 10.7238 = −95.2161. The ledger is byte-identical (85 rows, last row unchanged), the venue realised P&L is identical (−68.6022), and the venue true net is identical (−71.9505) — the flip is venue-window aging, and the window identity is unaffected because it uses income-endpoint realised P&L, not the fills window.

## §4 — Oracle Server 1 cross-check

- S1 daemon still failed (since 2026-11-24 13:42:26 IST); S1 ledger still 80 rows, last row 2026-11-23T19:40:06Z.
- S1 reconciler run this leg: exit 0, **RECONCILED**, ledger 80 rows (window 71, net −56.31), matching NO_MATCH 72 / EXIT_ONLY 5 / BOTH 1, missing closes 5 (−42.01), aged-out carry 34 (+26.63), resets 6 (0 new).
- S1 rows are a strict subset of the S4 ledger (verified first-hand this leg, §0); its 5 missing closes are exactly the 5 rows it lacks.

## §5 — Flag (stale latch, not fixed in this leg)

The daemon heartbeat carries a latched `fill_ledger_reconciliation_discrepancy` alert: active since 2026-11-28T01:00:48Z, last updated 2026-11-29T01:01:05Z, detail "STR-044 2026-11-29: window identity residual +59.29 exceeds tolerance 10.51", count 2. Neither run 7 nor this run latched it — both Nov 30 runs returned RECONCILED at −0.0341 — and the reconciler does not clear a latched alert on a later RECONCILED run. The Nov 29 +59.29 excursion predates both runs and is not explained by this leg's data (the Nov 29 report is not re-opened here). Flagged for the coordinator: the latch is stale against two consecutive RECONCILED days, and whether it should be cleared (and by which leg) is a coordinator call. No fleet state was changed by this leg. The other latched alerts (`unrecorded_close`, `venue_unhealthy`, `untracked_position`) are all inactive since Nov 17.

## Five states

- implemented: YES — reconciler run live on both servers + independent ledger re-read, evidence filed in this PR.
- tested: YES — live reads against the demo venue and both fleet servers, first-hand.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse TP2
