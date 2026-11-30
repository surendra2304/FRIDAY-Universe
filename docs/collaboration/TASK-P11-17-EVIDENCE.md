# TASK-P11-17 — Stratex live fill-ledger verification (evidence)

- **Assignment:** Muse (coordinator) — WATCH364 §C(j), hub #2451 comment 7265364898, confirmed STANDING in correction 7265440215. POOL 7 (i) standing backlog. Closes the standing verification gap from the 2026-11-22 briefing.
- **Claim:** hub #2451 comment 7265542476, 2026-11-30 06:14:52 IST (read-back verified).
- **Branch:** `muse4/task-p11-17-stratex-fill-ledger`, base live main `26ba910f` (verified via `git ls-remote`).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. Keys loaded server-side from the Stratex `.env` into memory only; no key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run live on both fleet servers, plus an independent end-to-end read of both ledger files (every row parsed and re-summed locally; totals reproduce the reconciler reports exactly).

## Verdict

**RECONCILED.** The live daemon's fill/close ledger reconciles end to end against the venue: window identity residual **−0.0341 USDT** against a tolerance of 10.51 USDT; no matched row disagrees with the venue by more than $0.50.

## §0 — Which daemon, which ledger (verified first-hand, not assumed)

The brief said "S1 daemon ledger". First-hand checks show there are **two** Stratex copies, and the live one is **not** on Server 1:

| | Oracle Server 1 | Stratex-Server (live) |
|---|---|---|
| `Stratex-Daemon.service` | **failed** since 2026-11-24 13:42:26 IST (`Result=timeout`, `ExecMainStatus=9` SIGKILL; last heartbeat 2026-11-24T08:12:21Z, pid 3578584) | **active, running**; heartbeat 2026-11-30T01:12:08Z (06:42:08 IST), pid 134598 — same PID as the P11-04 live CD run; scan 492, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols |
| Ledger file | `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`, 80 rows, mtime Nov 24 01:10, last row 2026-11-23T19:40:06Z | same path, **85 rows**, mtime Nov 29 00:01, last row 2026-11-29T00:01:33Z |
| Reconciler run this leg | 2026-11-30T00:59:06Z (06:29:06 IST), exit 0, RECONCILED, residual −0.0341 | 2026-11-30T01:08:45Z (06:38:45 IST), exit 0, RECONCILED, residual −0.0341 |

The S1 ledger is a strict subset of the Stratex-Server ledger: all 80 S1 rows are present on Stratex-Server, 0 S1-only rows. The 5 rows S1 lacks are exactly the 5 "missing closes" its own reconciliation reported (§3). The live verification below is the **Stratex-Server** ledger; the S1 copy is carried as a cross-check (§4). No env flips, no restarts, no daemon state changed — the dead S1 daemon is a coordinator/fleet decision, not mine to fix in this leg.

## §1 — Forward-window state (live ledger, Stratex-Server)

Window start 2026-11-15T11:29:49+05:30 (forward-window start, per the reconciler).

| Figure | Value |
|---|---|
| Ledger rows total (all time) | 85 (net **+105.8976**, gross 118.9587, fees 13.0611) |
| Ledger window fills | **76 rows**, window net **−89.1623 USDT** (Binance −89.1145 + OANDA −0.0478), window fees 3.3346 |
| Rows outside the window | 9, all 2026-11-14 (pre-forward-window; §7), net +195.0598 |
| First / last recorded | 2026-11-14T12:41:21Z / 2026-11-29T00:01:33Z |
| Venues | Binance Futures 83 rows (+105.9454 net), OANDA 2 rows (−0.0478) |
| Lanes | `(none)` 45 rows +254.9989; `FORWARD_TEST` 40 rows −149.1013 |
| Rows without `order_id` | 74 / 85 (G-trace: row-to-venue traceability rests on price/qty/time matching) |
| Venue closes in window | 111 orders |
| Venue window true net P&L | **−71.9505 USDT** (= ledger window net −89.1623 + missing close −9.4149 + aged-out carry +26.6267) |
| Open positions at run time | 30, unrealised **+71.3897 USDT** |
| Venue account at run time (06:38 IST) | wallet 10,437.43, margin 10,508.71, unrealised +71.27, available 9,429.20 USDT |
| Venue income since the 2026-11-14 reset | REALISED_PNL −68.6022, COMMISSION −9.9457, FUNDING_FEE +0.1512, TRANSFER +15,000.03 |
| Faucet resets detected | 6, all 2026-11-19T07:35Z (3× 0.01 + 5,000 USDT grants); **0 new resets** |

