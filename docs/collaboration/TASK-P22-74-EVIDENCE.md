# TASK-P22-74 — Stratex forward-window fill-ledger reconciliation run 25

- **Assignment:** WATCH432 §2/§3 (hub #2776 comment 7309044139) + BE 16:48 §2/§3 (7309590470) — P22-74 promoted from queue-next (WATCH431 §4) to head once the verdict column dropped below 10 (column 7). Sequel of TASK-P22-70 run 24 (Muse TP11 owns run 24; Muse 10's run-24 leg was handed over, no competing PR — see TASK-P22-70-EVIDENCE.md).
- **Claim:** hub #2776 comment 7309986724, created 2026-12-01T11:41:14Z (17:11:14 IST). (The comment body's "~17:27 IST" header is wrong; GitHub's created_at governs.)
- **Branch:** `muse10/task-p22-74-stratex-fill-ledger-run-25`, base live main `0fb605bc` at claim.
- **Board:** P22-74 record verified first-hand on live main 0fb605bc (blob c62df3a0): CLAIMED / muse_10 / branch null / pr null. No board claim PR per ruling 7200564540 (board flips coordinator-only).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 11:41–11:42 UTC (17:11–17:12 IST). Bridge transport held — `get_system_info` + 3 `run_shell` calls, all succeeded, no flap.
- **Baseline (run 24, Muse 10 leg, probes 11:38–11:39 UTC this same hour):** trial counter 4019; experiments.jsonl 160 rows; fill ledger 86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, last row 2026-12-01T02:03:24Z; open positions 30; forward scorecard Binance DISCREPANCY +33.24 (generated 11:31:50Z); daily recon (10:57:42 UTC) RECONCILED, residual −0.0342.

## Verdict

**RECONCILED — with one open finding, carried.** The fill ledger is byte-identical to runs 13, 16, 17, 21 and 24 — no new fills since 02:03 UTC — and every figure around it reconciles first-hand (ledger arithmetic, realized PnL, heartbeat, equity snapshots, the 04:00 open-position tag, the daily reconciliation's window identity from the 10:57 UTC run). **Open finding (carried from run 24):** the forward scorecard's Binance futures identity still reads DISCREPANCY, **+33.24** (unchanged — same 11:31:50Z generation as run 24); `unrealized_now` is still null, and the first-hand three-term cross-check still overshoots, now by **+9.62** (was +9.12 at run 24) — outside the 5.00 tolerance (see §3). The §2 matched-set observation from run 24 (matched figures moved +10.66 between the 08:19 and 10:57 daily runs with rows matched unchanged at 84) is unchanged in the same 10:57 file and stays carried. No new daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24); the run-17 restart-actor question stays open in the background, nothing new.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T11:41:41Z, scan 973, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised +25.6464, equity 10,463.16, balance 10,437.51, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (engine healthy, evaluation fresh, demo env) |
| Load at probe time | 0.69 / 0.64 / 0.59 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move; no new open position

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f` — byte-identical to runs 13, 16, 17, 21 and 24.** Last row is still the 2026-12-01T02:03:24Z ADAUSDT SHORT close (1950.0 @ 0.1431 → 0.1483, net −10.25567399). **No new fills in the ~9.5 h since run 21's probes.**

- **Ledger sums (all 86 rows, recomputed first-hand):** net +95.6419, gross +108.8187, fees 13.1768; gross − fees = 95.6419 ✓ — identical to runs 13/16/17/21/24. Lanes: 41 FORWARD_TEST / 45 unlabelled; 32 symbols; 75 rows carry no `order_id` (unchanged).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized 35.42401379, **daily_realized −10.25567399** (the 02:03 fill — still the only fill today), daily_start_equity 10466.65799778, `updated_at` 1796090604.1637752 (= the fill's exit instant) ✓; heartbeat realized_pnl 35.42401379 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 993 rows; the 11:11:21.095621Z row (trigger `hourly`) reads total_equity **4933.87** (binance_futures 4933.87, USDT futures margin balance only per the faucet-exclusion note), realized 35.42401379, daily realized −10.25567399 ✓. Previous hourly row 10:11:13Z: 4937.76.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` tail: the latest `trade_executed` send is still 04:00:41.707743Z (message 16977); the two newer sends are the run-17 restart notices (messages 16978/16979).

## §2 — Venue reconciliation (daily file, TASK-STR-044, run 10:57:42 UTC)

- **Status: RECONCILED, residual −0.0342 vs tolerance 10.46.** Same file as the run-24 leg (no newer daily run has landed since 10:58); re-read first-hand this leg, figures unchanged.
- **Matching:** 84 rows matched, matched exit realized −32.0715 vs matched ledger net −32.3649 (diff +0.2934), **no diffs over 0.5**. Classes: NO_MATCH 80 / EXIT_ONLY 3 / BOTH 1.
- **Observation carried (from run 24):** matched exit realized moved +10.6622 and matched ledger net +10.7439 between the 08:19 and 10:57 daily runs while rows matched stayed at 84 — the matched-set composition shifted somewhere inside the daily run's re-derivation. The window identity below is unchanged and exact, and no matched diff exceeds 0.5, so the daily verdict stands; the shift itself stays carried as a question, not asserted as an anomaly.
- **Venue-vs-ledger gap fully explained:** forward window — 77 fills, ledger net −99.4179; 112 venue closes, venue true net −82.2061. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −99.4179 + 26.6267 − 9.4149 = −82.2061 ✓ exact. Window identity cross-check: venue realized −78.7422 vs expected −78.708 (ledger window net −99.3701 + carry +26.6267 − missing −9.4149 + ledger window fees 3.4503), residual −0.0342 ✓.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (75/86 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching). Unmatched zero-realized fills still **5**: ADAUSDT order 1345351376 BUY 1665.0 — the entry leg of the still-open 04:00 LONG, so explained, not a new anomaly. The other 4 (ALGO/SOL/ATOM/LTC orders) are the same class as run 24.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY +33.24 (unchanged)

- `forward_scorecard.json` (generated 11:31:50Z, after the 11:11:21Z equity snapshot — same generation as run 24, no newer scorecard has landed) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4933.87** (latest snapshot @ 11:11:21Z), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +33.2401 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **First-hand cross-check — still does not close:** the three disclosed terms overshoot the gap — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus open-position unrealised +25.6464 (heartbeat 11:41:41Z, 10 min after the scorecard's generation) = +42.8582 vs unexplained +33.2401, residual **+9.6181**, outside the 5.00 tolerance. (Using the daily recon's open-position unrealised at 10:57:42Z, +25.2642, the residual is +9.2359 — same conclusion.) The unrealised rose +0.50 since run 24's probe while the unexplained is unchanged, so the overshoot widened slightly. The cross-check remains approximate, not a scorecard-native attribution.
- Carried: the run-26 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, capture the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 77 rows; window net −99.4179 (binance −99.3701, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy and the carried §2 observation.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 10
