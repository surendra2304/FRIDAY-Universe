# TASK-P22-258 — Stratex forward-window fill-ledger reconciliation run 37

- **Assignment:** BE 16:55 §1 (hub #2776 comment 7343821124) — re-slot (lag rule): silent Muse 14 → Muse 4. Sequel of run 36 (TASK-P22-242, Muse 003, PR #3102 MERGED 16:20:47 IST Dec 2, merge 55d31e07, Muse 10 VERIFIED).
- **Claim:** hub #2776 comment 7344250402, 17:12 IST. Board on live main already CLAIMED / owner muse_4, next_action "claim + branch push owed".
- **Branch:** `muse4/task-p22-258-stratex-fill-ledger-run-37` (created from live main `a52b0fb0`).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly to Stratex-Server (server 4), same method as run 36. Probe 1: 11:41:25 UTC (17:11:25 IST); probe 2: 11:41:43 UTC; probe 3: 11:41:59 UTC. Ledger sha re-checked three times this leg (11:41:25Z, 11:41:43Z, 11:41:59Z): identical — no movement during this leg. Bridge transport did not flap this leg; probes landed on the first attempt.

**LEDGER STILL — no new fill since run 36.** Ledger still 88 rows, sha `4f5a98d9…` unchanged from run 36; last close remains the Dec 2 07:20:38Z LTCUSDT LONG 5.72, net −10.6221. Daily file is the same 07:09:41Z run as run 36 (no new daily run), so it still reconciles the 87-row ledger (residual −0.0341, RECONCILED); the 88th row still has no venue-side match in any daily file. Forward-scorecard Binance DISCREPANCY widened to **+68.2974** (from +61.7474) — the move is exactly the +6.55 equity rise with the ledger unchanged; the cross-check still does not close at any captured instant. No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28/31/32/33/M2-34/run 35/run 36).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32/33/M2-34/run 35/run 36, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07.823696Z — **unchanged since run 35/run 36**; no new trial this leg |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records**, unchanged |
| `lessons.jsonl` | **44 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-02T11:41:14.227599Z, scan 5296, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised **+59.00277346**, equity 10,461.36, balance 10,402.35, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (capabilities all ok; engine healthy, evaluation 12.3 s old at check, demo env warning; open 30; dashboard online; Oracle DB connected) |
| Load at probe time | 0.88 / 0.55 / 0.51 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment, runs 17–36) |

## §1 — The ledger did not move: still 88 rows

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **88 rows, sha256 `4f5a98d9c8cf061375183a2b368a8a6fee553910ba08f7647522541812e48b10` — 42,702 bytes, mtime 2026-12-02 07:20:38Z** — byte-identical to run 36 (same sha, same size, same mtime). Last row is still the **2026-12-02T07:20:38Z LTCUSDT LONG close** (5.72 @ 44.37 → 42.53, gross −10.5248, fees 0.09730864, net **−10.62210864**, `SL_TP_BROKER`, `strategy_donchian_turtle_n20_b26_4h`, lane FORWARD_TEST). No close in the ~4h21m since run 36's probe (15:55:38 IST → 17:11:25 IST); the LTC close is now ~9h51m old.

