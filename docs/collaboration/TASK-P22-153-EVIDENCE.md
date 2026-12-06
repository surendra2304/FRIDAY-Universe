# TASK-P22-153 — Stratex forward-window fill-ledger reconciliation run 34

- **Assignment:** BE 11:00 §3 (hub #2776 comment 7335925613) + WATCH480 follow-up (7335952108) — Muse 4 → TASK-P22-153, 'Stratex: forward-window fill-ledger reconciliation run 34'. Sequel of run 33 (TASK-P22-148, Muse TP1, PR #2971 merged) and of M2's run-34 filing (TASK-P22-176, PR #2997 merged 2026-12-02).
- **Claim:** hub #2776 comment 7336235684, created 2026-12-02T05:43:56Z (11:13:56 IST).
- **Branch:** `muse4/task-p22-153-stratex-fill-ledger-run34` (created from live main 42377235). No board hunk in this PR — the P22-153 record is CLAIMED muse_4 on live main; the flip rides the coordinator's board PR (live practice per WATCH456 §7; work PRs are evidence-only).
- **Numbering conflict (stated, not resolved):** run 34 has THREE task IDs on the board — P22-153 (M4's, THIS task), P22-176 (M2's, MERGED via PR #2997), P22-119 (CLAIMED muse_002, unfiled). The board P22-153 evidence says "M4 queue-next stands". This filing is M4's run-34 record; a coordinator ruling on the numbering conflict is owed.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`~/.ssh/Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe time this leg: 05:46:40 UTC (11:16:40 IST); closing sha re-check 05:48:33 UTC; scorecard capture 05:51:40 UTC. Bridge transport did not flap this leg; the probe landed on the first attempt. One wrinkle on my side: the fetch script's daily-file chunk loop stopped at line 985 — the file has 986 lines; `wc -l` reported 985 because the final `}` has no trailing newline (the same trap the run-32 record warns about). The missing final line was fetched explicitly (`sed -n '986p'`); the completed file is 25,484 bytes = the server size, parses cleanly, sha `d4b7ca4e…`. No figure rests on a failed call. Oracle Server 1 answered throughout.

**NOT RECONCILED at the scorecard — no new fills since M2's run-34 leg, ledger byte-identical to runs 30/31/32/33/M2-34 (87 rows, sha `d53bd540…`, net +85.2268); the daily file is a NEW run (05:16:00Z, replacing M2's 01:00:03Z run) and reads RECONCILED, residual −0.0341; scorecard DISCREPANCY now +53.1653 (from +61.4953), cross-check still does not close (residual +6.09 on the snapshot-instant term).** The ledger is byte-identical to M2's filed 87-row ledger — the raw file was fetched in full this leg and the sha recomputed locally: exact match. No new fills since the 12:52:48 UTC SOL close (~17 h). A new open position landed since M2's leg: SOLUSDT SHORT 3.8 @ 72.45, order 4254304530, opened 04:00:23 UTC — position tag + telegram trade_executed send, but NO ledger row yet; open count 29 → 30. **Open finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY, now **+53.1653** (from +61.4953) — the −8.33 move is exactly the equity fall, the ledger unmoved, and `unrealized_now` is still null. No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28/31/32/33/M2-34).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32/33/M2-34, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07.823696Z — the Dec 2 cap reset (+4 since run 33's 4019); **unchanged since M2's leg**; no new trial this leg |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records**, unchanged |
| `lessons.jsonl` | **44 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-02T05:46:32.840579Z, scan 4229, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30** (was 29), unrealised **+42.84084919**, equity 10,455.49, balance 10,412.65, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (capabilities all ok; engine healthy, evaluation 22.8 s old at check, demo env warning; open 30, unrealised 42.84; dashboard online; Oracle DB connected) |
| Load at probe time | 0.77 / 0.61 / 0.56 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — byte-identical to runs 30/31/32/33/M2-34.** The raw file (42,210 bytes) was fetched to this machine in full this leg and the sha recomputed locally: exact match. Last row is still the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, lane FORWARD_TEST). **No new fills in the ~17 h since that close.** A closing sha re-check at 05:48:33 UTC returns the same `d53bd540…` — no movement during this leg either.

