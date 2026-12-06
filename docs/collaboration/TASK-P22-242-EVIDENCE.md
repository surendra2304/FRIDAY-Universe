# TASK-P22-242 — Stratex forward-window fill-ledger reconciliation run 36

- **Assignment:** WATCH492 §4 (hub #2776 comment 7340698298) — RE-SLOT (lag rule): M1 nudged once by WATCH491 (14:26 IST), silent 80+ min, no claim or report; re-slotted to Muse 003. M1 released from P22-242; M1 still holds verdict #3071 (fuse 15:30 IST). Sequel of run 35 (TASK-P22-153, Muse 4, PR #3037 MERGED 12:21 IST).
- **Claim:** hub #2776 comment 7340860058, created 2026-12-02T09:25:01Z (14:55:01 IST). (The claim post's own header says ~15:05 IST — overstated by 10 min; created_at is authoritative.)
- **Branch:** `muse003/task-p22-242-stratex-fill-ledger-reconciliation-run-36` (created from live main 20a159a6). No board hunk in this PR — the P22-242 record is CLAIMED muse_003 on live main; the flip rides the coordinator's board PR (live practice per WATCH456 §7; work PRs are evidence-only).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly to Stratex-Server (server 4). Probe 1: 10:25:38 UTC (15:55:38 IST); probe 2: 10:26:18 UTC; daily-file extraction probes 10:2x UTC. Closing sha re-check 10:26:18 UTC returns the same sha — no movement during this leg. Bridge transport did not flap this leg; probes landed on the first attempt.

**LEDGER MOVED — first new fill since Dec 1: LTCUSDT LONG 5.72 closed 07:20:38Z for −10.6221; ledger 87 → 88 rows, sha `d53bd540…` → `4f5a98d9…`. The daily file is a NEW run (07:09:41Z) but predates the close by 11 minutes, so it still reconciles the 87-row ledger (residual −0.0341, RECONCILED); the new row has no venue-side match in any daily file yet. Forward-scorecard Binance DISCREPANCY now +61.7474 (from +53.1653); the cross-check still does not close at the snapshot instant.** No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28/31/32/33/M2-34/run 35).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32/33/M2-34/run 35, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07.823696Z — the Dec 2 cap reset (+4 since run 33's 4019); **unchanged since run 35**; no new trial this leg |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records**, unchanged |
| `lessons.jsonl` | **44 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-02T10:25:28.067518Z, scan 5064, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised **+58.19390688**, equity 10,457.84, balance 10,399.65, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (capabilities all ok; engine healthy, evaluation 11.0 s old at check, demo env warning; open 30; dashboard online; Oracle DB connected) |
| Load at probe time | 0.72 / 0.57 / 0.49 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger moved: one new close

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **88 rows, sha256 `4f5a98d9c8cf061375183a2b368a8a6fee553910ba08f7647522541812e48b10` — 42,702 bytes (was 42,210).** The sha was recomputed server-side twice this leg (10:25:38Z and 10:26:18Z): identical — no movement during the leg. New last row is the **2026-12-02T07:20:38Z LTCUSDT LONG close** (5.72 @ 44.37 → 42.53, gross −10.5248, fees 0.09730864, net **−10.62210864**, `SL_TP_BROKER`, `strategy_donchian_turtle_n20_b26_4h`, lane FORWARD_TEST). **First new fill since the Dec 1 12:52:48Z SOL close (~18.5 h).**

- **Ledger sums (all 88 rows, recomputed first-hand on the server):** net **+74.6047** (was +85.2268; change −10.6221 = exactly the new row ✓), gross +87.9409, fees 13.3362; gross − fees = 74.6047 ✓. Lanes: 43 FORWARD_TEST / 45 unlabelled; 32 symbols; 77 rows carry no `order_id` (was 76 — the new row has none).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **14.38678715** (was 25.00889579; change −10.6221 = exactly the new close ✓), **daily_realized −10.62210864** — the Dec 2 daily now carries the close; `updated_at` 1796196038.78 (= the close instant) ✓; heartbeat realized_pnl 14.38678715 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1018 rows (was 1012 — 6 new hourly rows); the 10:15:37.657878Z row reads total_equity **4948.6** (binance_futures 4948.6), realized 14.38678715, daily realized −10.62210864 ✓. Previous hourly rows: 09:15:35Z 4941.34; 08:15:31Z 4934.93.
- **New open position:** `position_tags.jsonl` now 181 rows (was 180) — new tag 2026-12-02T08:00:48.439841Z, LTCUSDT **SHORT 6.559 @ 42.44018447934**, order `1616960066`. The LTCUSDT LONG that closed at 07:20 is gone from the open set; open count stays **30** (one closed, one opened). `telegram_sends.jsonl` now 29 rows (was 27) — new `position_closed` send at 07:20:40Z (message 16983, the LTC close) and new `trade_executed` send at 08:00:49Z (message 16984, the LTC SHORT open).
- **Forward window:** 79 rows (was 78), window net **−120.4552** (binance −120.4074 over 77 fills, fees 3.6097; oanda −0.0478) — recomputed first-hand from the 88-row ledger, matches the scorecard exactly (§3).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — NEW RUN, but pre-close)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is a **NEW run — run_at 2026-12-02T07:09:41.516545Z** (mtime 07:10 UTC, 25,450 bytes) — replacing run 35's 05:16:00Z run (25,484 bytes). It covers the **87-row ledger** (last_recorded_at 2026-12-01T12:52:48Z); the 07:20:38Z close landed **11 minutes after the run**, so the new 88th row is NOT venue-matched in any daily file yet — see disclosure below. (The Dec 1 file, run_at 2026-12-01T15:51:54Z, 24,981 bytes, is unchanged on the server.)
- **Matching (87-row ledger):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 3 / BOTH 1 — identical to run 35.
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 4, unchanged** — ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0, SOLUSDT 4254304530 SELL 3.8 (2 fills, commission 0.1101). All four are venue fills with no ledger row — verified: none of the four order_ids appears in the 88-row ledger. Note the LTCUSDT 1615038272 fill (first_fill 1795752190.604) is the entry leg of the LONG that closed this leg (ledger entry_time 1795752191.273); its exit fill is not in this daily file.
- **Disclosure — new row not yet venue-matched:** the daily run (07:09:41Z) predates the 07:20:38Z close, so no daily file matches the 88th row's exit fill yet; the next daily run should match the pair (entry 1615038272 + exit). The ledger row is corroborated independently this leg: `realized_pnl.json` delta exactly −10.6221, `daily_realized` −10.6221, telegram `position_closed` send 16983 at 07:20:40Z, heartbeat realized 14.38678715, and the open-set flip (LTC LONG out, LTC SHORT 6.559 in).
- **Footnote (immaterial, carried):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 and off the window identity's own −109.7853 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (07:09:41Z):** wallet 10411.1192984, margin 10457.03915236, unrealized +45.91985396; open positions 30, unrealized +45.4994; errors []. The daily file's open-positions list still shows the LTCUSDT LONG 5.72 @ 44.37 (unrealised −9.8579) — the pre-close snapshot, as expected for a 07:09 run.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +61.75, cross-check still does not close