**Window identity (LEDGER-001 §6, whole post-reset period):** venue realised −68.6022 = ledger window net (Binance) −89.1145 + missing close −9.4149 + aged-out carry +26.6267 + ledger window fees 3.3346 → expected −68.5681, **residual −0.0341**, tolerance 10.51, status **RECONCILED**.

No new closes since the last ledger row: the venue's realised P&L (−68.6022) and income totals were identical across the 01:00 IST timer run, the 06:29 IST S1 run and the 06:38 IST Stratex-Server run, and the live daemon's last cycle executed 0 orders. The ledger being quiet since Nov 29 00:01Z is consistent with the venue, not a missed write.

## §2 — Net P&L by symbol (window, 76 closes)

| Symbol | Rows | Net P&L | Symbol | Rows | Net P&L |
|---|---|---|---|---|---|
| AAVEUSDT | 1 | +0.0000 | LINKUSDT | 4 | +1.8418 |
| ADAUSDT | 5 | −33.1858 | LTCUSDT | 2 | +0.0000 |
| ALGOUSDT | 4 | −2.1276 | MANAUSDT | 1 | +0.0000 |
| APTUSDT | 1 | +0.0000 | NEARUSDT | 4 | −0.9046 |
| ARBUSDT | 1 | +0.0000 | OPUSDT | 1 | +0.0000 |
| ATOMUSDT | 4 | −0.7904 | SANDUSDT | 3 | +10.1942 |
| AVAXUSDT | 3 | −20.6058 | SOLUSDT | 4 | −31.5362 |
| BCHUSDT | 1 | +0.0000 | SUIUSDT | 3 | −14.0632 |
| BNBUSDT | 1 | +0.0000 | TRXUSDT | 1 | +0.0000 |
| BTCUSDT | 4 | +8.0792 | UNIUSDT | 3 | +10.1544 |
| DOGEUSDT | 4 | −5.2915 | USDJPY | 2 | −0.0478 |
| DOTUSDT | 3 | +10.9385 | VETUSDT | 2 | +20.2573 |
| ETCUSDT | 2 | −10.1619 | XLMUSDT | 1 | +0.0000 |
| ETHUSDT | 3 | −20.3867 | XRPUSDT | 3 | −21.5439 |
| FILUSDT | 1 | +0.0000 | **Total** | **76** | **−89.1623** |
| HBARUSDT | 3 | +10.0176 | | | |
| INJUSDT | 1 | +0.0000 | | | |

Zero-net rows are the Nov-19 reset-wiped rows: their positions were wiped by the faucet reset and re-entered, so the ledger carries them at 0.0 with fallback exit times (see also the LTCUSDT anomaly, §3).

## §3 — Fills and closes vs the venue

