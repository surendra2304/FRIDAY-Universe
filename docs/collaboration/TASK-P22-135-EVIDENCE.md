# TASK-P22-135 — Stratex forward-window fill-ledger reconciliation run 31

- **Assignment:** WATCH452 §4/§7 (hub #2776 comment 7320196699) — Muse 4 → TASK-P22-135 (head), 'Stratex: forward-window fill-ledger reconciliation run 31'. Queue [P22-135, P22-143, P22-144]. Sequel of TASK-P22-87 run 28 (Muse 10, PR #2896 merged 2026-12-01 22:43 IST). No run-29 (TASK-P22-102) or run-30 evidence doc has landed on live main, and no run-29/30 claim appears in the hub tail since the claim watermark — run 31 builds on run 28's filed 87-row ledger.
- **Claim:** hub #2776 comment 7320573912, created 2026-12-01T18:12:32Z (23:42:32 IST).
- **Branch:** `muse4/task-p22-135-stratex-fill-ledger-run-31` (created from live main 4df78564 — main moved from 8a007038 during this leg on the merge of PR #2916, Muse 2 TASK-P22-108, unrelated to this series; no run-29/30 evidence landed). No board hunk in this PR — P22-135 has no board record on live main; the record rides the Dec 2 consolidated board PR as CLAIMED muse_4 (WATCH452 §9).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`~/.ssh/Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 18:22–18:24 UTC (23:52–23:54 IST). Bridge transport did not flap this leg; two driver bugs on my side (inner script written to the wrong host's /tmp; JSON parse of a trailing exit-code line) — fixed, no figure rests on a failed call. Oracle Server 1 answered throughout.

**NOT RECONCILED at the scorecard — no new fills since run 28, daily file now fresh and RECONCILED on the 87-row ledger, scorecard DISCREPANCY now +43.24 (from +50.45), cross-check still does not close (residual +6.77).** The ledger is byte-identical to run 28's filed 87-row ledger (sha `d53bd540…`, net +85.2268) — the raw file was fetched in full this leg and the sha recomputed locally: exact match. No new fills since the 12:52:48 UTC SOL close (~5.5 h). The daily reconciliation file is now FRESH — a new run landed 15:51:54 UTC, after run 28's probes, and reads RECONCILED with residual −0.0341 on the 87-row ledger; run 28's stale-daily-run note is closed. **Open finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY, now **+43.2353** (from +50.4453) — the −7.21 move is exactly the equity fall, the ledger unmoved, and `unrealized_now` is still null. The three-term cross-check using the nearest heartbeat unrealised (+32.79 @ 18:22:02Z, 42 s after the scorecard's 18:21:20Z generation — effectively at the generation instant, as run 28 asked for) sums to +50.0018 vs unexplained +43.2353, residual **+6.7665 — outside the 5.00 tolerance** (run 28's residual was +6.31; run 27's −5.03, also outside). No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 21; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T18:22:02Z, scan 2176, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+32.79**, equity 10,452.28, balance 10,419.49, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (engine healthy, evaluation fresh, demo env; open 29, unrealised 32.79) |
| Load at probe time | 0.59 / 0.58 / 0.53 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — byte-identical to run 28's filed ledger.** The raw file (42,210 bytes) was fetched to this machine in full this leg and the sha recomputed locally: exact match. Last row is still the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, lane FORWARD_TEST). **No new fills in the ~5.5 h since that close.** A closing sha re-check at 18:24:14 UTC returns the same `d53bd540…` — no movement during this leg either.

- **Ledger sums (all 87 rows, recomputed first-hand from the fetched file):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — all identical to run 28.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized −20.67079199** — unchanged from run 28; `updated_at` 1796129568.8045866 (= the SOL fill's exit instant) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1001 rows (was 998 — 3 new hourly rows); the 18:12:28.227384Z row (trigger `hourly`) reads total_equity **4933.45** (binance_futures 4933.45, USDT futures margin balance only per the faucet-exclusion note), realized 25.00889579, daily realized −20.67079199 ✓. Previous hourly rows: 16:12:01Z 4929.21; 17:12:13Z 4933.09.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` tail: still the `position_closed` send at 12:52:50.290703Z (message 16980), the SOL close.
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda −0.0478) — recomputed first-hand from the fetched file, matches the scorecard exactly (§3).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — FRESH this leg)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is a **new run — run_at 2026-12-01T15:51:54Z** (mtime 15:52:29Z, 24,981 bytes), landed after run 28's 15:30–15:35Z probes; it covers the 87-row ledger. The full file was fetched and its figures verified first-hand this leg. **Run 28's stale-daily-run note is closed.**
- **Matching (87-row ledger):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 2 / BOTH 2 (run 28's 86-row file: 80/3/1 — the SOL close row moved from EXIT_ONLY to BOTH).
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓. Run 28's 86-row identity was venue −78.7422 vs expected −78.708, residual −0.0342; the venue realized moved exactly by the SOL close's realized −10.353: −78.7422 − 10.353 = −89.0952 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact. (Run 28: 112 closes, −82.2061; the +1 close / −10.4152 move is exactly the SOL close's net −10.415118 ✓.)
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 3, down from 4** — SOLUSDT 4250554513 SELL 2.1 (the entry leg of the now-closed SOL SHORT) is no longer listed; the fresh daily run matched the SOL close. Remaining, unchanged and explained: ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG).
- **Footnote (immaterial):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 and off the window identity's own −109.7853 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (15:51:54Z):** wallet 10,422.95, margin 10,456.33, unrealized +33.3753; open positions 29, unrealized +33.3448; errors [].

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +43.24, cross-check still does not close

- `forward_scorecard.json` (generated **18:21:20Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4933.45** (latest snapshot @ 18:12:28Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +43.2353 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since the 15:19 generation:** unexplained +50.4453 → **+43.2353** (−7.21). The fall decomposes exactly: the ledger did not move, so expected equity is unchanged; current equity fell 4940.66 → 4933.45 (−7.21) — the whole −7.21 is the equity fall.
- **First-hand cross-check — does NOT close this leg:** the three disclosed terms using the nearest heartbeat unrealised (+32.79 @ 18:22:02Z, 42 s after the scorecard's generation — effectively at the generation instant, as run 28 asked to capture) — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +32.79 = +50.0018 vs unexplained +43.2353, residual **+6.7665**, outside the 5.00 tolerance. Run 28's cross-check did NOT close either — its residual was +6.3119, outside the 5.00 tolerance (heartbeat +39.5454 @ 15:30:49Z). The unrealised has fallen to +32.79 from +39.5454 while the unexplained fell only −7.21 — the residual barely moved (+6.31 → +6.77). Same pattern as runs 21/24/27/28 — the cross-check is approximate and figure-dependent — but this leg it fails outright again, so the +43.24 remains unattributed from the scorecard alone. `unrealized_now` is still **null** in the scorecard.
- Carried: the run-32 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the fetched raw file, 0 mismatches except the flagged scorecard discrepancy (now +43.24, cross-check outside tolerance) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 4
