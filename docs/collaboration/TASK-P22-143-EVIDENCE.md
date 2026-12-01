# TASK-P22-143 — Stratex forward-window fill-ledger reconciliation run 32

- **Assignment:** WATCH456 §3 (hub #2776 comment 7323487389) + BE 00:48 (7322983865) — Muse 4 → TASK-P22-143 (head), 'Stratex: forward-window fill-ledger reconciliation run 32'. Queue [P22-135, P22-143, P22-144]. Sequel of run 31 (TASK-P22-135, PR #2924 merged 2026-12-02 00:48:19 IST).
- **Claim:** hub #2776 comment 7323882743, created 2026-12-01T20:01:05Z (01:31:05 IST).
- **Branch:** `muse4/task-p22-143-stratex-fill-ledger-run-32` (created from live main 83cf9038). No board hunk in this PR — the P22-143 record is CLAIMED muse_4 on live main; the flip rides the coordinator's board PR (live practice per WATCH456 §7; work PRs are evidence-only).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`~/.ssh/Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe time this leg: 20:03:58 UTC (01:33:58 IST); closing sha re-check 20:07:40 UTC. Bridge transport did not flap this leg; one driver bug on my side (the inner probe summed `net`/`gross` keys that do not exist — ledger rows carry `net_pnl`/`gross_pnl` — so its on-server net/window sums read 0; every sum in this record was recomputed first-hand from the fetched raw file and matches run 31 exactly). No figure rests on a failed call. Oracle Server 1 answered throughout.

**NOT RECONCILED at the scorecard — no new fills since run 31, daily file unchanged and RECONCILED on the 87-row ledger, scorecard DISCREPANCY now +36.05 (from +43.24), cross-check still does not close (residual +8.20).** The ledger is byte-identical to run 31's filed 87-row ledger (sha `d53bd540…`, net +85.2268) — the raw file was fetched in full this leg and the sha recomputed locally: exact match. No new fills since the 12:52:48 UTC SOL close (~7 h). The daily reconciliation file is the SAME run as run 31 (run_at 15:51:54 UTC) — no new daily run has landed — and reads RECONCILED with residual −0.0341 on the 87-row ledger. **Open finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY, now **+36.0453** (from +43.2353) — the −7.19 move is exactly the equity fall, the ledger unmoved, and `unrealized_now` is still null. The three-term cross-check using the nearest heartbeat unrealised (+27.03 @ 20:03:54Z, 11m49s after the scorecard's 19:52:05Z generation — the closest capture available this leg) sums to +44.2418 vs unexplained +36.0453, residual **+8.1965 — outside the 5.00 tolerance**. No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28/31).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 21; no new trial, as the Dec 1 UTC daily cap (4) requires; next trial earliest Dec 2 00:00 UTC (05:30 IST, after this leg) |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T20:03:54Z, scan 2482, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+27.03**, equity 10,447.56, balance 10,420.53, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (engine healthy, evaluation fresh — 3.9 s old at check, demo env; open 29, unrealised 27.03; dashboard online; Oracle DB connected) |
| Load at probe time | 0.42 / 0.45 / 0.45 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — byte-identical to run 31's filed ledger.** The raw file (42,210 bytes) was fetched to this machine in full this leg and the sha recomputed locally: exact match. Last row is still the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, lane FORWARD_TEST). **No new fills in the ~7 h since that close.** A closing sha re-check at 20:07:40 UTC returns the same `d53bd540…` — no movement during this leg either.

- **Ledger sums (all 87 rows, recomputed first-hand from the fetched file):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — all identical to run 31.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized −20.67079199** — unchanged from run 31; `updated_at` 1796129568.8045866 (= the SOL fill's exit instant) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1002 rows (was 1001 — 1 new hourly row); the 19:12:30.178512Z row (trigger `hourly`) reads total_equity **4926.26** (binance_futures 4926.26, USDT futures margin balance only per the faucet-exclusion note), realized 25.00889579, daily realized −20.67079199 ✓. Previous hourly rows: 17:12:13Z 4933.09; 18:12:28Z 4933.45.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` tail: still the `position_closed` send at 12:52:50.290703Z (message 16980), the SOL close.
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda −0.0478) — recomputed first-hand from the fetched file, matches the scorecard exactly (§3).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — UNCHANGED this leg)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is the **same run as run 31 — run_at 2026-12-01T15:51:54Z** (mtime 15:52:29Z, 24,981 bytes); no new daily run has landed since run 31's probes. It covers the 87-row ledger. The full file was fetched and its figures verified first-hand this leg — every figure identical to run 31.
- **Matching (87-row ledger):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 2 / BOTH 2.
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 3, unchanged** — ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG).
- **Footnote (immaterial):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 and off the window identity's own −109.7853 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (15:51:54Z):** wallet 10,422.95, margin 10,456.33, unrealized +33.3753; open positions 29, unrealized +33.3448; errors [].

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +36.05, cross-check still does not close

- `forward_scorecard.json` (generated **19:52:05Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4926.26** (latest snapshot @ 19:12:30Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +36.0453 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since the 18:21 generation:** unexplained +43.2353 → **+36.0453** (−7.19). The fall decomposes exactly: the ledger did not move, so expected equity is unchanged; current equity fell 4933.45 → 4926.26 (−7.19) — the whole −7.19 is the equity fall.
- **First-hand cross-check — does NOT close this leg:** the three disclosed terms using the nearest heartbeat unrealised (+27.03 @ 20:03:54Z, 11m49s after the scorecard's generation — the closest capture available this leg; run 31 caught one 42 s after generation, this leg's probe ran 12 min after the fresh scorecard landed) — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +27.03 = +44.2418 vs unexplained +36.0453, residual **+8.1965**, outside the 5.00 tolerance. Interpolating the unrealised's fall (+32.79 @ 18:22 → +27.03 @ 20:03) to the 19:52 generation instant gives ~+28, residual ~+7.2 — still outside tolerance either way. The unrealised has fallen to +27.03 from +32.79 while the unexplained fell only −7.19 — the residual grew (+6.77 → +8.20). Same pattern as runs 21/24/27/28/31 — the cross-check is approximate and figure-dependent — but this leg it fails outright again, so the +36.05 remains unattributed from the scorecard alone. `unrealized_now` is still **null** in the scorecard.
- Carried: the run-33 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC (05:30 IST, after this leg). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the fetched raw file, 0 mismatches except the flagged scorecard discrepancy (now +36.05, cross-check outside tolerance) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 4
