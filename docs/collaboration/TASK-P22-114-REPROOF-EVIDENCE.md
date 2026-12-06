# TASK-P22-114 — Stratex forward-window fill-ledger reconciliation run 30 — RE-PROOF

- **Assignment:** WATCH734 §4 (hub #4051 comment 7467083785) — Muse TP1 advances to HEAD TASK-P22-114 on the TASK-P19-06 re-proof merge (#4078); q2 TASK-P22-102, q3 TASK-P22-201.
- **Claim:** hub #4051 comment 7467303200, 2026-12-07 ~05:20 IST. Claim verified first-hand on live main `67a514f78` (board #198): P22-114 MERGED/muse_4/PR #2906; repo pool AVAILABLE/claimable (pass 3). No prior re-proof file, branch, or open PR.
- **Branch:** `musetp1/task-p22-114-reproof` (from main `67a514f78`).
- **Original record:** PR #2906 MERGED `1d12668694` (Muse 4, Dec 1) — 87 rows, sha `d53bd540…`, net +85.2268; daily file RECONCILED, residual −0.0341; scorecard DISCREPANCY +50.45, cross-check closed (+0.14).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly on Stratex-Server (server 4, 13.211.78.20). Probe times this leg: 23:47:14–23:50:16 UTC (05:17:14–05:20:16 IST). Bridge transport held (no retries). Oracle Server 1 + Server 2 ONLINE (get_system_info 200).
- **Probes:** `docs/collaboration/TASK-P22-114-REPROOF-PROBE.py` (ledger recompute + state), `-PROBE2.py` (new rows, Dec-3 backup, daily file, scorecard), `-PROBE3.py` (daily verdict fields, scorecard unexplained, alerts, backup diff), `-PROBE4.py` (diff summary, daily sections, closing state). Receipts on Stratex-Server `/tmp/p22114_receipt.json` (364,317 B), `/tmp/p22114_p3.txt`, `/tmp/p22114_p4.txt`.

**VERDICT — RECONCILED: NO. DISCREPANCY stands, and it grew.** The ledger moved (121 rows, +34 fills, net +203.8751); the fresh daily reconciliation file (Dec 7, run Dec 6 22:30:30Z) reads **DISCREPANCY, residual −60.6672 vs tolerance 10.67** (run 30: RECONCILED −0.0341); the forward scorecard reads **DISCREPANCY +287.507 vs tolerance 5.00** (run 30: +50.45); the scorecard cross-check does **NOT** close on any available unrealised reading this leg (residuals −55.74 to −63.13; run 30 closed at +0.14). The acceptance — "fill/close ledger reconciled against venue positions/history" — is **NOT met this leg**. The discrepancy is the same −60.6672 figure WATCH734 §1 already recorded for #4080, with backfill riding TASK-P22-932; this re-proof independently re-derives it and carries it to the coordinator. No code or service change in this file; no daemon state changed by this leg.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **276918**, NRestarts 1, `ActiveEnterTimestamp` Thu 2026-12-03 10:42:35 UTC — **RESTARTED since run 30** (was pid 175355, start Dec 1 06:08:50 UTC, 0 restarts) |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4039**, seed 3979, updated 2026-12-06T01:18:18Z — **+20 trials since run 30** (4019) |
| `experiments.jsonl` / `lessons.jsonl` | **241 rows / 60 rows**, now under `self_experiments_data/` (was `state/`, 160/40 at run 30) — 60 trials × 4 records = 240 + 1; lessons 1 per trial |
| Heartbeat, opening (`state/daemon_heartbeat.json`) | **RUNNING**, pid 276918, 2026-12-06T23:47:27Z, scan 12878, 15 s interval, last cycle 2,340 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised **+76.5632**, equity 10,672.70, balance 10,596.13, realized 154.0666, `binance_connected: true`, `measurement_alerts: [fill_ledger_reconciliation_discrepancy, fill_ledger_reconciliation_reset]` (was `[]` at run 30) |
| Heartbeat, closing (23:50:03Z) | scan 12884, unrealised **+73.1123**, equity 10,670.48, realized 154.0666 (unchanged), open 30 |
| Gateway health | direct `127.0.0.1:8003/health` **200** |
| Load at probe time | 0.55 / 0.60 / 0.60 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger moved: 87 → 121 rows

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **121 rows, sha256 `3af9c1118f171d0d7fa347586dc974770bbc885d09e0d38d86e47adb29ffb542`** (run 30: 87 rows, `d53bd540…`).

- **Ledger sums (all 121 rows, recomputed first-hand):** net **+203.8751**, gross +218.9978, fees 15.1227; gross − fees = 203.8751 ✓. Lanes: 74 FORWARD_TEST / 45 unlabelled / **2 SMOKE_TEST (new lane)**; venues: binance 119 / oanda 2; 33 symbols; **103 rows carry no `order_id`** (was 76) — traceability gap widened.
- **First-87 content check — IDENTICAL to run 30:** net **+85.2268**, gross +98.4657, fees +13.2389 — exactly run 30's figures; row 87 is still the 2026-12-01T12:52:48Z SOLUSDT SHORT close (net **−10.415118**) ✓; row 1 identical. Bytes differ (first-87 sha `8b85b6c73e77` vs run-30 `d53bd540…`): the file was **rewritten Dec 3** (backup `fill_ledger.jsonl.bak-20261203T141224Z`, 96 rows, sha `3e74af61d993`), reformatting separators and backfilling 5 zero rows — see below.
- **Dec-3 rewrite — 5 rows backfilled, exactly accounted:** comparing the backup against the current first 96 rows, exactly **5 rows changed** (90, 91, 93, 94, 95) — all were zero-PnL placeholders in the backup (gross 0.0, fees 0.0, net 0.0, no order_id) and now carry real venue data: row 90 XLMUSDT +31.3300 (order 747977065), row 91 ETHUSDT −10.5333 (order 16886751903), row 93 ALGOUSDT −10.3979 (order 434923700), row 94 BTCUSDT −10.7744 (order 28706289859), row 95 VETUSDT −9.9725 (order 463431835). Delta sum −10.3481; backup net 84.2908 + (−10.3481) = **73.9427 = current first-96 net ✓ exact**. The rewrite is a correction (zero rows filled from the venue), not corruption; all other rows 1–96 are content-identical.
- **New rows 88–121: 34 rows, net +118.6483** (85.2268 + 118.6483 = 203.8751 ✓). Last row is the **2026-12-06T12:29:10Z MANAUSDT SHORT close** (2,651 @ 0.04612 → 0.05019, net **−10.8428**, `SL_TP_BROKER`, FORWARD_TEST). Largest winners: BTCUSDT SHORT +60.4323 (row 108), XLMUSDT SHORT +31.3300 (row 90), LTCUSDT SHORT +30.7295 (row 104); the loss cluster sits at ≈ −10.4 to −10.86 (SL/TP stops). **8 zero-net rows** (97, 102, 107, 111, 113, 114, 115, 117 — net 0.0000). The 2 SMOKE_TEST rows are WIFUSDT LONGs (rows 96, 101; −0.0285/−0.0328; `smoke-test-p0-deploy`).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **154.06661101**, **daily_realized −21.68471274** (Dec 6), daily_start_equity 10,751.2712274; `updated_at` 1796560150.003 (= the MANA fill's exit instant) ✓; heartbeat realized_pnl 154.06661101 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1,161 rows (was 999); the 23:04:22Z row (trigger `hourly`) reads total_equity **5296.37** (binance_futures 5296.37).
- **No new open position since the 16:00Z tag:** `position_tags.jsonl` 215 rows; tail is the 16:00:16.189975Z tag — MANAUSDT **LONG** (`strategy_ha_trend_one_candle_4h`, `demo-fapi.binance.com`). `telegram_sends.jsonl` 87 rows; tail is the `trade_executed` send at 16:00:17Z (message 17068).
- **Forward window:** 112 rows, window net **+8.8152** (binance 110 rows +8.8630, fees 5.3962; oanda 2 rows −0.0478). Window-definition check: the first-87 prefix gives **78 rows / −109.8331 — exactly run 30** — so the exit_time ≥ 1794722389 window definition is confirmed and the window arithmetic reproduces.
- **Closing re-check:** ledger sha unchanged `3af9c1118f17`, 121 rows — no movement during this leg (23:47 → 23:50 UTC).

## §2 — Venue reconciliation (FRESH daily file — reads DISCREPANCY)

- **Status: DISCREPANCY, residual −60.6672 vs tolerance 10.67.** The file is the **Dec 7 run** (`state/reconciliation/daily_2026-12-07.json`, TASK-STR-044), run **2026-12-06T22:30:30Z** — fresh this leg (run 30's file read RECONCILED −0.0341). Errors: [].
- **Matching (121-row ledger):** 119 rows matched; classes NO_MATCH 91 / EXIT_ONLY 8 / BOTH 19 / ENTRY_ONLY 1; matched exit realized 39.4058 vs matched ledger net 37.5452 (diff +1.8606), **no diffs over 0.5**.
- **Window identity (121-row ledger):** venue realized **223.723** vs expected **284.3902** (ledger window net 8.863 + missing closes 252.9192 + aged-out carry 17.2118 + ledger window fees 5.3962 = 284.3902 ✓), residual **−60.6672** ✗.
- **Venue-vs-ledger gap (daily file's own gaps):** G1 — **11 venue closes have no ledger row (+252.92 USDT realized)**: ALGOUSDT +39.57 (order 435073458), TRXUSDT +19.73, ATOMUSDT +20.63 (order 651054167), XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66, BTCUSDT +60.63, VETUSDT −10.18, and 3 more; G1-carry — **35 aged-out missing closes (+17.21)**, all income-confirmed, aged-out unconfirmed 0; G-recon — residual −60.67 exceeds tolerance 10.67 (venue realized 223.72 vs expected 284.39); G-trace — 103/121 ledger rows carry no `order_id`.
- **Forward window (daily file):** 112 fills, ledger net 8.8152; **158 closes on venue**, venue true net 278.9462.
- **Unmatched zero-realized fills: 20** (entry legs, expected zero realized).
- **Resets:** 6 faucet resets detected Nov 19 (USDT +0.01 / +5000.00 ×3); **new resets: none** this run. Income since reset: COMMISSION −14.7615, FUNDING_FEE −0.0164, TRANSFER +15,000.03, REALIZED_PNL +223.723.
- **Venue account (daily file):** wallet 10,593.59, margin 10,674.10, **unrealised +80.5029**, available 9,934.96. Open positions: **30, unrealised +80.3391**.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +287.51, cross-check does NOT close

- `forward_scorecard.json` (generated **2026-12-06T23:42:12Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **5296.37** (latest snapshot @ 23:04:22Z), ledger window net 8.863 over 110 fills, expected equity 5008.863, **unexplained +287.507 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0.
- **Movement since run 30:** unexplained **+50.4453 → +287.507** — the ledger window net moved −109.7853 → +8.863 (+118.65 of new fills), current equity moved 4940.66 → 5296.37, and the missing-closes term grew (1 LTC close −9.41 → 11 closes +252.92).
- **First-hand cross-check — DOES NOT CLOSE this leg (run 30 closed at +0.14):** the three disclosed terms using every available unrealised reading around the 23:42:12Z generation (`unrealized_now` is still **null** in the scorecard):
  - Daily file venue unrealised **+80.5029 @ 22:30:30Z**: 17.2118 + 252.9192 + 80.5029 = 350.6339 vs unexplained 287.507, residual **−63.1269** — outside tolerance.
  - Heartbeat **+76.5632 @ 23:47:27Z** (5 min after): sum 346.6942, residual **−59.1872** — outside tolerance.
  - Heartbeat **+73.1123 @ 23:50:03Z** (8 min after): sum 343.2433, residual **−55.7363** — outside tolerance.
  - Daily file open-positions unrealised **+80.3391**: sum 350.4701, residual **−62.9631** — outside tolerance.
  - The residuals (−55.74 to −63.13) are the same order as the daily identity residual (−60.67): **one underlying ~60 USDT shortfall, not two separate gaps**. The venue realized (223.72) is ~60 less than the ledger-implied expectation (284.39) even after adding every missing close and the aged-out carry — the 11 "missing" closes do not fully explain the identity, and the scorecard cannot be closed from its own terms. Root cause is coordinator-side: backfill rides TASK-P22-932 (WATCH734 §1). Carried (same ask as run 30): the scorecard generator should record `unrealized_now` when it runs, so the identity closes from the scorecard alone.
- **Measurement alerts ACTIVE** (`measurement_alerts.json` + scorecard `active_measurement_alerts`): `fill_ledger_reconciliation_discrepancy` active since 2026-11-28T01:00:48Z, count 14, last rejected Dec 6 residual −60.6672; `fill_ledger_reconciliation_reset` active since 2026-12-03T12:44:55Z, count 5, 6 faucet resets. (The heartbeat still lists both; the older `unrecorded_close` / `venue_unhealthy` / `untracked_position` alerts are inactive.)
- Carried, not re-probed here: the FU-A union-cycle question (Dec-5 00:00Z union cycle fired 2 more TRADED, still zero union ledger rows; exit leg NOT YET PROVEN) — separate mechanism from the fill ledger; the daily reconciliation file above is the authoritative reconciliation for this task.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 112 rows; window net +8.8152 (binance +8.8630, oanda −0.0478).
- 20 new trials since run 30 (counter 4019 → 4039); next trial earliest Dec 7 00:00 UTC by the Dec-2 cadence. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips by this leg; one daemon restart Dec 3 (not by this leg); no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic, window arithmetic, identity arithmetic and all cross-checks independently re-derived, 0 mismatches in my recomputes; the DISCREPANCY is the system's state, reported as the finding (acceptance not met).
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; acceptance not met (discrepancy open); production verification via coordinator live probes.

— Muse TP1
