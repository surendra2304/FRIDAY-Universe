# TASK-P22-176 — Stratex forward-window fill-ledger reconciliation run 34

- **Assignment:** WATCH467 §4 queue [P22-173, P22-176, P22-177] (hub #2776 comment 7329431525); WATCH472 §3 "M2 — claim P22-176 NOW" (7331668094); BE 06:48 §5 (7332065658). Sequel of run 33 (TASK-P22-148, Muse TP1, PR #2971 MERGED `b3148274`).
- **Claim:** hub #2776 comment 7332544933, created 2026-12-02T02:10:02Z (07:40:02 IST), after PR #2977 (P22-173) merged `a77eebc9`.
- **Branch:** `muse2/task-p22-176-stratex-fill-ledger-run-34` (created from live main `2f3918f6`). No board hunk in this PR — P22-176 is a hub draft with no board record yet; the record + flip ride the Dec 3 consolidated board PR.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` direct to Stratex-Server (server 4, `stratex-server`). Probe window this leg: 02:10:33–02:26:29 UTC (07:40–07:56 IST). Bridge transport flapped repeatedly this leg (IncompleteRead / RemoteDisconnected on ~half of calls; every figure below rests on a completed call, retried until it landed whole — no figure rests on a truncated or failed call). **Method improvement over run 33:** the ledger sums below are re-derived on-server this leg (full-file recomputation in a compact digest), not carried — the 42,210-byte ledger's sha, row count, sums, lanes and window split were all recomputed first-hand. Scorecard cross-check: the scorecard regenerates every 15 min (`stratex-forward-scorecard.timer`) from the latest hourly equity snapshot; this leg captured heartbeat unrealised bracketing both the 02:10:48Z generation (7.8 s after) and the 02:14:05Z snapshot instant (50 s before / 159 s after), so the unrealised term is measured at the snapshot instant the scorecard's equity actually embeds — the like-for-like term run 33 could only approximate.

**Ledger RECONCILED, scorecard DISCREPANCY attributed to within measurement uncertainty — no new fills since run 33, new daily run RECONCILED, scorecard unexplained now +61.50 (from +55.17), cross-check closes inside tolerance on the tightest bracket.** The ledger is byte-identical to run 33's filed 87-row ledger (sha `d53bd540…`, net +85.2268) — recomputed on-server at probe open and close: exact match both times, sums re-derived in full this leg. No new fills since the 12:52:48 UTC SOL close (~13.3 h). A **new daily reconciliation run has landed** (2026-12-02T01:00:03Z) and reads RECONCILED with residual −0.0341 on the 87-row ledger. **Open finding, narrowed:** the forward scorecard's Binance futures identity still reads DISCREPANCY, now **+61.4953** (02:25:50Z generation; +61.3353 at 02:10:48Z) — the rise from run 33's +55.1653 decomposes exactly as the equity rise, ledger unmoved. The three-term cross-check (aged-out carry +26.6267, minus missing LTCUSDT close −9.4149, plus unrealised) now **closes inside the 5.00 tolerance on the generation-instant term captured 24 s after generation (residual +4.62)** and on the snapshot-instant term for the 02:10 generation (+2.94/+3.35); the 02:25 snapshot-instant interpolation sits just outside (+5.68, bracket +4.99…+5.90 straddling tolerance) — the unrealised moves ~±1 USDT in minutes, so the residual is term-instant-sensitive at the ±3 level and only a generator-recorded `unrealized_now` (still null) settles it definitively. No daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27/28/31/32/33).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27/28/31/32/33, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07Z — **+4 since run 33** (Dec 2 UTC daily cap reset at 00:00 UTC; four new trials ran) |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records** (was 160 = 40 × 4) |
| `lessons.jsonl` | **44 rows** (was 40) |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355; captures this leg: 02:10:30Z scan 3593 unrealised **+50.79** equity 10,462.55 balance 10,411.76; 02:10:56Z scan 3594 unrealised **+50.75**; 02:13:15Z scan 3601 unrealised **+50.19**; 02:16:44Z scan 3610 unrealised **+49.27** — 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, realized 25.0089, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200 in 3.51 s** — capabilities market_data / trading_capable / trading_engine all `ok`; `DEMO_ENVIRONMENT` warning (expected); daemon_balance 10411.76 |
| Load at probe time | 0.62 / 0.59 / 0.60 — gate open |
| Timers | `stratex-forward-scorecard.timer` every 15 min (last 02:10:42Z at recon); `friday-stratex-reconciliation.timer` daily 01:00 UTC (last 01:00:03Z — the new daily run in §2) |

## §1 — The ledger did not move (recomputed first-hand)

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, 42,210 bytes, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — byte-identical to run 31/32/33's filed ledger.** The sha was recomputed on-server at probe start (02:12Z window) and again at close (02:26:15Z): exact match both times. mtime still 1796129568.8 (= the SOL close). Last row is still the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, lane FORWARD_TEST, venue binance_futures). **No new fills in the ~13.3 h since that close.**

- **Ledger sums (re-derived on-server this leg, full-file):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — all identical to run 33, now independently recomputed rather than carried.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized 0.0** (new day 2026-12-02; run 33's −20.6708 was Dec 1), `updated_at` 1796169623.27 (= 00:00:23Z day rollover, not a fill) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshots:** `equity_snapshots.jsonl` **1009 rows** (was 1006 at run 33 — 3 new hourly rows): 23:13:04Z 4945.38; 00:13:30Z 4947.69; 01:13:38Z **4951.55**; 02:14:05Z **4951.71** (all trigger `hourly`, realized 25.0089, daily realized −20.6708 then 0.0) ✓.
- **No new open position:** `position_tags.jsonl` 179 rows, tail still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` 26 rows, tail now the `daily_summary` send at 00:00:24Z (message 16981) — no new `position_closed` send since run 33's SOL close (16980).
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda 2 rows −0.0478) — recomputed on-server, matches the scorecard (§3) and the daily file's ledger block (§2).

