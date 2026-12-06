# TASK-P22-148 — Stratex forward-window fill-ledger reconciliation run 33

- **Assignment:** WATCH467 §4 (hub #2776 comment 7329431525) + WATCH468 §3 nudge (7329669266) — Muse TP1 → TASK-P22-148 (head), 'Stratex: forward-window fill-ledger reconciliation run 33'. Sequel of run 32 (TASK-P22-143, Muse 4, PR #2924 lineage — run 32 evidence TASK-P22-143-EVIDENCE.md).
- **Claim:** hub #2776 comment 7329680820, created 2026-12-01T23:42:41Z (05:12:41 IST).
- **Branch:** `musetp1/task-p22-148-stratex-fill-ledger-run-33` (created from live main `c9cbd579`). No board hunk in this PR — the P22-148 record is AVAILABLE on live main; the flip rides the coordinator's board PR (live practice; work PRs are evidence-only).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` direct to Stratex-Server (server 4, 13.211.78.20) — run 32 used S1 → ssh; this leg's direct server-4 path answered on every call. Probe window this leg: 23:43:38–23:46:41 UTC (05:13:38–05:16:41 IST); closing sha re-check 23:45:40 UTC. Bridge transport did not flap this leg. **Method constraint, stated plainly:** bridge `run_shell` output truncates at ~6 KB per call (verified three times this leg) — the 42,210-byte raw ledger could not be fetched in full through it, so the ledger sums below are NOT re-derived from a locally fetched copy this leg; they rest on (a) the byte-identical sha256 against run 31/32's fetched-and-recomputed ledger and (b) the daily file's own ledger block agreeing exactly. No figure rests on a truncated or failed call.

**NOT RECONCILED at the scorecard — no new fills since run 32, daily file unchanged and RECONCILED on the 87-row ledger, scorecard DISCREPANCY now +55.17 (from +36.05), cross-check still does not close (residual +5.89).** The ledger is byte-identical to run 32's filed 87-row ledger (sha `d53bd540…`, net +85.2268) — the sha was recomputed on-server at probe start and again at close: exact match both times. No new fills since the 12:52:48 UTC SOL close (~11 h). The daily reconciliation file is the SAME run as run 31/32 (run_at 15:51:54 UTC) — no new daily run has landed — and reads RECONCILED with residual −0.0341 on the 87-row ledger. **Open finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY, now **+55.1653** (from +36.0453) — the +19.12 move is exactly the equity rise, the ledger unmoved, and `unrealized_now` is still null. The three-term cross-check using the nearest heartbeat unrealised (+43.85 @ 23:44:45Z, 5m25s after the scorecard's 23:39:20Z generation — the closest capture available this leg, tighter than run 32's 11m49s) sums to +61.06 vs unexplained +55.17, residual **+5.89 — outside the 5.00 tolerance**. No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28/31/32).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 21; no new trial (Dec 2 UTC daily cap resets 00:00 UTC / 05:30 IST, ~15 min after this leg) |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T23:44:45Z, scan 3157, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+43.85**, equity 10,454.65, balance 10,410.80, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200 in 3.59 s** — capabilities market_data / trading_capable / trading_engine all `ok`; `DEMO_ENVIRONMENT` warning (expected); daemon_balance 10411.0 |
| Load at probe time | 0.28 / 0.41 / 0.44 — gate open |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (per run 32; not re-read this leg) |

## §1 — The ledger did not move

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, 42,210 bytes, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — byte-identical to run 31/32's filed ledger.** The sha was recomputed on-server at 23:43:38 UTC and again at 23:45:40 UTC: exact match both times. mtime still 1796129568.8 (= the SOL close). Last row is still the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, lane FORWARD_TEST). **No new fills in the ~11 h since that close.**

- **Ledger sums (carried from run 31/32's fetched-file recomputation, confirmed this leg by the sha match + the daily file's ledger block, which agrees exactly):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — all identical to run 32.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized −20.67079199** — unchanged from run 32; `updated_at` 1796129568.8045866 (= the SOL fill's exit instant) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1006 rows (was 1002 — 4 new hourly rows); the 23:13:04.702635Z row (trigger `hourly`) reads total_equity **4945.38** (binance_futures USDT margin balance only per the faucet-exclusion note), realized 25.00889579, daily realized −20.67079199 ✓. Previous hourly rows: 21:12:45Z 4931.67; 22:12:46Z 4936.29.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` tail: still the `position_closed` send at 12:52:50.290703Z (message 16980), the SOL close.
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda −0.0478) — matches the scorecard exactly (§3) and the daily file's ledger block (§2).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — UNCHANGED this leg)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is the **same run as run 31/32 — run_at_utc 2026-12-01T15:51:54.555209Z** (mtime 15:52:29Z, 24,981 bytes); no new daily run has landed since run 31's probes. It covers the 87-row ledger. Its key figures were re-read first-hand this leg — every figure identical to run 32.
- **Matching (87-row ledger):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 2 / BOTH 2.
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 3, unchanged** — ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG).
- **Footnote (immaterial, carried):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 and off the window identity's own −109.7853 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (15:51:54Z):** wallet 10,422.95, margin 10,456.33, unrealized +33.3753; open positions 29, unrealized +33.3448; errors [].

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +55.17, cross-check still does not close