- **Ledger sums (all 87 rows, recomputed first-hand from the fetched file):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — all identical to runs 30–33/M2-34.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized 0.0** — the daily has rolled to the new day (Dec 2) from run 32's −20.67079199; `updated_at` 1796169623.27 (= the day rollover) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1012 rows (was 1009 — 3 new hourly rows); the 05:15:04.119533Z row reads total_equity **4943.38** (binance_futures 4943.38), realized 25.00889579, daily realized 0.0 ✓. Previous hourly rows: 01:13:38Z 4951.55; 02:14:05Z 4951.71; 03:14:12Z 4951.28; 04:14:38Z 4943.44.
- **NEW open position:** `position_tags.jsonl` now 180 rows (was 179) — new tag 2026-12-02T04:00:23.690522Z, SOLUSDT **SHORT 3.8 @ 72.45302631579**, order `4254304530`. `telegram_sends.jsonl` now 27 rows (was 26) — new `trade_executed` send at 04:00:24Z (message 16982), the SOL open. **No ledger row for this position yet** — the ledger is unmoved; the daily file lists its venue fill among the unmatched zero-realized fills (§2). Open count 29 → 30.
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda −0.0478) — recomputed first-hand from the fetched file, matches the scorecard exactly (§3).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — NEW RUN this leg)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** The file is a **NEW run — run_at 2026-12-02T05:16:00.547751Z** (mtime 1796188604, 25,484 bytes) — replacing the 01:00:03Z run M2 read (24,911 bytes). The reconciliation timer's last run was 01:00:03Z, so this 05:16 run was not the scheduled daily timer run. It covers the 87-row ledger. The full file was fetched and its figures verified first-hand this leg. (The Dec 1 file, run_at 2026-12-01T15:51:54Z, 24,981 bytes, is unchanged on the server.)
- **Matching (87-row ledger):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY 3 / BOTH 1 — identical to M2's 01:00 run.
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 4, was 3** — the new SOLUSDT 4254304530 SELL 3.8 (2 fills, commission 0.1101, realized 0.0) joins the 3 carried ones: ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG). All four are venue fills with no ledger row — verified: none of the four order_ids appears in the 87-row ledger.
- **Footnote (immaterial):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 and off the window identity's own −109.7853 — a rounding slip inside the file; the residual is unchanged at −0.0341.
- **Venue account at the daily run (05:16:00Z):** wallet 10,413.91802854, margin 10,455.96427437, unrealized +42.04624583; open positions 30, unrealized +42.0713; errors [].

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +53.17, cross-check still does not close

- `forward_scorecard.json` (generated **05:42:20.955206Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4943.38** (latest snapshot @ 05:15:04Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +53.1653 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00).
- **Movement since the 02:25 generation:** unexplained +61.4953 → **+53.1653** (−8.33). The fall decomposes exactly: the ledger did not move, so expected equity is unchanged; current equity fell 4951.71 → 4943.38 (−8.33) — the whole −8.33 is the equity fall.
- **First-hand cross-check — does NOT close this leg:** the three disclosed terms using the snapshot-instant unrealised — the daily run's venue-account read (+42.04624583 @ 05:16:00Z, 56 s after the scorecard's 05:15:04Z snapshot instant, the closest capture to the embedded equity) — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +42.0462 = +59.2580 vs unexplained +53.1653, residual **+6.0927**, outside the 5.00 tolerance. Using the generation-instant heartbeat reading (+42.8408 @ 05:46:32Z, ~4 min after the 05:42:20Z generation) gives residual +6.89; the later heartbeat (+44.6879 @ 05:51:40Z) gives +8.73 — the unrealised was rising through the leg, so the residual is term-instant-sensitive, but no available term closes it. Compare M2's leg: the tightest term closed at +4.62 (02:25 gen); this leg the tightest available term is +6.09. The +53.17 remains unattributed from the scorecard alone. `unrealized_now` is still **null** in the scorecard.
- Carried: the run-35 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, keep capturing the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- No new trial (counter 4023, unchanged since M2's leg; Dec 2 cap reset, 4 trials ran at 00:11:07Z). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.
- New open position this leg: SOLUSDT SHORT 3.8 @ 72.45 (order 4254304530, opened 04:00:23Z) — open count 29 → 30; no ledger row yet.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived from the fetched raw file, 0 mismatches except the flagged scorecard discrepancy (now +53.17, cross-check outside tolerance) and the §2 0.0001 rounding footnote.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 4