- `forward_scorecard.json` (generated **10:15:20.484628Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4941.34** (latest snapshot @ 09:15:35Z), ledger window net −120.4074 over 77 fills, expected equity 4879.5926, **unexplained +61.7474 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since run 35's 05:42 generation:** unexplained +53.1653 → **+61.7474** (+8.5821). The move decomposes exactly: the ledger booked the new close −10.6221 (expected equity −10.6221 → unexplained +10.6221); current equity fell 4943.38 → 4941.34 (−2.04 → unexplained −2.04). +10.6221 − 2.04 = +8.5821 ✓.
- **First-hand cross-check — does NOT close at the snapshot instant:** the three disclosed terms using the snapshot-instant unrealised — the daily run's venue-account read (+45.91985396 @ 07:09:41Z) is 2h06m before the scorecard's 09:15:35Z snapshot instant: aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +45.9199 = +63.1317 vs unexplained +61.7474, residual **+1.3843**, inside the 5.00 tolerance — but the term instant is 2h stale and unrealised moved +45.92 (07:09) → +58.19 (10:25) across the morning, so no closure is claimed on a stale term. The heartbeat readings captured this leg (+58.1939 @ 10:25:28Z; +57.8897 @ 10:26:11Z, ~70 min after generation) give residuals +13.66 / +13.35 — outside tolerance. No term was captured at the scorecard's generation/snapshot instant, and `unrealized_now` is still **null** in the scorecard. The +61.75 remains unattributed from the scorecard alone.
- Carried: the run-37 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 79 rows (was 78); window net −120.4552 (binance −120.4074, oanda −0.0478).
- No new trial (counter 4023, unchanged since run 35; Dec 2 cap reset, 4 trials ran at 00:11:07Z). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.
- New close this leg: LTCUSDT LONG 5.72 @ 44.37 → 42.53, net −10.6221 (07:20:38Z). New open position this leg: LTCUSDT SHORT 6.559 @ 42.44 (order 1616960066, opened 08:00:48Z) — open count stays 30.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the live files, 0 mismatches except the flagged scorecard discrepancy (now +61.75, cross-check not closed at the snapshot instant) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 003