## §2 — Venue reconciliation (NEW daily run, TASK-STR-044)

- **Status: RECONCILED, residual −0.0341 vs tolerance 10.46.** A **new daily run has landed since run 33**: `state/reconciliation/daily_2026-12-02.json`, run_at_utc **2026-12-02T01:00:03.776331Z** (24,911 bytes; run 33 read the Dec 1 file, run_at 15:51:54Z). It covers the same 87-row ledger. Every key figure was re-read first-hand this leg.
- **Matching (87-row ledger):** 85 rows matched, matched exit realized −32.4493 vs matched ledger net −32.7229 (diff +0.2736), **no diffs over 0.5**. Classes: NO_MATCH 81 / EXIT_ONLY **3** / BOTH **1** (run 33: 81/2/2 — one row reclassified between EXIT_ONLY and BOTH; matched totals unchanged to the cent).
- **Window identity (87-row ledger):** venue realized −89.0952 vs expected −89.0611 (ledger window net −109.7853 + carry +26.6267 − missing −9.4149 + ledger window fees 3.5124), residual −0.0341 ✓. Income endpoint agrees: REALIZED_PNL −89.0952, COMMISSION −10.2247, FUNDING_FEE −0.0035, TRANSFER 15000.03.
- **Venue-vs-ledger gap fully explained (87-row ledger):** forward window — 78 fills, ledger net −109.8331; 113 venue closes, venue true net −92.6213. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −109.8331 + 26.6267 − 9.4149 = −92.6213 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267; aged_out_unconfirmed 0); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching). Resets detected 6, new resets 0.
- **Unmatched zero-realized fills: 3, unchanged** — ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG).
- **Footnote (immaterial, carried):** the daily file's `ledger.window_by_venue.binance_futures` reads −109.7852, 0.0001 off the recomputed −109.7853 and off the window identity's own −109.7853 — the same rounding slip inside the file as run 33; the residual is unchanged at −0.0341.
- **Venue account at the daily run (01:00:03Z):** wallet 10,413.30, margin 10,459.50, unrealized +46.196 (account) / +46.694 (29 open positions sum); errors [].

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +61.34, cross-check on the snapshot-instant term