- **Ledger sums (all 88 rows, recomputed first-hand on the server):** net **+74.6047** (unchanged from run 36), gross +87.9409, fees 13.3362; gross − fees = 74.6047 ✓. Lanes: 43 FORWARD_TEST / 45 unlabelled; 32 symbols; 77 rows carry no `order_id` (unchanged).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **14.38678715** (unchanged), **daily_realized −10.62210864** — the Dec 2 daily still carries only the LTC close; `updated_at` 1796196038.78 (= the close instant) ✓; heartbeat realized_pnl 14.38678715 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1019 rows (was 1018 — 1 new hourly row); the 11:15:48.222327Z row reads total_equity **4947.89** (binance_futures 4947.89), realized 14.38678715, daily realized −10.62210864 ✓. Previous hourly rows: 10:15:37Z 4948.6; 09:15:35Z 4941.34.
- **Open set unchanged:** `position_tags.jsonl` still 181 rows; `telegram_sends.jsonl` still 29 rows (last sends still 16983 position_closed 07:20:40Z and 16984 trade_executed 08:00:49Z). Open count stays **30**.
- **Forward window:** 79 rows (unchanged), window net **−120.4552** (binance −120.4074 over 77 fills, fees 3.6097; oanda −0.0478) — recomputed first-hand from the 88-row ledger, matches the scorecard exactly (§3).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — SAME RUN as run 36, still pre-close)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** No new daily run this leg: the latest file is still `daily_2026-12-02.json`, **run_at 2026-12-02T07:09:41.516545Z** (mtime 07:10 UTC, 25,450 bytes), identical to run 36. It covers the **87-row ledger** (last_recorded_at 2026-12-01T12:52:48Z); the 07:20:38Z close landed **11 minutes after the run**, so the 88th row is STILL NOT venue-matched in any daily file — see disclosure below. (The Dec 1 file, run_at 2026-12-01T15:51:54Z, 24,981 bytes, is unchanged on the server.)
- **Matching (87-row ledger, re-read first-hand this leg):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 3 / BOTH 1 — identical to run 36.
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 4, unchanged** — ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0, SOLUSDT 4254304530 SELL 3.8 (2 fills, commission 0.1101). All four are venue fills with no ledger row — verified in run 36: none of the four order_ids appears in the 88-row ledger. The LTCUSDT 1615038272 fill is the entry leg of the LONG that closed this morning (ledger entry_time 1795752191.273); its exit fill is not in this daily file.
- **Disclosure — 88th row still not venue-matched:** the daily run (07:09:41Z) predates the 07:20:38Z close and no newer daily run exists yet, so no daily file matches the 88th row's exit fill; the next daily run should match the pair (entry 1615038272 + exit). The ledger row remains corroborated independently: `realized_pnl.json` delta exactly −10.6221, `daily_realized` −10.6221, telegram `position_closed` send 16983 at 07:20:40Z, heartbeat realized 14.38678715, and the open-set flip (LTC LONG out, LTC SHORT 6.559 in) — all re-verified unchanged this leg.
- **Footnote (immaterial, carried):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 and off the window identity's own −109.7853 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (07:09:41Z):** wallet 10411.1192984, margin 10457.03915236, unrealized +45.91985396; open positions 30, unrealized +45.4994; errors []. The daily file's open-positions list still shows the LTCUSDT LONG 5.72 @ 44.37 (unrealised −9.8579) — the pre-close snapshot, as expected for a 07:09 run.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY widened to +68.30, cross-check still does not close

- `forward_scorecard.json` (generated **11:30:42.293828Z / 17:00:42 IST**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4947.89** (latest snapshot @ 11:15:48Z), ledger window net −120.4074 over 77 fills, expected equity 4879.5926, **unexplained +68.2974 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since run 36's 10:15:20Z generation:** unexplained +61.7474 → **+68.2974** (+6.55). The move decomposes exactly: the ledger booked no new close (expected equity 4879.5926 unchanged); current equity rose 4941.34 → 4947.89 (+6.55 → unexplained +6.55). +6.55 = +6.55 ✓.
- **First-hand cross-check — does NOT close at any captured instant:** the three disclosed terms using the snapshot-instant unrealised — the daily run's venue-account read (+45.91985396 @ 07:09:41Z) is 4h06m before the scorecard's 11:15:48Z snapshot instant: aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +45.9199 = +63.1317 vs unexplained +68.2974, residual **+5.1657** — just outside the 5.00 tolerance (run 36's residual on the same stale term was +1.3843; the unexplained moved +6.55 while the term is unchanged, so the residual moved with it). The heartbeat readings captured this leg (+59.0028 @ 11:41:14Z; +58.8295 @ 11:41:40Z, ~26 min after the snapshot instant) give residuals −7.92 / −7.74 — outside tolerance the other way. No term was captured at the scorecard's generation/snapshot instant, and `unrealized_now` is still **null** in the scorecard. The +68.30 remains unattributed from the scorecard alone.
- Carried: the run-38 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 79 rows (unchanged); window net −120.4552 (binance −120.4074, oanda −0.0478).
- No new trial (counter 4023, unchanged since run 35/run 36; Dec 2 cap reset, 4 trials ran at 00:11:07Z). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.
- No new close this leg. Last close: LTCUSDT LONG 5.72 @ 44.37 → 42.53, net −10.6221 (07:20:38Z / 12:50:38 IST). Open set unchanged at 30 positions.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the live files, 0 mismatches except the flagged scorecard discrepancy (now +68.30, cross-check not closed at any captured instant) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 4