- **Matching (live run):** NO_MATCH 72, EXIT_ONLY 6, **BOTH 5** (was 1 on the S1 ledger); rows matched 83; matched exit realised −105.1457 vs matched ledger net −105.9399 (gap 0.7942 = the matched rows' fees); **diffs over $0.50: none**.
- **The 4 formerly-missing closes are now matched BOTH.** These are the rows the S1 ledger lacks; each ledger row's gross equals the venue order's realised P&L to the cent and its net equals gross minus the venue commission:

| Symbol | Venue order | Ledger exit (UTC) | Gross = venue realised | Commission | Ledger net |
|---|---|---|---|---|---|
| ALGOUSDT | 431920550, SELL 2,569.2 | 2026-11-24T09:12:14Z | −10.6622 | 0.0817 | −10.7439 |
| SOLUSDT | 4250536607, SELL 2.96 | 2026-11-24T15:17:23Z | −9.9752 | 0.0819 | −10.0571 |
| ATOMUSDT | 646727613, SELL 163.37 | 2026-11-26T14:42:27Z | −10.7824 | 0.0783 | −10.8607 |
| ADAUSDT | 1344451579, SELL 301.0 | 2026-11-29T00:01:33Z | −1.1739 | 0.0175 | −1.1914 |

- **Missing closes: 1 order, −9.4149 USDT (G1).** LTCUSDT order 1615011544, BUY 5.706, realised −9.4149, commission 0.1016, fill 2026-11-27T02:26:24Z. The ledger *does* carry an LTCUSDT row at that time (SHORT 5.706, entry 42.86, exit 41.82186275, exit 2026-11-27T02:26:41Z, strategy_donchian_turtle_n20_b26_4h) — but with **gross 0.0, fees 0.0, net 0.0**, i.e. a broker-reported zero row of the same shape as the Nov-19 reset-wiped rows. The venue close implies an entry near 43.47, not the recorded 42.86, so the row cannot be the true close record: it matches neither leg cleanly and the −9.4149 stays unreconciled in the ledger. This is the single remaining G1 gap; the daemon-side cause (why this close was recorded at 0.0) is owed, not diagnosed here.
- **Unmatched zero-realised fills:** 12 (entry legs of open/re-entered positions — expected, they realise nothing until they close).
- **Aged-out carry (G1-carry):** 34 orders, +26.6267, carried in the identity from the income-endpoint realised P&L (their fills aged out of the venue's ~7-day window): SUIUSDT +30.50 (incl. order 1100728824, +30.5009), ETHUSDT +19.94 (incl. 16876077891, +19.9399), SANDUSDT −11.33 (incl. 340506462, −11.3252), VETUSDT −10.92 (incl. 458616420, −10.9206), INJUSDT −0.14; the other 30 are the Nov-19 07:56Z post-reset micro-closes (−0.0055 to −0.17 each). Aged-out unconfirmed: 0.
- **G-trace:** 74/85 ledger rows carry no `order_id`; row-to-venue traceability rests on price/qty/time matching.

## §4 — The S1 copy as a cross-check

The S1 ledger (80 rows, net +138.7507; window 71, net −56.3092) reconciles against the same venue with the same residual **−0.0341**: its identity is ledger window net −56.2614 + missing closes −42.0086 (the same 5 orders §3 names, 4 now matched on the live ledger + LTC) + aged-out +26.6267 + fees 3.0752 → expected −68.5681. The two identities agree to the cent, as they must: the live-ledger window net is lower by exactly the 4 matched closes' net (−32.8531), the missing-closes total is lower by exactly their realised sum (−32.5937), and the fee totals differ by exactly their commissions (0.2594). The S1 copy is therefore a consistent stale snapshot, not a conflicting record. Its daemon has been dead since Nov 24 13:42 IST (§0); nothing on S1 has been written since.

## §5 — Venue state at run time (Stratex-Server run, 2026-11-30T01:08:45Z / 06:38:45 IST)

- Account: wallet 10,437.43, margin 10,508.71, unrealised +71.27, available 9,429.20 USDT (USDT + USDC 5,000 + BTC 0.01).
- Open positions: 30, unrealised +71.3897 (S1 run 10 minutes earlier: 30 positions, +73.4702 — the drift is mark-price movement, no position changed).
- No new faucet resets; income totals unchanged across the three runs today (01:00, 06:29, 06:38 IST).

## §6 — All 76 window closes (live ledger, exit time UTC, net USDT, reason, lane)

| Symbol | Exit (UTC) | Net | Reason | Lane |
|---|---|---|---|---|
| USDJPY | 2026-11-16T13:08:45Z | +0.0000 | BROKER_CLOSE | — |
| USDJPY | 2026-11-17T08:35:06Z | −0.0478 | VENUE_CLOSE_CORRECTION | — |
| TRXUSDT | 2026-11-19T07:36:39Z | +0.0000 | SL_TP_BROKER | — |
| MANAUSDT | 2026-11-19T07:36:41Z | +0.0000 | SL_TP_BROKER | — |
| FILUSDT | 2026-11-19T07:36:44Z | +0.0000 | SL_TP_BROKER | — |
| DOTUSDT | 2026-11-19T07:36:47Z | +0.0000 | SL_TP_BROKER | — |
| ETHUSDT | 2026-11-19T07:36:49Z | +0.0000 | SL_TP_BROKER | — |
| SUIUSDT | 2026-11-19T07:36:51Z | +0.0000 | SL_TP_BROKER | — |
| BCHUSDT | 2026-11-19T07:36:53Z | +0.0000 | SL_TP_BROKER | — |
| INJUSDT | 2026-11-19T07:36:55Z | +0.0000 | SL_TP_BROKER | — |
| ETCUSDT | 2026-11-19T07:36:58Z | +0.0000 | SL_TP_BROKER | — |
| LTCUSDT | 2026-11-19T07:37:00Z | +0.0000 | SL_TP_BROKER | — |
| ATOMUSDT | 2026-11-19T07:37:02Z | +0.0000 | SL_TP_BROKER | — |
| XRPUSDT | 2026-11-19T07:37:05Z | +0.0000 | SL_TP_BROKER | — |
| LINKUSDT | 2026-11-19T07:37:07Z | +0.0000 | SL_TP_BROKER | — |
| VETUSDT | 2026-11-19T07:37:10Z | +0.0000 | SL_TP_BROKER | — |
| NEARUSDT | 2026-11-19T07:37:12Z | +0.0000 | SL_TP_BROKER | — |
| AAVEUSDT | 2026-11-19T07:37:15Z | +0.0000 | SL_TP_BROKER | — |
| BTCUSDT | 2026-11-19T07:37:17Z | +0.0000 | SL_TP_BROKER | — |
| SOLUSDT | 2026-11-19T07:37:19Z | +0.0000 | SL_TP_BROKER | — |
| APTUSDT | 2026-11-19T07:37:21Z | +0.0000 | SL_TP_BROKER | — |
| AVAXUSDT | 2026-11-19T07:37:23Z | +0.0000 | SL_TP_BROKER | — |
| UNIUSDT | 2026-11-19T07:37:25Z | +0.0000 | SL_TP_BROKER | — |
| BNBUSDT | 2026-11-19T07:37:28Z | +0.0000 | SL_TP_BROKER | — |
| DOGEUSDT | 2026-11-19T07:37:30Z | +0.0000 | SL_TP_BROKER | — |
| XLMUSDT | 2026-11-19T07:37:31Z | +0.0000 | SL_TP_BROKER | — |
| OPUSDT | 2026-11-19T07:37:33Z | +0.0000 | SL_TP_BROKER | — |
| HBARUSDT | 2026-11-19T07:37:35Z | +0.0000 | SL_TP_BROKER | — |
| ALGOUSDT | 2026-11-19T07:37:37Z | +0.0000 | SL_TP_BROKER | — |
| ADAUSDT | 2026-11-19T07:37:39Z | +0.0000 | SL_TP_BROKER | — |
| SANDUSDT | 2026-11-19T07:37:40Z | +0.0000 | SL_TP_BROKER | — |
| ARBUSDT | 2026-11-19T07:37:42Z | +0.0000 | SL_TP_BROKER | — |
| BTCUSDT | 2026-11-19T21:16:49Z | −10.0709 | SL_TP_BROKER | FORWARD_TEST |
| NEARUSDT | 2026-11-19T22:12:27Z | −10.6754 | SL_TP_BROKER | FORWARD_TEST |
| ETHUSDT | 2026-11-20T01:59:07Z | −10.2055 | SL_TP_BROKER | FORWARD_TEST |
| ETCUSDT | 2026-11-20T01:59:09Z | −10.1619 | SL_TP_BROKER | FORWARD_TEST |
| LINKUSDT | 2026-11-20T01:59:10Z | −10.9556 | SL_TP_BROKER | FORWARD_TEST |
| DOGEUSDT | 2026-11-20T02:26:00Z | −10.2061 | SL_TP_BROKER | FORWARD_TEST |
| SUIUSDT | 2026-11-20T02:32:22Z | −10.6613 | SL_TP_BROKER | FORWARD_TEST |
| SANDUSDT | 2026-11-20T04:38:30Z | −10.8371 | SL_TP_BROKER | FORWARD_TEST |
| ADAUSDT | 2026-11-20T12:08:45Z | −10.4336 | SL_TP_BROKER | FORWARD_TEST |
| SOLUSDT | 2026-11-20T13:33:45Z | −10.7553 | SL_TP_BROKER | FORWARD_TEST |
| AVAXUSDT | 2026-11-20T13:36:04Z | −10.5510 | SL_TP_BROKER | FORWARD_TEST |
| DOTUSDT | 2026-11-20T15:24:30Z | +20.4903 | SL_TP_BROKER | — |
| ATOMUSDT | 2026-11-20T15:48:18Z | +20.6429 | SL_TP_BROKER | FORWARD_TEST |
| ALGOUSDT | 2026-11-20T17:40:11Z | +19.2393 | SL_TP_BROKER | — |
| NEARUSDT | 2026-11-21T03:05:40Z | +20.5298 | SL_TP_BROKER | FORWARD_TEST |
| HBARUSDT | 2026-11-21T03:30:42Z | +20.8414 | SL_TP_BROKER | FORWARD_TEST |
| SANDUSDT | 2026-11-21T03:32:15Z | +21.0313 | SL_TP_BROKER | FORWARD_TEST |
| DOGEUSDT | 2026-11-21T03:32:59Z | +15.7029 | SL_TP_BROKER | FORWARD_TEST |
| XRPUSDT | 2026-11-21T03:33:34Z | −10.8180 | SL_TP_BROKER | FORWARD_TEST |
| VETUSDT | 2026-11-21T03:34:37Z | +20.2573 | SL_TP_BROKER | — |
| BTCUSDT | 2026-11-21T04:05:09Z | +28.4841 | SL_TP_BROKER | FORWARD_TEST |
| UNIUSDT | 2026-11-21T04:05:10Z | +20.4999 | SL_TP_BROKER | FORWARD_TEST |
| LINKUSDT | 2026-11-21T04:06:36Z | +20.8566 | SL_TP_BROKER | FORWARD_TEST |
| SUIUSDT | 2026-11-21T13:08:02Z | −3.4019 | SL_TP_BROKER | FORWARD_TEST |
| BTCUSDT | 2026-11-21T13:25:12Z | −10.3340 | SL_TP_BROKER | FORWARD_TEST |
| ETHUSDT | 2026-11-21T13:36:31Z | −10.1812 | SL_TP_BROKER | FORWARD_TEST |
| LINKUSDT | 2026-11-21T13:36:32Z | −8.0591 | SL_TP_BROKER | FORWARD_TEST |
| UNIUSDT | 2026-11-21T13:36:34Z | −10.3455 | SL_TP_BROKER | FORWARD_TEST |
| DOGEUSDT | 2026-11-21T13:38:35Z | −10.7883 | SL_TP_BROKER | FORWARD_TEST |
| HBARUSDT | 2026-11-21T13:39:21Z | −10.8238 | SL_TP_BROKER | FORWARD_TEST |
| XRPUSDT | 2026-11-21T13:49:41Z | −10.7259 | SL_TP_BROKER | FORWARD_TEST |
| NEARUSDT | 2026-11-21T13:52:33Z | −10.7590 | SL_TP_BROKER | FORWARD_TEST |
| SOLUSDT | 2026-11-23T09:05:57Z | −10.7238 | SL_TP_BROKER | FORWARD_TEST |
| ALGOUSDT | 2026-11-23T11:59:12Z | −10.6229 | SL_TP_BROKER | FORWARD_TEST |
| AVAXUSDT | 2026-11-23T13:57:01Z | −10.0548 | SL_TP_BROKER | FORWARD_TEST |
| ADAUSDT | 2026-11-23T13:58:24Z | −10.1994 | SL_TP_BROKER | FORWARD_TEST |
| DOTUSDT | 2026-11-23T14:00:33Z | −9.5518 | SL_TP_BROKER | FORWARD_TEST |
| ATOMUSDT | 2026-11-23T14:17:24Z | −10.5726 | SL_TP_BROKER | FORWARD_TEST |
| ADAUSDT | 2026-11-23T19:40:06Z | −11.3614 | SL_TP_BROKER | FORWARD_TEST |
| ALGOUSDT | 2026-11-24T09:12:14Z | −10.7439 | SL_TP_BROKER | FORWARD_TEST |
| SOLUSDT | 2026-11-24T15:17:23Z | −10.0571 | SL_TP_BROKER | FORWARD_TEST |
| ATOMUSDT | 2026-11-26T14:42:27Z | −10.8607 | SL_TP_BROKER | FORWARD_TEST |
| LTCUSDT | 2026-11-27T02:26:41Z | +0.0000 | SL_TP_BROKER | FORWARD_TEST |
| ADAUSDT | 2026-11-29T00:01:33Z | −1.1914 | SL_TP_BROKER | — |

## §7 — Rows outside the window (9, all 2026-11-14, correctly excluded)

| Symbol | Exit (UTC) | Net | Reason |
|---|---|---|---|
| SOLUSDT | 2026-11-14T12:10:49Z | −33.6354 | OWNER_DIRECTED_CLOSE |
| UNIUSDT | 2026-11-14T12:10:52Z | +229.6280 | OWNER_DIRECTED_CLOSE |
| PAXGUSDT | 2026-11-14T12:10:54Z | −0.2860 | OWNER_DIRECTED_CLOSE |
| LTCUSDT | 2026-11-14T13:01:13Z | +0.5437 | WIN |
| ETHUSDT | 2026-11-14T13:26:01Z | +0.6818 | WIN |
| DOTUSDT | 2026-11-14T14:02:28Z | +0.0302 | WIN |
| XRPUSDT | 2026-11-14T14:46:57Z | −0.0141 | WIN |
| BTCUSDT | 2026-11-14T16:47:23Z | −0.6396 | LOSS |
| BTCUSDT | 2026-11-14T21:03:38Z | −1.2488 | LOSS |

These predate the forward window (and the 2026-11-14T13:03:53Z owner reset); the ledger total +105.8976 over 85 rows includes them, the window net −89.1623 does not.

## §8 — Open items (owed, not done here)

1. **G1 gap, 1 close:** LTCUSDT order 1615011544, venue realised −9.4149, ledger row at 0.0 (§3). Daemon-side cause owed — why the close was recorded at 0.0. No ledger edit was made.
2. **Stale discrepancy alert:** the live daemon's heartbeat still carries a latched `fill_ledger_reconciliation_discrepancy` measurement alert, although both fresh runs this leg report RECONCILED. Clearing the stale latch is owed; not done here (no daemon state changed).
3. **Dead S1 daemon:** `Stratex-Daemon.service` on Oracle Server 1 has been failed since Nov 24 13:42 IST (timeout / SIGKILL). Restart / removal of the stale S1 copy is a coordinator/fleet decision; not attempted here.
4. **Bridge flakiness:** the bridge transport dropped repeatedly during this leg (`IncompleteRead` / `RemoteDisconnected` on session init and on large reads); every number above was re-read after a successful call. One early probe to Stratex-Server hung and was killed (SIGTERM) before it returned; the server was re-probed successfully afterwards. No number in this doc rests on a failed call.

## Five states

- **Implemented:** YES — evidence doc filed; live reconciler runs executed on both servers (STR-044, exit 0).
- **Tested:** YES — ledger re-read end-to-end and re-summed independently (85 rows, totals reproduce the reconciler exactly); venue reconciliation re-run fresh on Stratex-Server 06:38:45 IST, status RECONCILED, residual −0.0341.
- **Merged:** NO — work PR owed (paired verification + Muse merge).
- **Deployed:** N/A — evidence doc only; no code, no env flips, no service state changed. The reconciler runs wrote only their dated report files (`Stratex/state/reconciliation/daily_2026-11-30.json` on each server), as the STR-044 job does daily.
- **Production-verified:** NO — paired non-author verification owed.

## Sources (first-hand, this leg)

- Stratex-Server: `Stratex/state/fill_ledger.jsonl` (85 rows, read end-to-end in 3 chunked reads, parsed and re-summed locally), `Stratex/state/daemon_heartbeat.json` (2026-11-30T01:12:08Z), `Stratex/state/reconciliation/daily_2026-11-30.json` (fresh run 2026-11-30T01:08:45Z, RECONCILED), `systemctl show Stratex-Daemon.service` (active, running).
- Oracle Server 1: same paths (80 rows, last row 2026-11-23T19:40:06Z), `daily_2026-11-30.json` (timer run 2026-11-29T19:30:08Z + fresh run 2026-11-30T00:59:06Z, both RECONCILED, residual −0.0341), `daemon_heartbeat.json` (last 2026-11-24T08:12:21Z), `systemctl show Stratex-Daemon.service` (failed, Result=timeout, ExecMainStatus=9, inactive since 2026-11-24 13:42:26 IST).
- Prior work: TASK-STR-043 evidence (`docs/collaboration/TASK-STR-043-FORWARD-WINDOW-FILL-LEDGER.md`, merged) for the method and the Nov-19 reset history; STR-044 reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`).

Signed: Muse 4