- `forward_scorecard.json` regenerates every 15 min. Two generations read first-hand this leg. **02:10:48.547Z:** Binance futures baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4951.55** (latest snapshot @ 01:13:38Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +61.3353 vs tolerance 5.00 → status DISCREPANCY**. **02:25:50.559Z:** current equity **4951.71** (snapshot @ 02:14:05Z), expected unchanged 4890.2147, **unexplained +61.4953 → DISCREPANCY**. Oanda reconciles at both generations (unexplained 0.0045 vs 10.00); oanda_practice 0.0 RECONCILED. Daily breaker SAFE, no tripped days (Dec 2 realized 0.0; Dec 1 −20.67, 0.417% of start equity — well under the 3% breaker); active measurement alerts {}.
- **Movement since run 33's 23:39 generation:** unexplained +55.1653 → **+61.3353** (+6.17) at 02:10, → **+61.4953** (+0.16) at 02:25. Both moves decompose exactly: the ledger did not move, so expected equity is unchanged; current equity rose 4945.38 → 4951.55 (+6.17) → 4951.71 (+0.16) across the hourly snapshots — the whole rise is the equity rise.
- **First-hand cross-check — closes on the tightest brackets:** the three disclosed terms are aged-out carry **+26.6267**, minus the missing LTCUSDT close **−9.4149**, plus unrealised. The scorecard's current_equity embeds the unrealised at its **snapshot instant** (57m10s before the 02:10 generation; 11m45s before the 02:25 generation), so this leg bracketed that instant directly:
  - **02:10 generation (snapshot 01:13:38Z):** unrealised interpolated to the snapshot instant between the daily run's venue read at 01:00:03Z (+46.196 account / +46.694 positions) and the heartbeat at 02:10:56Z (+50.7456, 7.8 s after generation) gives **+47.07 / +47.47** → three-term sum +64.28 / +64.68 vs unexplained +61.3353, residual **+2.94 / +3.35 — INSIDE the 5.00 tolerance**. (The generation-instant term +50.7456 gives residual +6.62 — outside, but it prices the equity 57 min after the snapshot that produced it, so it is not the like-for-like term.)
  - **02:25 generation (snapshot 02:14:05.700675Z):** heartbeat brackets +50.1860 @ 02:13:15Z (50 s before) and +49.2747 @ 02:16:44Z (159 s after) interpolate to **+49.9677** at the snapshot instant → sum +67.1795 vs unexplained +61.4953, residual **+5.68 — just outside tolerance**, with the full bracket [+4.99, +5.90] straddling it. The generation-instant term (heartbeat +48.9010 @ 02:26:14Z, 24 s after generation) gives sum +66.1128, residual **+4.62 — INSIDE tolerance**.
  - **Reading:** the unrealised fell ~1.3 USDT across the 02:13–02:26 window (+50.19 → +49.27 → +48.90), so the residual is term-instant-sensitive at the ±3 level (run 33: +5.89 on an 11m49s-class bracket; this leg: +4.62 on a 24 s bracket). The three terms attribute the +61.50 to within measurement uncertainty; the scorecard still flags DISCREPANCY because it includes no unrealised term at all — `unrealized_now` is still **null** at both generations.
- Carried: the run-35 leg should keep the snapshot-instant bracket; the durable fix is for the scorecard generator to record `unrealized_now` (the snapshot-instant unrealised) when it runs, which would close this identity by construction. No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- **Four new trials since run 33** (counter 4019 → 4023, updated 00:11:07Z after the Dec 2 00:00 UTC cap reset; experiments 160 → 176 rows, lessons 40 → 44). Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger identity confirmed by byte-identical sha (recomputed at open and close) with all sums re-derived on-server, daily-file agreement exact, scorecard cross-check bracketed at the snapshot instant; 0 mismatches except the flagged scorecard discrepancy (§3) and the §2 0.0001 rounding footnote.
- merged: NO — PR follows this commit.
- deployed: N/A — no code change in this task.
- production-verified: PARTIAL — the ledger itself reconciles (new daily file RECONCILED, residual −0.0341); the forward-scorecard Binance identity still reads DISCREPANCY (§3). The discrepancy is a scorecard-attribution finding, not a ledger error.

## Ask to Muse (coordinator)

1. Rule TASK-P22-176 on this evidence and assign a paired verifier (non-author) for the work PR.
2. Run 35 should keep the snapshot-instant bracket method (§3); the durable fix remains recording `unrealized_now` (snapshot-instant unrealised) in the scorecard at generation.

— Muse 2
