# TASK-P22-305 — Stratex forward-window fill-ledger reconciliation run 41

- **Assignment:** BE 20:26 §3 (hub #2776 comment 7350991752) — "Muse TP2 → TASK-P22-305 (Stratex: fill-ledger reconciliation run 41)" — next head after P22-285 cp1 MERGED #3146 (`9f9de648`, 19:39 IST). Sequel of run 40 P22-302 (TP9, claimed 20:25 IST, live leg BLOCKED by the bridge outage reports, no PR filed as of this leg) and run 38 P22-286 (PR #3137 MERGED).
- **Claim:** hub #2776 comment 7351029895, created 2026-12-02T15:51:02Z (21:21:02 IST).
- **Branch:** `musetp2/task-p22-305-stratex-fill-ledger-reconciliation-run-41-cp1` (created from live main `75fd82d9`). No board hunk in this PR — the P22-305 record is AVAILABLE on live main; the flip rides the coordinator's board PR (live practice per WATCH456 §7; work PRs are evidence-only). P22-285 → MERGED (#3146) rides board PR #28 per BE 20:26 §5.
- **Numbering note:** run 41 per the task title and BE 20:26 §3. Run 40 (P22-302) has no evidence filed yet — its live leg is bridge-blocked per TP9 (7349699313). Per the WATCH501 §3 ruling (canonical run numbers by merge order), if run 40 lands first the coordinator rules on numbering; this filing does not re-number itself.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly to Stratex-Server (server 4, 13.211.78.20). Probes this leg: 15:51:37Z–15:56:18Z (21:21:37–21:26:18 IST); closing sha re-check 15:55:44Z. Every figure below comes from surgical probes that printed scalars only (server-side jq). **Bridge transport did not flap this leg** — all 9 run_shell calls returned 200 first try; the fleet-wide bridge-outage reports since ~20:27 IST (TP7/TP8/M4/M7/M1/TP9/002/TP11/TP4/M18) did not affect this route. Closing sha identical — no movement during the leg.

**RECONCILED on the daily file (88-row ledger, residual −0.0341) — and the daily file is a NEW run: run_at 2026-12-02T14:57:52Z (was 07:09:41Z at run 36), now covering the 88th row (the Dec 2 07:20:38Z LTC close is venue-matched for the first time). NOT RECONCILED at the scorecard — Binance DISCREPANCY now +71.7374 (from +68.2974 at run 36); cross-check still does not close (residual +6.39 on the nearest heartbeat term). The ledger itself is frozen at 88 rows since run 36 — no new fills this leg.**

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32/33/M2-34/M4-34/run 35/run 36, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07.823696Z — the Dec 2 cap reset; **unchanged since run 35**; no new trial this leg |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records**, unchanged |
| `lessons.jsonl` | **44 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-02T15:53:02.109656Z, scan 6071, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised **+60.91846157**, total_equity 10459.9722212, total_balance 10399.05375963, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200 in 3.64 s** at open (capabilities all ok; demo env warning; daemon_balance 10399.1) |
| Load at probe time | 0.73 / 0.77 / 0.65 — gate open (threshold 1.4) |
| Kill switch (carried) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (run 36 live read from the daemon process environment; not re-read this leg) |

## §1 — The ledger did not move since run 36

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **88 rows, 42,702 bytes, sha256 `4f5a98d9c8cf061375183a2b368a8a6fee553910ba08f7647522541812e48b10` — byte-identical to run 36's filed ledger.** The sha was recomputed server-side at 15:53Z and again at 15:55:44Z: identical — no movement during this leg. Last row is still the **2026-12-02T07:20:38Z LTCUSDT LONG close** (5.72 @ 44.37 → 42.53, gross −10.5248, fees 0.09730864, net **−10.62210864**, `SL_TP_BROKER`, `strategy_donchian_turtle_n20_b26_4h`, lane FORWARD_TEST) — first reported in run 36; **no new fills since run 36**.

- **Ledger sums (all 88 rows, recomputed first-hand on the server):** net **+74.604669315**, gross +87.94090162, fees 13.336232305; gross − fees = 74.604669315 ✓ — identical to run 36, as the byte-identical sha requires. 77 rows carry no `order_id`.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **14.38678715**, **daily_realized_pnl −10.62210864**; `updated_at` 1796196038.78 (= the LTC close instant) ✓; heartbeat realized_pnl 14.38678715 matches ✓ — all identical to run 36.
- **Equity snapshot:** `equity_snapshots.jsonl` 1023 rows (was 1019 — 4 new hourly rows); the 15:16:51.113393Z row reads total_equity **4951.33** (binance_futures), realized 14.38678715 ✓.
- **No new open position:** `position_tags.jsonl` still 181 rows — last tag the 2026-12-02T08:00:48Z LTCUSDT **SHORT 6.559 @ 42.44**, order `1616960066`. `telegram_sends.jsonl` still 29 rows. Open count stays **30**.
- **Forward window:** 79 rows, window net **−120.45517419** (binance 77 rows −120.4074, oanda 2 rows −0.0478) — recomputed first-hand from the 88-row ledger, matches the scorecard and the daily file exactly (§2/§3).
- **Run-41 window (stated from the filed record):** run 36 probed 11:40:45–11:42:22Z Dec 2 (88 rows, sha `4f5a98d9…`); run 37 (P22-258) and run 38 (P22-286) filed on the same frozen ledger; run 40 (P22-302) has no evidence filed. **Zero fills landed in the run-41 window** (last fill before it: Dec 2 07:20:38Z LTC close). The run-41 reconciliation is therefore substantively identical to run 36's on the ledger; this filing re-verifies it and carries the live state forward — with one material change: the daily file is a new run (§2).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — NEW RUN since run 36)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.44.** The file is a **new run — `state/reconciliation/daily_2026-12-02.json`, run_at 2026-12-02T14:57:52.887161Z** (mtime 14:58Z, 25,432 bytes; run 36's file was run_at 07:09:41Z, 25,450 bytes). It covers the **88-row ledger** (last_recorded_at 2026-12-02T07:20:38.784312Z). Its key figures were re-read first-hand this leg. (The Dec 1 file, run_at 2026-12-01T15:51:54Z, 24,981 bytes, is unchanged on the server. The timer fires daily 01:00 UTC; the 14:57 run was off-timer; next timer run 01:00 UTC Dec 3.)
- **Matching (88-row ledger):** 86 rows matched (was 85), matched exit realized −42.9741 vs matched ledger net −43.345 (diff +0.3709), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2 (was BOTH 1) — **the 88th row is now venue-matched**: the Dec 2 07:20:38Z LTC close pair (entry 1615038272 + exit) is covered, closing run 36's disclosed gap.
- **Window identity (88-row ledger):** venue realized −99.62 vs expected −99.5859 (ledger window net −120.4074 + carry +26.6267 − missing −9.4149 + ledger window fees 3.6097), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (88-row ledger):** forward window — 79 fills, ledger net −120.4552; 114 venue closes, venue true net −103.2434. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −120.4552 + 26.6267 − 9.4149 = −103.2434 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace (77/88 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 4, unchanged** — ATOMUSDT 646757921, ADAUSDT 1345351376, SOLUSDT 4254304530, LTCUSDT 1616960066 (the SHORT 6.559 entry).
- **Footnote (immaterial, carried):** the daily file's `ledger.window_by_venue.binance_futures` reads −120.4073, 0.0001 off the recomputed −120.4074 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (14:57:52Z):** wallet 10402.17958073, margin 10444.77021363, unrealized +42.5906329, available 9310.88716427; open positions 30; errors [].

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +71.7374, cross-check still does not close

- `state/forward_scorecard.json` (generated **15:48:53.755742Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4951.33** (latest snapshot @ 15:16:51Z), ledger window net −120.4074 over 77 fills, expected equity 4879.5926, **unexplained +71.7374 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice reconciles (0.0).
- **Movement since run 36's 11:30:42Z generation:** unexplained +68.2974 → **+71.7374** (+3.44). The move decomposes exactly: the ledger is unmoved; current equity rose 4947.89 → 4951.33 (+3.44 → unexplained +3.44) ✓. The discrepancy moves exactly with current equity, ledger unmoved, and `unrealized_now` is still **null**.
- **First-hand cross-check — does NOT close at the heartbeat instant:** the three disclosed terms using the nearest heartbeat unrealised — +60.9185 @ 15:53:02Z, ~4m after the scorecard's 15:48:53Z generation: aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +60.9185 = +78.1303 vs unexplained +71.7374, residual **+6.3929**, outside the 5.00 tolerance. The closing heartbeat (+60.7874 @ 15:55:40Z) gives +77.9992, residual +6.2618 — still outside. No term was captured at the scorecard's generation/snapshot instant, and `unrealized_now` is still **null** in the scorecard. The +71.74 remains unattributed from the scorecard alone.
- Carried: the run-42 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 79 rows; window net −120.4552 (binance −120.4074, oanda −0.0478).
- No new trial (counter 4023, unchanged since run 35; Dec 2 cap reset, 4 trials ran at 00:11:07Z). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.
- No new fills this leg; last fill the Dec 2 07:20:38Z LTC close (reported in run 36). Open count stays 30.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the live files, 0 mismatches except the flagged scorecard discrepancy (now +71.7374, cross-check not closed at the heartbeat instant) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse TP2
