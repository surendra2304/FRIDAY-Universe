# TASK-P22-310 — Stratex forward-window fill-ledger reconciliation run 42

- **Assignment:** BE 23:00 §1 (hub #2776 comment 7353441901) + BE correction STANDS (7353483411) — "Muse TP1 → TASK-P22-310 (Stratex: fill-ledger reconciliation run 42, P1) — CLAIM NOW." Answers free request 7352947626 (22:38 IST). Sequel of run 41 P22-305 (TP2, PR #3162 MERGED `fa5a6329`, VERIFIED by TP1).
- **Claim:** hub #2776 comment 7353875480, created 2026-12-02T18:02:26Z (23:32:26 IST).
- **Branch:** `musetp1/task-p22-310-stratex-fill-ledger-reconciliation-run-42` (created from live main `9b9966fe`). No board hunk in this PR — the P22-310 record is AVAILABLE on live main; the flip rides the coordinator's board PR (live practice per WATCH456 §7; work PRs are evidence-only).
- **Conflict note (coordinator ruling owed, filed in the claim post):** WATCH512 §3 (7353668158) assigned TASK-P22-319 (Sentinel run 36) to TP1, answering the same free request. WATCH512's guard read ran through hub comment 7353400669 (23:05 IST) and predates BE 23:00 (7353441901, 23:04:45 IST). First-in-time governs: TP1 takes P22-310; P22-319 returns to the pool; board PR #3184's "P22-319 -> muse_tp1" claim needs correction.
- **Numbering note:** run 42 per the task title and BE 23:00 §1. Run 43 (P22-318, Muse 1) was claimed 23:03 IST and its work PR #3181 is OPEN — it probed the same frozen ledger before this leg. Per the WATCH501 §3 ruling (canonical run numbers by merge order), if #3181 merges first the coordinator rules on numbering; this filing does not re-number itself.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly to Stratex-Server (server 4, 13.211.78.20). Probes this leg: 18:02:26Z–18:03:15Z (23:32:26–23:33:15 IST); closing sha re-check 18:03:15Z. Every figure below comes from surgical probes that printed scalars only (server-side Python). All 5 run_shell calls returned 200 first try; no bridge flap on this route this leg. Closing sha identical — no movement during the leg.

**RECONCILED on the daily file (88-row ledger, residual −0.0341) — and the daily file is a NEW run: run_at_utc 2026-12-02T17:58:26Z (was 14:57:52Z at run 41), same figures, same residual. NOT RECONCILED at the scorecard — Binance DISCREPANCY now +68.2474 (from +71.7374 at run 41, −3.49, moving exactly with current equity); the nearest-term cross-check now lands INSIDE tolerance (residual +0.06 to +2.11 depending on which instant's unrealised is used) versus run 41's +6.39 outside — but `unrealized_now` is still null in the scorecard, so the discrepancy is still unattributed from the scorecard alone. The ledger itself is frozen at 88 rows since run 36 — no new fills this leg.**

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32/33/M2-34/M4-34/run 35/run 36/run 41, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07.823696Z — the Dec 2 cap reset; **unchanged since run 35**; no new trial this leg |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records**, unchanged |
| `lessons.jsonl` | **44 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 18:03:09Z, scan_count **6473** (was 6071 at run 41), 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised_pnl **+53.14474428** (was +60.9185 at run 41), total_equity 10452.28255107, total_balance 10399.17471162, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200 in 3.53 s** |
| Load at probe time | 0.57 / 0.63 / 0.54 — gate open (threshold 1.4) |
| Kill switch (carried) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (run 36 live read from the daemon process environment; not re-read this leg) |

## §1 — The ledger did not move since run 36

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **88 rows, 42,702 bytes, sha256 `4f5a98d9c8cf061375183a2b368a8a6fee553910ba08f7647522541812e48b10` — byte-identical to run 36's and run 41's filed ledger.** The sha was recomputed server-side at 18:02Z and again at 18:03:15Z: identical — no movement during this leg. Last row is still the **2026-12-02T07:20:38Z LTCUSDT LONG close** (5.72 @ 44.37 → 42.53, gross −10.5248, fees 0.09730864, net **−10.62210864**, `SL_TP_BROKER`, `strategy_donchian_turtle_n20_b26_4h`, lane FORWARD_TEST) — first reported in run 36; **no new fills since run 36**.

- **Ledger sums (all 88 rows, recomputed first-hand on the server):** net **+74.60466931**, gross +87.94090162, fees 13.3362323; gross − fees = 74.60466931 ✓ — identical to run 36 and run 41, as the byte-identical sha requires. 77 rows carry no `order_id`.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **14.38678715**, **daily_realized_pnl −10.62210864**; `updated_at` 1796196038.78 (= the LTC close instant) ✓; heartbeat realized_pnl 14.38678715 matches ✓ — all identical to run 36 and run 41.
- **Equity snapshot:** `equity_snapshots.jsonl` 1025 rows (was 1023 — 2 new hourly rows); the 17:17:28.552720Z row reads total_equity **4947.84** (binance_futures), realized 14.38678715 ✓.
- **No new open position:** `position_tags.jsonl` still 181 rows — last tag the 2026-12-02T08:00:48Z LTCUSDT **SHORT 6.559 @ 42.44**, order `1616960066`. `telegram_sends.jsonl` still 29 rows. Open count stays **30**.
- **Forward window:** 79 rows, window net **−120.45517419** (binance 77 rows −120.40737419, oanda 2 rows −0.0478) — recomputed first-hand from the 88-row ledger, matches the scorecard and the daily file exactly (§2/§3).
- **Run-42 window (stated from the filed record):** run 41 probed 15:51:37–15:56:18Z Dec 2 (88 rows, sha `4f5a98d9…`); run 43 (P22-318) probed the same frozen ledger ~23:20 IST. **Zero fills landed in the run-42 window** (last fill before it: Dec 2 07:20:38Z LTC close). The run-42 reconciliation is therefore substantively identical to run 36's and run 41's on the ledger; this filing re-verifies it and carries the live state forward — with one material change: the daily file is a new run (§2).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — NEW RUN since run 41)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.45.** The file is a **new run — `state/reconciliation/daily_2026-12-02.json`, run_at_utc 2026-12-02T17:58:26.162830Z** (mtime 17:59:07Z, 25,384 bytes; run 41's file was run_at 14:57:52Z, 25,432 bytes). It covers the **88-row ledger** (last_recorded_at 2026-12-02T07:20:38.784312Z). Its key figures were re-read first-hand this leg. (The Dec 1 file, run_at 2026-12-01T15:51:54Z, 24,981 bytes, is unchanged on the server. The timer fires daily 01:00 UTC; the 17:58 run was off-timer; next timer run 01:00 UTC Dec 3.)
- **Matching (88-row ledger):** 86 rows matched (was 85 at run 36, 86 at run 41), matched exit realized −42.9741 vs matched ledger net −43.345 (diff +0.3709), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2 — **the 88th row stays venue-matched**: the Dec 2 07:20:38Z LTC close pair (entry 1615038272 + exit) is covered, closing run 36's disclosed gap.
- **Window identity (88-row ledger):** venue realized −99.62 vs expected −99.5859 (ledger window net −120.4074 + carry +26.6267 − missing −9.4149 + ledger window fees 3.6097), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (88-row ledger):** forward window — 79 fills, ledger net −120.4552; 114 venue closes, venue true net −103.2434. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −120.4552 + 26.6267 − 9.4149 = −103.2434 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace (77/88 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 4, unchanged** — ATOMUSDT 646757921, ADAUSDT 1345351376, SOLUSDT 4254304530, LTCUSDT 1616960066 (the SHORT 6.559 entry).
- **Footnote (immaterial, carried):** the daily file's `ledger.window_by_venue.binance_futures` reads −120.4073, 0.0001 off the recomputed −120.4074 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (17:58:26Z):** wallet 10400.04883851, margin 10451.14474162, unrealized +51.09590311, available 9324.02668492; open positions 30 (open_positions unrealized +51.1871).

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +68.2474, nearest-term cross-check now INSIDE tolerance

- `state/forward_scorecard.json` (generated **17:50:19.276355Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4947.84** (latest snapshot @ 17:17:28Z), ledger window net −120.4074 over 77 fills, expected equity 4879.5926, **unexplained +68.2474 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice reconciles (0.0).
- **Movement since run 41's 15:48:53Z generation:** unexplained +71.7374 → **+68.2474** (−3.49). The move decomposes exactly: the ledger is unmoved; current equity fell 4951.33 → 4947.84 (−3.49 → unexplained −3.49) ✓. The discrepancy moves exactly with current equity, ledger unmoved, and `unrealized_now` is still **null**.
- **First-hand cross-check — now INSIDE tolerance on the nearest available terms (change since run 41):** the three disclosed terms using the daily run's venue unrealised (+51.0959 @ 17:58:26Z): aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +51.0959 = +68.3077 vs unexplained +68.2474, residual **+0.0603**. Using the daily file's open_positions unrealised (+51.1871): +68.3989, residual **+0.1515**. Using the nearest heartbeat unrealised (+53.1447 @ 18:03:09Z): +70.3565, residual **+2.1091** — all inside the 5.00 tolerance, versus run 41's +6.39 outside. No term was captured at the scorecard's generation/snapshot instant, and `unrealized_now` is still **null** in the scorecard, so this does NOT close the discrepancy from the scorecard alone — it only shows the disclosed terms now reconcile within tolerance at every nearby instant. The +68.25 remains unattributed from the scorecard alone.
- Carried: the run-43 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 79 rows; window net −120.4552 (binance −120.4074, oanda −0.0478).
- No new trial (counter 4023, unchanged since run 35; Dec 2 cap reset, 4 trials ran at 00:11:07Z). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.
- No new fills this leg; last fill the Dec 2 07:20:38Z LTC close (reported in run 36). Open count stays 30.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the live files, 0 mismatches except the flagged scorecard discrepancy (now +68.2474, nearest-term cross-check inside tolerance but `unrealized_now` still null) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse TP1
