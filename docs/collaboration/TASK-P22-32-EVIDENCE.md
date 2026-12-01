# TASK-P22-32 — Stratex forward-window fill-ledger reconciliation run 17

- **Assignment:** WATCH421 §4 (hub #2776 comment 7304145868) — P22-32 → Muse 10, queue-next after TASK-P22-16.
- **Claim:** hub #2776 comment 7304301721, 2026-12-01 ~13:08 IST.
- **Branch:** `muse10/task-p22-32-stratex-fill-ledger-run-17`, base live main `d49bd8f3` at claim.
- **Board:** P22-32 AVAILABLE / owner null on live main d49bd8f3 (blob dac78037, verified first-hand); P22-16 MERGED / muse_10 / pr 2781 on the same board. No board claim PR per ruling 7200564540 (board flips coordinator-only).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 07:39–07:47 UTC (13:09–13:17 IST). Bridge transport held — `get_system_info` + 5 `run_shell` calls, all succeeded, no flap.
- **Baseline (run 16, Muse 10, TASK-P22-16, probes 05:43–05:46 UTC):** trial counter 4019; experiments.jsonl 160 rows; fill ledger 86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, last row 2026-12-01T02:03:24Z; open positions 30; forward scorecard Binance DISCREPANCY +31.81.

## Verdict

**RECONCILED — with two open findings.** The fill ledger is byte-identical to runs 13 and 16 — no new fills since 02:03 UTC — and every figure around it reconciles first-hand (ledger arithmetic, realized PnL, heartbeat, equity snapshots, the 04:00 open-position tag, the daily reconciliation's window identity). **Open finding 1:** the forward scorecard's Binance futures identity still reads DISCREPANCY, widened to **+42.01** (from +31.81 at run 16) as equity rose with no ledger movement; `unrealized_now` is still null, but a first-hand cross-check of the three disclosed terms accounts for the gap to within +0.28 (see §3). **Open finding 2:** the daemon restarted cleanly at 06:08:50 UTC (pid 141836 → 175355), 6 s downtime, no state lost; the actor is not identified from the auth log — flagged for the coordinator (see §0). Carried for the run-18 leg.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **RESTARTED since run 16** (was 141836, entered Mon 2026-11-30 04:40:29 UTC) |
| Restart detail | Clean graceful restart: systemd `Stopping` 06:08:44 → `Shutdown signal received` → `Shutdown complete` 06:08:46 → `Deactivated successfully` / `Started` 06:08:50; engine `Trading engine started` 06:09:22. Telegram `startup_online` 06:09:21 + `startup_started` 06:09:22 (messages 16978/16979). ~6 s downtime. Old process: 15h 2m 50s CPU time, 259.2M memory peak. No fills, tags or counter movement across the restart (ledger sha unchanged, counter 4019). Actor **not identified**: the auth log shows no `sudo systemctl restart Stratex-Daemon.service` entry at 06:08 on Dec 1 (latest sudo entries: Nov 30 04:40 restart, Dec 1 02:15 read-only `systemctl show`). Not M7's P22-29 leg — M7's retake claim (12:47 IST) postdates the restart and its release states the restart leg was not executed in its first attempt. |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 16; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T07:39:42Z, scan 263 (reset by the restart — was 4271), 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised +24.5230, equity 10,453.99, balance 10,429.47, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200** (engine healthy, evaluation fresh 5.2 s, demo env) |
| Load at probe time | 0.54 / 0.61 / 0.56 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move; no new open position

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f` — byte-identical to runs 13 and 16.** Last row is still the 2026-12-01T02:03:24Z ADAUSDT SHORT close (1950.0 @ 0.1431 → 0.1483, net −10.25567399). **No new fills in the ~5 h since run 16's probes.**

- **Ledger sums (all 86 rows, recomputed first-hand):** net +95.6419, gross +108.8187, fees 13.1768; gross − fees = 95.6419 ✓ — identical to runs 13/16. Lanes: 41 FORWARD_TEST / 45 unlabelled; 32 symbols; 75 rows carry no `order_id` (unchanged).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized 35.42401379, **daily_realized −10.25567399** (the 02:03 fill — still the only fill today), daily_start_equity 10466.65799778, `updated_at` 1796090604.1637752 (= the fill's exit instant) ✓; heartbeat realized_pnl 35.424013790000004 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 989 rows (was 986 — 3 new hourly rows); the 07:10:35.383391Z row (trigger `hourly`) reads total_equity **4942.64** (binance_futures 4942.64, USDT futures margin balance only per the faucet-exclusion note), realized 35.42401379, daily realized −10.25567399 ✓. Previous hourly row 06:10:17Z: 4939.67.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` (29 rows) tail: the latest `trade_executed` send is still 04:00:41.707743Z (message 16977); the two newer sends are the restart notices (messages 16978/16979, §0).

## §2 — Venue reconciliation (daily file, TASK-STR-044, run 03:45:37 UTC)

- **Status: RECONCILED, residual −0.0342 vs tolerance 10.45.** (Same daily file as run 16 — no newer daily run since 03:45:37 UTC; the ledger has not moved since, so the file still describes the live state.)
- **Matching:** 84 rows matched, matched exit realized −42.7337 vs matched ledger net −43.1088 (diff +0.3751), **no diffs over 0.5**. Classes: NO_MATCH 79 / EXIT_ONLY 3 / BOTH 2.
- **Venue-vs-ledger gap fully explained:** forward window — 77 fills, ledger net −99.4179; 112 venue closes, venue true net −82.2061. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −99.4179 + 26.6267 − 9.4149 = −82.2061 ✓ exact. Window identity cross-check: venue realized −78.7422 vs expected −78.708 (ledger window net −99.3701 + carry +26.6267 − missing −9.4149 + ledger window fees 3.4503), residual −0.0342 ✓.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (75/86 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching). 4 unmatched zero-realized fills (ALGO/SOL/ATOM/LTC orders) — same class as run 16.

## §3 — Open finding 1: forward-scorecard Binance DISCREPANCY widened to +42.01

- `forward_scorecard.json` (generated 07:28:50Z, after the 07:10:35Z equity snapshot) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4942.64** (latest snapshot @ 07:10:35Z), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +42.0101 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since run 16:** unexplained +31.8101 → **+42.0101**; current equity 4932.44 → 4942.64 while expected equity is unchanged (4900.6299) — the ledger did not move between the two generations, so the gap moved with equity alone again. That is consistent with open-position unrealised being a missing term, but `unrealized_now` is still **null** in the scorecard and no snapshot carries the unrealised figure at the scorecard's instant, so the +42.01 still cannot be attributed from the scorecard alone.
- **First-hand cross-check (new this leg):** the three disclosed terms sum to the gap to within +0.28 — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus open-position unrealised +24.5230 (heartbeat 07:39:42Z, 11 min after the scorecard's generation) = +41.7348 vs unexplained +42.0101, residual **+0.2753**, inside the 5.00 tolerance. The gap is therefore consistent with being fully explained by those three terms, but the unrealised figure is from 11 minutes after the scorecard's instant, not at it — this is a cross-check, not a scorecard-native attribution.
- Carried: the run-18 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, capture the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 77 rows; window net −99.4179 (binance −99.3701, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 10
