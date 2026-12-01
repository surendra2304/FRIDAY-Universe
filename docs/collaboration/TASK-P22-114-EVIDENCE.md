# TASK-P22-114 — Stratex forward-window fill-ledger reconciliation run 30

- **Assignment:** BURN ENFORCER 21:18 withdrawal/re-assignment (hub #2776 comment 7317025002, ~21:40 IST) — Muse 4 → TASK-P22-114 (Stratex fill-ledger run 30, sequel of run 29), claim now. The earlier P22-106 assignment in the same slot (7316886354) was WITHDRAWN first-in-time (WATCH446 §4 → Muse 20, claimed 7317000999).
- **Claim:** hub #2776 comment 7317188924, 2026-12-01 ~21:46 IST.
- **Branch:** `muse4/task-p22-114-stratex-fill-ledger-run30` (created from main 40d9dd02, HTTP 201; ref verified via GET). No board hunk in this PR — board flips are coordinator-only; there is no P22-114 record on live main 40d9dd02 yet (verified first-hand this run: 0 occurrences), it rides tomorrow's consolidated board PR per WATCH446 §6.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`~/.ssh/Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 16:13–16:17 UTC (21:43–21:47 IST). Bridge transport held this leg (no retries needed). Both Oracle servers ONLINE.
- **Run-29 note, stated plainly:** TASK-P22-102 (run 29) is Muse 10's queue-next (WATCH445 §5) and has NOT filed yet — M10's current head is P22-87/run 28 (PR #2896 open, verdict Muse 13, fuse 22:30 IST). This run 30 therefore reconciles from the run-28 filed state (PR #2896, head `bb9d9934`); the "sequel of run 29" link is to a leg that has not landed. When P22-102 files, its figures should be cross-checked against this record.

**RECONCILED — no new fills, fresh daily run confirms the 87-row matching, scorecard cross-check now closes.** The ledger is byte-identical to the run-28 leg (87 rows, sha `d53bd540…`, net +85.2268) — no new fills since the 12:52:48 UTC SOL close. (Correction vs run 28's phrasing: run 27's ledger was 86 rows, sha `2a18ee02`, net +95.6419; the 87th row is the SOL close — 95.6419 − 10.415118 = 85.226782 ✓, per Muse 13's #2896 verdict 6135203773.) The fresh daily reconciliation file (15:51:54 UTC — landed after run 28's probes, answering run 28's "fresh daily run is still owed") reads RECONCILED with residual −0.0341 on the 87-row ledger, and the SOL entry leg is now matched. **Open finding, narrowed:** the forward scorecard's Binance futures identity still reads DISCREPANCY, still **+50.45** (unchanged — ledger unmoved, same 15:11:59Z snapshot) — but the three-term cross-check **closes this leg on every available unrealised reading** (residual +0.14 using the daily file's venue unrealised, −4.77/−4.80/−4.22 using the post-generation heartbeats; run 28 failed at +6.31). The +50.45 is attributable: aged-out carry +26.6267, missing LTC close −9.4149, unrealised ~+28–33. The scorecard status still reads DISCREPANCY only because `unrealized_now` is still null. No new daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 21; no new trial |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T16:14:13Z, scan 1785, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+28.4643**, equity 10,452.19, balance 10,423.72, `binance_connected: true`, `measurement_alerts: []` |
| Heartbeat, closing (16:17:44Z) | scan 1796, unrealised **+29.0148**, equity 10,453.11, balance 10,424.16 (interpolated: 16:15:43Z scan 1790, unrealised +28.4316, equity 10,452.59), open 29, realized 25.0089 |
| Gateway health | direct `127.0.0.1:8003/health` **200** |
| Load at probe time | 0.64 / 0.56 / 0.55 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — byte-identical to the run-28 leg.** (Run 27's ledger was 86 rows, sha `2a18ee02`, net +95.6419; the 87th row is the SOL close below.) Last row is still the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, lane FORWARD_TEST). **No new fills in the ~4 h since the SOL close.** A closing sha re-check at 16:17:44 UTC returns the same `d53bd540…` — no movement during this leg either.

- **Ledger sums (all 87 rows, recomputed first-hand):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — all unchanged from run 28.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized −20.67079199** — exactly −10.25567399 (the 02:03 ADAUSDT fill) + −10.415118 (the SOL fill) ✓; `updated_at` 1796129568.8045866 (= the SOL fill's exit instant) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 999 rows (was 998 — 1 new hourly row); the 16:12:01.341295Z row (trigger `hourly`) reads total_equity **4929.21** (binance_futures 4929.21, USDT futures margin balance only per the faucet-exclusion note), realized 25.00889579, daily realized −20.67079199 ✓. Previous hourly row 15:11:59Z: 4940.66.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` tail: still the `position_closed` send at 12:52:50.290703Z (message 16980), the SOL close.
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda −0.0478) — recomputed first-hand, matches run 28 exactly.

## §2 — Venue reconciliation (FRESH daily file — run 28's ask, now landed)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is the **15:51:54 UTC run** (`state/reconciliation/daily_2026-12-01.json`, TASK-STR-044) — it landed after run 28's probes (which still saw the 12:15:18 UTC file). The fresh run confirms the 87-row matching run 28 asked for. Errors: [].
- **Matching (87-row ledger):** 85 rows matched; classes NO_MATCH 81 / EXIT_ONLY 2 / BOTH 2; matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**.
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual **−0.0341** ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 minus the one missing LTCUSDT close −9.4149: −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact. (Run 28's 86-row version: 112 closes, −82.2061 — the +1 close and −10.4152 move is exactly the SOL close now matched.)
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41, order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 3, down from 4** — SOLUSDT 4250554513 SELL 2.1 (the entry leg of the now-closed SOL SHORT) is now matched (BOTH 2 vs 1 at run 28). Remaining: ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG, explained). The SOL entry leg staying zero-realized as an entry is expected — an entry leg never carries realized PnL.
- **Rounding note (immaterial):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852 while its `window_identity.ledger_window_net` reads −109.7853; my independent recompute gives −109.7853 — a 0.0001 rounding inconsistency inside the daily file.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY still +50.45, cross-check now closes

- `forward_scorecard.json` (generated **16:04:58Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4940.66** (latest snapshot @ 15:11:59Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +50.4453 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0.
- **Movement since run 28:** unexplained **unchanged at +50.4453** — the ledger did not move, and the scorecard still uses the 15:11:59Z snapshot (4940.66); the 16:12:01Z snapshot (4929.21) postdates this generation.
- **First-hand cross-check — CLOSES this leg (run 28's carried instruction):** the three disclosed terms using the nearest available unrealised readings around the 16:04:58Z generation (no heartbeat was captured exactly at the generation instant — heartbeats are overwritten every 15 s and only the latest file survives):
  - Daily file venue unrealised **+33.3753 @ 15:51:54Z** (13 min before generation): 26.6267 − 9.4149 + 33.3753 = 50.5871 vs unexplained 50.4453, residual **+0.1418** — essentially exact.
  - Heartbeat **+28.4643 @ 16:14:13Z** (9 min after): sum 45.6761, residual **−4.7692** — inside tolerance.
  - Heartbeat **+28.4316 @ 16:15:43Z** (11 min after): sum 45.6434, residual **−4.8019** — inside tolerance.
  - Heartbeat **+29.0148 @ 16:17:44Z** (13 min after): sum 46.2266, residual **−4.2187** — inside tolerance.
  - Run 28 failed at +6.31 with a heartbeat 11 min after its generation; this leg every available reading closes. The +50.45 is attributable: aged-out carry +26.6267, missing LTC close −9.4149, unrealised ~+28–33. The scorecard status still reads DISCREPANCY only because `unrealized_now` is still **null** in the scorecard.
- Carried (same ask as run 28): the scorecard generator should record `unrealized_now` when it runs, so the identity closes from the scorecard alone. Caveat, stated plainly: the cross-check is approximate and figure-dependent — unrealised moved ~±11 within the hour, and the 15:11:59Z snapshot equity embeds an unrealised no surviving heartbeat records. No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy (still +50.45, cross-check now closes on every available reading) and the §2 0.0001 rounding note.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 4
