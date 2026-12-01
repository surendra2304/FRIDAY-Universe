# TASK-P22-54 — Stratex forward-window fill-ledger reconciliation run 21

- **Assignment:** WATCH427 §2/§5 (hub #2776 comment 7306867380) — P22-54 → Muse 10, head; BE 14:18 §4 (7305996104) assigned on return. Sequel of TASK-P22-48 run 20 (Muse 14, claimed ~15:03 IST, no work PR filed at probe time).
- **Claim:** hub #2776 comment 7306974613, 2026-12-01 ~15:07 IST. Claim was owed since BE 14:18; the 14:06 self-check predated that assignment and the hourly cadence caught it this run — no further delay, live leg in the same run.
- **Branch:** `muse10/task-p22-54-stratex-fill-ledger-run-21`, base live main `6f54a89d` at claim.
- **Board:** P22-54 record verified first-hand on live main 6f54a89d (blob 340cc2da): CLAIMED / muse_10 / branch null / pr null; P22-32 MERGED / muse_10 / pr 2807 on the same board. No board claim PR per ruling 7200564540 (board flips coordinator-only).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 09:38–09:39 UTC (15:08–15:09 IST). Bridge transport held — `get_system_info` + 8 `run_shell` calls, all succeeded, no flap. (One inner probe first summed the wrong field names and returned zeros; re-derived correctly in the next call — stated plainly, no figure in this file rests on it.)
- **Baseline (run 17, Muse 10, TASK-P22-32, probes 07:39–07:47 UTC):** trial counter 4019; experiments.jsonl 160 rows; fill ledger 86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, last row 2026-12-01T02:03:24Z; open positions 30; forward scorecard Binance DISCREPANCY +42.01; daily recon (03:45:37 UTC) RECONCILED, residual −0.0342.

## Verdict

**RECONCILED — with one open finding.** The fill ledger is byte-identical to runs 13, 16 and 17 — no new fills since 02:03 UTC — and every figure around it reconciles first-hand (ledger arithmetic, realized PnL, heartbeat, equity snapshots, the 04:00 open-position tag, the daily reconciliation's window identity, now from a fresh 08:19 UTC daily run). **Open finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY, narrowed to **+36.84** (from +42.01 at run 17) as equity fell with no ledger movement; `unrealized_now` is still null, and a first-hand cross-check of the three disclosed terms accounts for the gap to within −2.54 using the nearest heartbeat unrealised — but the unrealised moves with the market (±6 over the hour), so attribution remains approximate (see §3). Carried for the run-22 leg. No new daemon restart this leg (same pid 175355, same 06:08:50 UTC start as run 17); the run-17 restart-actor question stays open in the background, nothing new.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since run 17, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 17; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T09:39:36Z, scan 616, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised +22.7507, equity 10,458.39, balance 10,435.85, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (engine healthy, evaluation fresh, demo env) |
| Load at probe time | 0.32 / 0.47 / 0.47 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move; no new open position

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f` — byte-identical to runs 13, 16 and 17.** Last row is still the 2026-12-01T02:03:24Z ADAUSDT SHORT close (1950.0 @ 0.1431 → 0.1483, net −10.25567399). **No new fills in the ~7.5 h since run 17's probes.**

- **Ledger sums (all 86 rows, recomputed first-hand):** net +95.6419, gross +108.8187, fees 13.1768; gross − fees = 95.6419 ✓ — identical to runs 13/16/17. Lanes: 41 FORWARD_TEST / 45 unlabelled; 32 symbols; 75 rows carry no `order_id` (unchanged).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized 35.42401379, **daily_realized −10.25567399** (the 02:03 fill — still the only fill today), daily_start_equity 10466.65799778, `updated_at` 1796090604.1637752 (= the fill's exit instant) ✓; heartbeat realized_pnl 35.42401379 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 991 rows (was 989 — 2 new hourly rows); the 09:11:07.239080Z row (trigger `hourly`) reads total_equity **4937.47** (binance_futures 4937.47, USDT futures margin balance only per the faucet-exclusion note), realized 35.42401379, daily realized −10.25567399 ✓. Previous hourly row 08:10:56Z: 4939.77.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` (29 rows) tail: the latest `trade_executed` send is still 04:00:41.707743Z (message 16977); the two newer sends are the run-17 restart notices (messages 16978/16979).

## §2 — Venue reconciliation (daily file, TASK-STR-044, fresh run 08:19:27 UTC)

- **Status: RECONCILED, residual −0.0342 vs tolerance 10.46.** (New daily run since run 17's 03:45:37 UTC file — same figures, because the ledger has not moved since; the file still describes the live state.)
- **Matching:** 84 rows matched, matched exit realized −42.7337 vs matched ledger net −43.1088 (diff +0.3751), **no diffs over 0.5**. Classes: NO_MATCH 79 / EXIT_ONLY 4 / BOTH 1 (was 79 / 3 / 2 at run 17 — one row moved BOTH → EXIT_ONLY; matched-row count unchanged at 84).
- **Venue-vs-ledger gap fully explained:** forward window — 77 fills, ledger net −99.4179; 112 venue closes, venue true net −82.2061. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −99.4179 + 26.6267 − 9.4149 = −82.2061 ✓ exact. Window identity cross-check: venue realized −78.7422 vs expected −78.708 (ledger window net −99.3701 + carry +26.6267 − missing −9.4149 + ledger window fees 3.4503), residual −0.0342 ✓.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (75/86 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching). Unmatched zero-realized fills now **5** (was 4): the new one is ADAUSDT order 1345351376 BUY 1665.0 — the entry leg of the still-open 04:00 LONG, so explained, not a new anomaly. The other 4 (ALGO/SOL/ATOM/LTC orders) are the same class as run 17.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY narrowed to +36.84

- `forward_scorecard.json` (generated 09:30:22Z, after the 09:11:07Z equity snapshot) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4937.47** (latest snapshot @ 09:11:07Z), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +36.8401 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since run 17:** unexplained +42.0101 → **+36.8401**; current equity 4942.64 → 4937.47 while expected equity is unchanged (4900.6299) — the ledger did not move between the two generations, so the gap moved with equity alone again. That is consistent with open-position unrealised being a missing term, but `unrealized_now` is still **null** in the scorecard and no snapshot carries the unrealised figure at the scorecard's instant, so the +36.84 still cannot be attributed from the scorecard alone.
- **First-hand cross-check:** the three disclosed terms sum to the gap to within −2.54 using the nearest heartbeat unrealised — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus open-position unrealised +22.1658 (heartbeat 09:38:14Z, 8 min after the scorecard's generation) = +39.3776 vs unexplained +36.8401, residual **−2.5375**, inside the 5.00 tolerance. Honest limit: the unrealised moves with the market — the daily recon's own open-position unrealised at 08:19:27Z was +28.4916, which would leave +8.86, outside tolerance. The cross-check is therefore approximate, not a scorecard-native attribution; it holds only for the nearest-in-time unrealised figure.
- Carried: the run-22 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, capture the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this PR; no daemon state changed by this leg.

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
