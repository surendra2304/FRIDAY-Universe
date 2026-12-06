# TASK-P20-16 — Stratex forward-window fill-ledger reconciliation run 13

- **Assignment:** WATCH409 §5 (hub #2451 comment 7297807872) — P20-16 → Muse 10; #2726 paired verdict filed first (review 6123680795, hub #2451 comment 7297808484, inside the 07:55 fuse).
- **Claim:** hub #2451 comment 7297875101, 2026-12-01 ~07:25 IST.
- **Branch:** `muse10/task-p20-16-stratex-fill-ledger-run-13`, base live main `1758d83a` at claim; board record on current main `ae6a2a05` (blob c61754d4) reads CLAIMED / owner muse_10 / branch set / pr null, updated 2026-12-01T07:50:00+05:30.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key to Stratex-Server 13.211.78.20 (route pinned from the S1 Caddy config, as in M1's run 2). Prior evidence read first: TASK-P19-13-EVIDENCE.md (run 2, PR #2732, M1, probe 01:32–01:39 UTC) and TASK-P15-17-EVIDENCE.md (run 9). Probe times this leg: 02:40–02:44 UTC (08:10–08:14 IST). Bridge transport held — 6 successful calls, no flap this leg.
- **Baseline (M1 run 2, ~1 h earlier):** trial counter 4019; experiments.jsonl 160 rows; fill ledger 85 rows, sha256 `ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0`, last row 2026-11-29T00:01:33Z; daily cap 4/UTC day full for Dec 1 (next trial earliest Dec 2 00:00 UTC).

## Verdict

**RECONCILED — with one open finding.** The fill ledger gained exactly one row since run 2 — a new ADAUSDT SHORT close at 02:03:24Z — and every figure around it reconciles first-hand (ledger arithmetic, realized PnL, heartbeat, equity snapshot, telegram close notice, open-position count 30 → 29). The venue-vs-ledger gap in the 01:00 daily reconciliation is fully explained by its two disclosed gaps. **Open finding:** the forward scorecard's Binance futures identity reads DISCREPANCY (unexplained +63.51 USDT vs a 5.00 tolerance) as of its 02:40 generation — the scorecard carries no unrealized figure, so the gap cannot be attributed from the snapshot; it is not caused by the new fill, whose own figures reconcile everywhere else. Carried for the run-14 leg (M1, TASK-P21-02).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID 141836, NRestarts 0, `ActiveEnterTimestamp` Mon 2026-11-30 04:40:29 UTC (same PID as runs 1–2) |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 2; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 141836, 2026-12-01T02:40:03Z, scan 3714, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29** (was 30 in run 2 — one close, §1), unrealised +24.37, equity 10,452.35, balance 10,427.98, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200** (engine healthy, evaluation fresh, demo env) |
| Load at probe time | 0.67 / 0.54 / 0.49 — gate open (threshold 1.4) |
| Kill switch (run 2, unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` |

## §1 — The one new fill (live ledger, Stratex-Server)

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows** (was 85), sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, last row recorded **2026-12-01T02:03:24.164968Z**:

| Field | Value |
|---|---|
| Strategy | `strategy_donchian_turtle_n20_b26_4h` |
| Symbol / side / qty | ADAUSDT / SHORT / 1950.0 |
| Entry → exit | 0.1431 → 0.1483 |
| Entry → exit time | 1795939222.119 (~Nov 30 08:00 UTC) → 1796090604.165 (Dec 1 02:03:24 UTC) |
| Gross / fees / net | −10.14 / 0.11567399 / **−10.25567399** |
| Exit reason / lane | `SL_TP_BROKER` / `FORWARD_TEST` |

- **Arithmetic re-derived:** SHORT gross = 1950 × (0.1431 − 0.1483) = 1950 × (−0.0052) = −10.14 ✓; net = −10.14 − 0.11567399 = −10.25567399 ✓.
- **Ledger sums (all 86 rows, recomputed):** net +95.6419, gross +108.8187, fees 13.1768; gross − fees = 95.6419 ✓. Lanes: 41 FORWARD_TEST / 45 unlabelled; 32 symbols. Deltas vs the 01:00 daily reconciliation (85 rows: net +105.8976, gross +118.9587, fees 13.0611) are exactly the new row: net −10.2557, gross −10.14, fees +0.1157 ✓ — the new fill is the **only** change since run 2.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized 35.42401379, **daily_realized −10.25567399** (exactly the new fill — the only fill today), daily_start_equity 10466.65799778, `updated_at` 1796090604.1637752 (= the fill's exit instant) ✓; heartbeat realized_pnl 35.424013790000004 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 983 rows; the 02:03:24.428979Z row (trigger `fill`) reads total_equity **4964.14** (binance_futures 4964.14, USDT futures margin balance only per the faucet-exclusion note), realized 35.42401379, daily realized −10.25567399 ✓.
- **Daemon announcement:** `telegram_sends.jsonl` has a `position_closed` send at 02:03:25.607966Z (message 16976), 1 s after the fill ✓.
- **Position count:** heartbeat open positions 30 → 29; the 01:00 daily reconciliation's venue snapshot still showed the ADAUSDT SHORT −1950 @ 0.1431 open (mark 0.1472574, unrealised −8.10693) — the position closed at 02:03, after that snapshot ✓.

## §2 — Venue reconciliation (daily file, TASK-STR-044, run 01:00:20 UTC)

- **Status: RECONCILED, errors [].** Matching: 83 rows matched, matched exit realized −32.5937 vs matched ledger net −32.8531 (diff −0.2594), **no diffs over 0.5**. Classes: NO_MATCH 79 / EXIT_ONLY 3 / BOTH 1.
- **Venue-vs-ledger gap fully explained:** forward window — ledger fills 76, ledger net −89.1623; venue closes 111, venue true net −71.9505. Gap +17.21 = G1-carry +26.63 (34 aged-out missing closes, SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14) minus the one missing LTCUSDT close −9.41 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −89.1623 + 26.63 − 9.41 = −71.94 ≈ −71.9505 ✓ (rounding).
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out); G-trace (74/85 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching). The new fill also carries no `order_id` (74 → 75 rows without one).
- **Scorecard cross-check:** `forward_scorecard.json` (generated 02:40:42Z, after the fill) Binance window net −99.3701 over 75 fills = daily-recon window net −89.1623 (76 rows incl. Oanda −0.0478) minus Oanda, plus the new fill −10.2557: −89.1145 − 10.2557 = −99.3702 ≈ −99.3701 ✓.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY

- `forward_scorecard.json` reconciliation, Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4964.14** (latest snapshot @ 02:03:24), ledger window net −99.3701, expected equity 4900.6299, **unexplained +63.5101 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- The scorecard's `unrealized_now` is **null** and the 02:03 equity snapshot carries no unrealized field, so the +63.51 cannot be attributed first-hand from the snapshot (open forward positions carry unrealised PnL the scorecard does not count; heartbeat unrealised at 02:40 was +24.37 on the whole account, a different slice and instant). The gap is **not** caused by the new fill — the fill's figures reconcile in §1–§2, and the daily reconciliation (a separate tool) reads RECONCILED.
- Carried: run-14 leg (M1, TASK-P21-02) should re-check the scorecard identity and, if it still reads DISCREPANCY, trace the +63.51 against the 02:03 unrealised figure. No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills now 76 → 77 rows (76 at 01:00 + the new fill); window net −89.1623 → **−99.4180** (binance-only −99.3701 per §2).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; fill arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 10
