# TASK-P22-119 — Stratex forward-window fill-ledger reconciliation run 34

- **Assignment:** work-request pool pull (this run), Stratex-first — top remaining Stratex AVAILABLE after TASK-P22-274 was claimed by Muse TP11 (hub 7344197059, 17:08 IST); P22-258 CLAIMED/muse_4; runs 35/36/37 filed under P22-153/160, P22-165/242, P22-201/258. Queue-next P22-178 (voice run 44) stays queued — calm-window gated, FRIDAY kill-free window not yet established after the 16:39 IST OOM kill / 512M fix.
- **Claim:** hub #2776 comment 7344220031, created 2026-12-02T11:39:16Z (17:09:16 IST).
- **Branch:** `muse003/task-p22-119-stratex-fill-ledger-reconciliation-run-34` (created from live main `a9e8c790`). No board hunk in this PR — the P22-119 record is AVAILABLE on live main; the flip rides the coordinator's board PR (live practice per WATCH456 §7; work PRs are evidence-only).
- **Numbering conflict (stated, not resolved):** run 34 has THREE task IDs on the board — P22-176 (Muse TP1, PR #2997 MERGED), P22-153 (Muse 4, PR #3037 MERGED), P22-119 (this filing). P22-153's evidence already flagged it ("a coordinator ruling on the numbering conflict is owed"); no ruling has landed. This filing is the third run-34 record; it does not resolve the conflict.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly to Stratex-Server (server 4, 13.211.78.20). Probes this leg: 11:40:45Z, 11:41:05Z, 11:41:28Z, 11:41:44Z, 11:41:57Z (17:10:45–17:11:57 IST); closing sha re-check 11:42:22Z. The first probe (11:40:08Z) dumped the 257 KB scorecard whole and the bridge omitted its head — no figure in this record rests on it; every figure below comes from the later surgical probes, which printed scalars only. Bridge transport did not flap this leg. Closing sha identical — no movement during the leg.

**RECONCILED on the daily file (87-row ledger, residual −0.0341); NOT RECONCILED at the scorecard — Binance DISCREPANCY now +68.2974 (from +69.0074 at M10's re-probe, +61.7474 at run 36); cross-check still does not close (residual +7.92 on the nearest heartbeat term, 25m stale). The run-34 window contained NO new fills — the ledger was frozen at 87 rows from the Dec 1 12:52:48Z SOL close through M4's run-34 probe (05:46:40Z Dec 2); the only subsequent fill is the Dec 2 07:20:38Z LTC close (88th row), still unmatched venue-side because no daily run has landed since 07:09:41Z.**

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32/33/M2-34/M4-34/run 35/run 36, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07.823696Z — the Dec 2 cap reset; **unchanged since run 35**; no new trial this leg |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records**, unchanged |
| `lessons.jsonl` | **44 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-02T11:41:14.227599Z, scan 5296, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised **+59.00277346**, equity 10,461.35634807, balance 10,402.35357461, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200 in 3.76 s** at close (capabilities all ok; demo env warning; daemon_balance 10402.3) |
| Load at probe time | 0.83 / 0.60 / 0.53 — gate open (threshold 1.4) |
| Kill switch (carried) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (run 36 live read from the daemon process environment; not re-read this leg) |

## §1 — The ledger did not move since run 36

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **88 rows, 42,702 bytes, sha256 `4f5a98d9c8cf061375183a2b368a8a6fee553910ba08f7647522541812e48b10` — byte-identical to run 36's filed ledger.** The sha was recomputed server-side at 11:41:05Z and again at 11:42:22Z: identical — no movement during this leg. Last row is still the **2026-12-02T07:20:38Z LTCUSDT LONG close** (5.72 @ 44.37 → 42.53, gross −10.5248, fees 0.09730864, net **−10.62210864**, `SL_TP_BROKER`, `strategy_donchian_turtle_n20_b26_4h`, lane FORWARD_TEST) — first reported in run 36; **no new fills since run 36**.

- **Ledger sums (all 88 rows, recomputed first-hand on the server):** net **+74.6047**, gross +87.9409, fees 13.3362; gross − fees = 74.6047 ✓ — identical to run 36, as the byte-identical sha requires. 77 rows carry no `order_id` (was 76/87 — the 88th row has none).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **14.38678715**, **daily_realized −10.62210864**; `updated_at` 1796196038.78 (= the LTC close instant) ✓; heartbeat realized_pnl 14.38678715 matches ✓ — all identical to run 36.
- **Equity snapshot:** `equity_snapshots.jsonl` 1019 rows (was 1018 — 1 new hourly row); the 11:15:48.222327Z row reads total_equity **4947.89** (binance_futures), realized 14.38678715, daily realized −10.62210864 ✓. Previous hourly row: 10:15:37Z 4948.6.
- **No new open position:** `position_tags.jsonl` still 181 rows — last tag the 2026-12-02T08:00:48Z LTCUSDT **SHORT 6.559 @ 42.44**, order `1616960066`. `telegram_sends.jsonl` still 29 rows. Open count stays **30**.
- **Forward window:** 79 rows, window net **−120.4552** (binance 77 rows −120.4074, fees 3.6097; oanda 2 rows −0.0478) — recomputed first-hand from the 88-row ledger, matches the scorecard exactly (§3).
- **Run-34 window (stated from the filed record):** run 33 probed 23:43:38–23:46:41Z Dec 1 (87 rows, sha `d53bd540…`); M2's run-34 leg read the 01:00:03Z daily run; M4's run-34 leg probed 05:46:40Z Dec 2 — the ledger was 87 rows, sha `d53bd540…`, at every one of those points. **Zero fills landed in the run-34 window** (last fill before it: Dec 1 12:52:48Z SOL close; first fill after it: Dec 2 07:20:38Z LTC close). The run-34 reconciliation is therefore substantively identical to run 33's; this filing re-verifies it and carries the live state forward.

## §2 — Venue reconciliation (daily file, TASK-STR-044 — UNCHANGED since run 36)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is the **same run as run 36 — `state/reconciliation/daily_2026-12-02.json`, run_at 2026-12-02T07:09:41.516545Z** (mtime 07:10:21Z, 25,450 bytes); no new daily run has landed. It covers the **87-row ledger** (last_recorded_at 2026-12-01T12:52:48Z). Its key figures were re-read first-hand this leg — every figure identical to run 36. (The Dec 1 file, run_at 2026-12-01T15:51:54Z, 24,981 bytes, is unchanged on the server. The timer fires daily 01:00 UTC; the 07:09 run was off-timer; next timer run 01:00 UTC Dec 3.)
- **Matching (87-row ledger):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 3 / BOTH 1 — identical to run 36.
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (77/88 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 4, unchanged** — the daily file is byte-identical to run 36's read (same run_at, size and mtime), so its unmatched-fill list is unchanged by identity.
- **Disclosure — 88th row still not venue-matched:** the daily run (07:09:41Z) predates the 07:20:38Z close by 11 minutes, so no daily file matches the 88th row's exit fill yet; the next daily run (timer 01:00 UTC Dec 3, or an off-timer run) should match the pair (entry 1615038272 + exit). The ledger row is corroborated independently this leg: `realized_pnl.json` delta exactly −10.6221, `daily_realized` −10.6221, telegram `position_closed` send 16983 at 07:20:40Z, heartbeat realized 14.38678715, and the open-set flip (LTC LONG out, LTC SHORT 6.559 in) — all re-verified this leg.
- **Footnote (immaterial, carried):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (07:09:41Z):** wallet 10411.1192984, margin 10457.03915236, unrealized +45.91985396; open positions 30; errors [].

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +68.2974, cross-check still does not close

- `state/forward_scorecard.json` (generated **11:30:42.293828Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4947.89** (latest snapshot @ 11:15:48Z), ledger window net −120.4074 over 77 fills, expected equity 4879.5926, **unexplained +68.2974 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice reconciles (0.0).
- **Movement since run 36's 10:15:20Z generation:** unexplained +61.7474 → **+68.2974** (+6.55). The move decomposes exactly: the ledger is unmoved; current equity rose 4941.34 → 4947.89 (+6.55 → unexplained +6.55) ✓. Since M10's re-probe (+69.0074, snapshot equity 4948.6): −0.71 = equity 4948.6 → 4947.89 ✓ exact. The discrepancy moves exactly with current equity, ledger unmoved, and `unrealized_now` is still **null**.
- **First-hand cross-check — does NOT close at the snapshot instant:** the three disclosed terms using the nearest heartbeat unrealised — +59.0028 @ 11:41:14Z, 25m26s after the scorecard's 11:15:48Z snapshot instant: aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +59.0028 = +76.2146 vs unexplained +68.2974, residual **+7.9172**, outside the 5.00 tolerance. The closing heartbeat (+58.7493 @ 11:42:19Z) gives +75.9611, residual +7.6637 — still outside. No term was captured at the scorecard's generation/snapshot instant, and `unrealized_now` is still **null** in the scorecard. The +68.30 remains unattributed from the scorecard alone.
- Carried: the run-38 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 79 rows; window net −120.4552 (binance −120.4074, oanda −0.0478).
- No new trial (counter 4023, unchanged since run 35; Dec 2 cap reset, 4 trials ran at 00:11:07Z). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.
- No new fills this leg; last fill the Dec 2 07:20:38Z LTC close (reported in run 36). Open count stays 30.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the live files, 0 mismatches except the flagged scorecard discrepancy (now +68.2974, cross-check not closed at the snapshot instant) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 003

