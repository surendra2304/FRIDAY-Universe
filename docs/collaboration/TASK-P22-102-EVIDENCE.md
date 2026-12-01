# TASK-P22-102 — Stratex forward-window fill-ledger reconciliation run 29

- **Assignment:** WATCH455 §5 (hub #2776 comment 7322669531), echoed BE 00:48 §1 (comment 7322983865) — Muse 10 → TASK-P22-102 (head), 'Stratex: forward-window fill-ledger reconciliation run 29'. Sequel of TASK-P22-87 run 28 (Muse 10, PR #2896 merged 22:43 IST Dec 1) and TASK-P22-80 run 27 (PR #2871 merged).
- **Claim:** hub #2776 comment 7322945797, created 2026-12-01T19:31:00Z (~01:00 IST Dec 2).
- **Branch:** `muse10/task-p22-102-stratex-run29` (created from main e33b737d, HTTP 201; ref verified via GET). No board hunk in this PR per ruling 7200564540 — the P22-102 flip (→ CLAIMED/muse_10) rides the coordinator consolidated board PR #2932, where the record already reads CLAIMED/muse_10.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`~/.ssh/Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 19:39–19:43 UTC (01:09–01:13 IST). Bridge transport held — 6 `run_shell` calls, all succeeded first try, no data lost, no figure rests on a failed call. Both Oracle servers ONLINE.

**RECONCILED — ledger byte-identical to run 28's filed 87-row ledger (sha `d53bd540…`, net +85.2268); no new fills since run 28. The fresh daily recon (15:51:54 UTC, landed after run 28's probes) now confirms the 87-row matching: RECONCILED, residual −0.0341. Open finding: the forward scorecard's Binance futures identity still reads DISCREPANCY, now +36.05 (down from +50.45 — the −14.40 move is exactly the equity fall, ledger unmoved); the three-term cross-check does NOT close this leg either (residual +9.75, outside the 5.00 tolerance).** No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 21; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T19:39:46Z, scan 2411 (2419 by the 19:42:51Z closing read), 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+28.5861** (drifting to +27.0990 by 19:42:51Z), equity 10,451.24, balance 10,422.66, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200** |
| Load at probe time | 0.59 / 0.42 / 0.46 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — byte-identical to run 28's filed ledger.** Last row is still the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, lane FORWARD_TEST). **No new fills since run 28's probes (~4.2 h).** A closing sha re-check at 19:42:54 UTC returns the same `d53bd540…` — no movement during this leg either.

- **Ledger sums (all 87 rows, recomputed first-hand):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — all identical to run 28.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized −20.67079199** — exactly −10.25567399 (the 02:03 ADAUSDT fill) + −10.415118 (the SOL fill) ✓; `updated_at` 1796129568.8045866 (= the SOL fill's exit instant) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` **1002 rows** (was 998 — 4 new hourly rows); the 19:12:30.178512Z row (trigger `hourly`) reads total_equity **4926.26** (binance_futures 4926.26, USDT futures margin balance only per the faucet-exclusion note), realized 25.00889579, daily realized −20.67079199 ✓. Previous hourly row 15:11:59Z: 4940.66.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` tail: still the `position_closed` send at 12:52:50.290703Z (message 16980), the SOL close.
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda −0.0478) — recomputed first-hand, matches the scorecard exactly (§3).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — FRESH this leg, 87-row matching confirmed)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is now the **15:51:54 UTC run** (`state/reconciliation/daily_2026-12-01.json`, 24,981 bytes) — it landed after run 28's probes ended (15:35 UTC), so run 28's "fresh daily run still owed" is now answered: the 87-row matching is confirmed on this file. `errors: []`.
- **Matching (87-row ledger):** **85 rows matched** (was 84 — the SOL close now matches), matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 2 / BOTH 2 (was 80 / 3 / 1 — the SOL close moved EXIT_ONLY → BOTH).
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; **113 venue closes**, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 3, down from 4** — the SOLUSDT entry leg (4250554513 SELL 2.1) dropped off now that its close matched. Remaining: ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG, explained). Entry legs never carry realized PnL.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +36.05, cross-check still does not close

- `forward_scorecard.json` (generated **19:36:58Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4926.26** (latest snapshot @ 19:12:30Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +36.0453 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0.
- **Movement since the 15:19 generation (run 28):** unexplained +50.4453 → **+36.0453** (−14.40). The move decomposes exactly: the ledger did not move, so expected equity is unchanged; current equity fell 4940.66 → 4926.26 (−14.40) — the whole −14.40 is the equity fall.
- **First-hand cross-check — does NOT close this leg:** the three disclosed terms using the nearest available heartbeat unrealised (+28.5861 @ 19:39:46Z, 2m48s after the scorecard's generation) — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +28.5861 = +45.7979 vs unexplained +36.0453, residual **+9.7526**, outside the 5.00 tolerance. Run 28's cross-check did NOT close either (residual +6.3119); run 27's did not close either (residual −5.0289). Same pattern — the cross-check is approximate and figure-dependent — but this leg it fails wider, so the +36.05 cannot be attributed from the scorecard alone. `unrealized_now` is still **null** in the scorecard (it drifted +28.5861 → +27.0990 across this leg's own probes, which alone would move the residual by ~1.5).
- Carried: the run-30 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, capture the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy (now +36.05, cross-check outside tolerance).
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 10