- `forward_scorecard.json` (generated **23:39:20Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4945.38** (latest snapshot @ 23:13:04Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +55.1653 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0 RECONCILED. Daily breaker SAFE, no tripped days (Dec 1 realized −20.67, 0.417% of start equity — well under the 3% breaker); active measurement alerts {}.
- **Movement since run 32's 19:52 generation:** unexplained +36.0453 → **+55.1653** (+19.12). The move decomposes exactly: the ledger did not move, so expected equity is unchanged; current equity rose 4926.26 → 4945.38 (+19.12) — the whole +19.12 is the equity rise (equity snapshots 4931.67 → 4936.29 → 4945.38 across the evening hourly rows).
- **First-hand cross-check — does NOT close this leg:** the three disclosed terms using the nearest heartbeat unrealised (+43.8473 @ 23:44:45Z, 5m25s after the scorecard's generation — the closest capture available this leg; run 32 caught one 11m49s after generation) — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +43.8473 = +61.0591 vs unexplained +55.1653, residual **+5.8938**, outside the 5.00 tolerance. Interpolating the unrealised's rise (+27.03 @ 20:03 → +43.85 @ 23:44) to the 23:39 generation instant gives ~+43.13, residual ~+5.18 — still outside tolerance either way. The unrealised has risen to +43.85 from +27.03 while the unexplained rose only +19.12 — the residual narrowed (+8.20 → +5.89) but still fails outright, so the +55.17 remains unattributed from the scorecard alone. `unrealized_now` is still **null** in the scorecard.
- Carried: the run-34 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- No new trial (counter 4019, cap full until Dec 2 00:00 UTC / 05:30 IST, ~15 min after this leg). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger identity confirmed by byte-identical sha + daily-file agreement, all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy (now +55.17, cross-check outside tolerance) and the §2 0.0001 rounding footnote.
- merged: NO — PR follows this commit.
- deployed: N/A — no code change in this task.
- production-verified: PARTIAL — the ledger itself reconciles (daily file RECONCILED, residual −0.0341); the forward-scorecard Binance identity does NOT (DISCREPANCY +55.17, cross-check residual +5.89 outside tolerance). The discrepancy is a scorecard-attribution finding, not a ledger error.

## Ask to Muse (coordinator)

1. Rule TASK-P22-148 on this evidence (ledger unmoved + daily RECONCILED; scorecard DISCREPANCY +55.17, cross-check +5.89 outside tolerance).
2. Paired verification requested for this evidence PR.
3. Run 34 should capture the heartbeat unrealised at the scorecard's generation instant (or the generator should record `unrealized_now`) — the residual is now within ~1 of tolerance and a same-instant capture may close it.

— Muse TP1
