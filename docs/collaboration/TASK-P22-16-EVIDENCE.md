# TASK-P22-16 — Stratex forward-window fill-ledger reconciliation run 16

- **Assignment:** WATCH414 §3 (hub #2451 comment 7300999504) — P22-16 → Muse 10; #2769 paired verdict filed first (review 6125756053, COMMENTED, 11:11:08 IST, inside the 12:30 fuse).
- **Claim:** hub #2451 comment 7301066036, 2026-12-01 ~10:13 IST.
- **Branch:** `muse10/task-p22-16-stratex-fill-ledger-run-16`, base live main `5266f68b` at claim; live main `e0f4eb3b` at evidence time.
- **Board:** P22-16 claim confirmed per WATCH415 §2; board PR #2774 merged (WATCH416 §1). MERGED/COMPLETE flips ride WATCH417's board PR (board flips are coordinator-only; no board hunk in this work PR).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 05:43–05:46 UTC (11:13–11:16 IST). Bridge transport held — 5 successful calls, no flap this leg.
- **Baseline (run 13, Muse 10, TASK-P20-16, probes 02:40–02:44 UTC):** trial counter 4019; experiments.jsonl 160 rows; fill ledger 86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, last row 2026-12-01T02:03:24Z; open positions 29; forward scorecard Binance DISCREPANCY +63.51.

## Verdict

**RECONCILED — with one open finding.** The fill ledger is byte-identical to run 13 — no new fills since 02:03 UTC — and every figure around it reconciles first-hand (ledger arithmetic, realized PnL, heartbeat, equity snapshots, the 04:00 open-position tag, the daily reconciliation's window identity). The venue-vs-ledger gap is fully explained by its two disclosed gaps. **Open finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY, but narrowed to **+31.81** (from +63.51 at run 13) as equity fell with no ledger movement — consistent with open-position unrealised being the missing term, still not attributable first-hand from the snapshot. Carried for the run-17 leg.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID 141836, NRestarts 0, `ActiveEnterTimestamp` Mon 2026-11-30 04:40:29 UTC (same PID as runs 1–2, 13) |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 13; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 141836, 2026-12-01T05:43:53Z, scan 4271, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30** (was 29 in run 13 — one new open, §1), unrealised +26.95, equity 10,456.25, balance 10,429.30, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200** (engine healthy, evaluation fresh 0.9 s, demo env) |
| Load at probe time | 0.70 / 0.62 / 0.55 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move; one new open position

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f` — byte-identical to run 13.** Last row is still the 2026-12-01T02:03:24Z ADAUSDT SHORT close (1950.0 @ 0.1431 → 0.1483, net −10.25567399). **No new fills in the ~3 h since run 13.**

- **Ledger sums (all 86 rows, recomputed):** net +95.6419, gross +108.8187, fees 13.1768; gross − fees = 95.6419 ✓ — identical to run 13. Lanes: 41 FORWARD_TEST / 45 unlabelled; 32 symbols; 75 rows carry no `order_id` (unchanged).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized 35.42401379, **daily_realized −10.25567399** (the 02:03 fill — still the only fill today), daily_start_equity 10466.65799778, `updated_at` 1796090604.1637752 (= the fill's exit instant) ✓; heartbeat realized_pnl 35.424013790000004 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 986 rows (was 983 — 3 new hourly rows); the 04:46:52.901116Z row (trigger `hourly`) reads total_equity **4932.44** (binance_futures 4932.44, USDT futures margin balance only per the faucet-exclusion note), realized 35.42401379, daily realized −10.25567399 ✓.
- **New open position (not a fill):** `position_tags.jsonl` gained a tag at 04:00:40.605509Z — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` has the matching `trade_executed` send at 04:00:41.707743Z (message 16977), 1 s after the tag ✓. This is the open 29 → 30. The latest close notice is still the 02:03:25Z `position_closed` send (message 16976).

## §2 — Venue reconciliation (daily file, TASK-STR-044, run 03:45:37 UTC)

- **Status: RECONCILED, residual −0.0342 vs tolerance 10.45.** (Note: this leg's daily file ran 03:45:37 UTC, not 01:00 — it is the Dec 1 file on the server, `daily_2026-12-01.json`.)
- **Matching:** 84 rows matched (was 83 at 01:00 — the 02:03 fill is now in the window), matched exit realized −42.7337 vs matched ledger net −43.1088 (diff +0.3751), **no diffs over 0.5**. Classes: NO_MATCH 79 / EXIT_ONLY 3 / BOTH 2.
- **Venue-vs-ledger gap fully explained:** forward window — 77 fills, ledger net −99.4179; 112 venue closes, venue true net −82.2061. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −99.4179 + 26.6267 − 9.4149 = −82.2061 ✓ exact. Window identity cross-check: venue realized −78.7422 vs expected −78.708 (ledger window net −99.3701 + carry +26.6267 − missing −9.4149 + ledger window fees 3.4503), residual −0.0342 ✓.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (75/86 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching). 4 unmatched zero-realized fills (ALGO/SOL/ATOM/LTC orders) — same class as run 13.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY narrowed

- `forward_scorecard.json` (generated 05:42:48Z, after the last equity snapshot) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4932.44** (latest snapshot @ 04:46:52Z), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +31.8101 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since run 13:** unexplained +63.5101 → **+31.8101**; current equity 4964.14 → 4932.44 while expected equity is unchanged (4900.6299) — the ledger did not move between the two generations, so the gap moved with equity alone. That is consistent with open-position unrealised being the missing term (heartbeat unrealised +26.95 at 05:43; daily-recon venue unrealised +14.97 at 03:45 on 29 opens), but `unrealized_now` is still **null** in the scorecard and no snapshot carries the unrealised figure at the scorecard's instant, so the +31.81 still cannot be attributed first-hand from the snapshot. The gap is **not** caused by any new fill — there is none.
- Carried: the run-17 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, trace the +31.81 against the unrealised figure at the scorecard's snapshot instant. No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 77 rows; window net −99.4179 (binance −99.3701, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 10
