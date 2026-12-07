# TASK-P22-102 — Stratex forward-window fill-ledger reconciliation run 29 — RE-PROOF

- **Assignment:** WATCH737 §2 (hub #4051 comment 7468044350) — Muse TP1 advances to HEAD TASK-P22-102 on the TASK-P22-114 re-proof merge (#4093); q2 TASK-P22-201, q3 TASK-P22-208.
- **Claim:** hub #4051 comment 7468206644, 2026-12-07 ~06:13 IST. Claim verified first-hand on live main `a921dde3` (board #200): P22-102 MERGED/muse_10/PR #2940; repo pool AVAILABLE (record-level DRAFT / claimable false — same pattern as the P22-114 and P17-01 claims). No prior re-proof file, branch, or open PR.
- **Branch:** `musetp1/task-p22-102-reproof` (from main `a921dde3`).
- **Original record:** PR #2940 MERGED `1181892b` (Muse 10, Dec 1–2) — 87 rows, sha `d53bd540…`, net +85.2268; daily file RECONCILED, residual −0.0341; scorecard DISCREPANCY +36.05, cross-check did NOT close (+9.75).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly on Stratex-Server (server 4, 13.211.78.20). Probe times this leg: 00:44:40–00:49:37 UTC (06:14:40–06:19:37 IST). Bridge transport held (6 `run_shell` calls, all succeeded first try, no retries). Oracle Server 1 + Server 2 ONLINE (get_system_info 200).
- **Probes:** `docs/collaboration/TASK-P22-102-REPROOF-PROBE.py` (ledger recompute + state), `-PROBE2.py` (byte-level first-87, backup diff, daily file, scorecard slices, daemon, closing), `-PROBE3.py` (scorecard reconciliation, heartbeat now, closing), `-PROBE4.py` (scorecard reconciliation block, breaker, alerts), `-PROBE5.py` (telegram sends, equity tail, final sha), `-PROBE6.py` (full shas). Receipt on Stratex-Server `/tmp/p22102_receipt.json` (235,183 B).

**VERDICT — run-29 ledger content VERIFIED intact; RECONCILED: NO.** The filed first-87 ledger content is verified intact against the live ledger (parsed diff 0 vs the Dec-3 backup whose first-87 sha IS the filed `d53bd540…`; first-121 sha exactly P22-114's filed `3af9c1118f17`). But the live reconciliation state has moved on: the fresh daily reconciliation file (Dec 7, run Dec 6 22:30:30Z — same file as P22-114) reads **DISCREPANCY, residual −60.6672 vs tolerance 10.67** (run 29: RECONCILED −0.0341); the forward scorecard (generated 00:42:45Z, fresh this leg) reads **DISCREPANCY +281.5039 vs tolerance 5.00** (run 29: +36.05; P22-114: +287.51); the scorecard cross-check does **NOT** close on any available unrealised reading this leg (residuals −68.97 to −69.62 with unrealised, +11.37 without). The acceptance — "fill/close ledger reconciled against venue positions/history" — is **NOT met this leg**. The discrepancy is the same −60.6672 figure WATCH734 §1 already recorded for #4080, with backfill riding TASK-P22-932; this re-proof independently re-derives it and carries it to the coordinator. No code or service change in this file; no daemon state changed by this leg.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **276918**, NRestarts 1, `ActiveEnterTimestamp` Thu 2026-12-03 10:42:35 UTC — **RESTARTED since run 29** (was pid 175355, start Dec 1 06:08:50 UTC, 0 restarts); unchanged since P22-114 |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4041**, seed 3979 — **+22 trials since run 29** (4019); +2 since P22-114 (4039) |
| `experiments.jsonl` / `lessons.jsonl` | **249 rows / 62 rows** (run 29: 160/40; P22-114: 241/60) |
| Heartbeat, opening (`state/daemon_heartbeat.json`) | **RUNNING**, pid 276918, 2026-12-07T00:44:33Z, scan 13027, 15 s interval, last cycle 2,340 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+80.9892** (heartbeat now, 00:46:43Z: scan 13032, open 29, unrealised +80.9892), equity 10,667.99, realized 143.1497, `binance_connected: true`, `measurement_alerts: [fill_ledger_reconciliation_discrepancy, fill_ledger_reconciliation_reset]` |
| Gateway health | direct `127.0.0.1:8003/health` **200** in 3.90 s |
| Load at probe time | 0.46 / 0.47 / 0.53 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger moved: 87 → 122 rows

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **122 rows, sha256 `e3b21c385b879a27043c2425529e56b73268f08bf83203c991a7fd185864cfde`** (run 29: 87 rows, `d53bd540…`).

- **Ledger sums (all 122 rows, recomputed first-hand):** net **+192.9582**, gross +208.1298, fees 15.1716; gross − fees = 192.9582 ✓. Lanes: 75 FORWARD_TEST / 45 unlabelled / 2 SMOKE_TEST; venues: binance 120 / oanda 2; 33 symbols; **104 rows carry no `order_id`** (was 76 at run 29; 103 at P22-114) — traceability gap widened.
- **First-87 content check — IDENTICAL to run 29:** net **+85.2268**, gross +98.4657, fees +13.2389 — exactly run 29's figures; row 87 is still the 2026-12-01T12:52:48Z SOLUSDT SHORT close (net **−10.415118**) ✓; row 1 identical. Bytes differ (first-87 sha `8b85b6c73e7782eab52029f571b912c5ca19838c3af92079376680f5545a95c1` vs filed `d53bd540…`): the file was **rewritten Dec 3** (backup `fill_ledger.jsonl.bak-20261203T141224Z`, 96 rows, sha `3e74af61d99337e5958745b7405b7889b6dc5204b64687f090b4a61d0cb613c9`), reformatting separators and backfilling 5 zero rows — see below. **Independent proof this leg:** the backup's first-87 sha is `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — the filed value, full match — and parsed row-by-row diff live-first87 vs backup-first87 = **0 rows**. First-121 sha `3af9c1118f171d0d7fa347586dc974770bbc885d09e0d38d86e47adb29ffb542` — exactly P22-114's filed full-file sha.
- **Dec-3 rewrite — 5 rows backfilled, exactly accounted:** comparing the backup against the current first 96 rows, exactly **5 rows changed** (90, 91, 93, 94, 95) — all were zero-PnL placeholders in the backup (gross 0.0, fees 0.0, net 0.0, no order_id) and now carry real venue data: row 90 XLMUSDT +31.3300 (order 747977065), row 91 ETHUSDT −10.5333 (order 16886751903), row 93 ALGOUSDT −10.3979 (order 434923700), row 94 BTCUSDT −10.7744 (order 28706289859), row 95 VETUSDT −9.9725 (order 463431835). Delta sum −10.3481; backup net 84.2908 + (−10.3481) = **73.9427 = current first-96 net ✓ exact**. The rewrite is a correction (zero rows filled from the venue), not corruption; all other rows 1–96 are content-identical.
- **New rows 88–122: 35 rows, net +107.7314** (85.2268 + 107.7314 = 192.9582 ✓). Last row is the **2026-12-07T00:31:20Z ATOMUSDT SHORT close** (116.86 @ 0.953 → 1.046, gross −10.86798, fees 0.048894, net **−10.9169**, `strategy_donchian_turtle_n20_b26_4h`, FORWARD_TEST, no order_id) — it landed 00:31:20Z, between P22-114's leg and mine. Largest winners: BTCUSDT SHORT +60.4323 (row 108), XLMUSDT SHORT +31.3300 (row 90), LTCUSDT SHORT +30.7295 (row 104); the loss cluster sits at ≈ −10.4 to −10.92 (SL/TP stops). **8 zero-net rows** (97, 102, 107, 111, 113, 114, 115, 117 — net 0.0000). The 2 SMOKE_TEST rows are WIFUSDT LONGs (rows 96, 101; −0.0285/−0.0328; `smoke-test-p0-deploy`).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **143.1497368**, **daily_realized −10.91687421** (Dec 7), daily_start_equity 10672.01277074; `updated_at` 1796603480.9877646 (= the ATOM fill's exit instant) ✓; heartbeat realized_pnl 143.1497368 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1,163 rows (was 1,002 at run 29; 1,161 at P22-114); the last row (00:31:21Z, trigger `fill`) reads total_equity **5279.45** (binance_futures 5279.45) — the snapshot the scorecard used.
- **No new open position since the 16:00Z tag:** `position_tags.jsonl` 215 rows; tail is the 16:00:16.189975Z tag — MANAUSDT **LONG** (`strategy_ha_trend_one_candle_4h`, `demo-fapi.binance.com`). `telegram_sends.jsonl` 86 rows (messages 16973–17070); tail is the `position_closed` send at 00:31:22Z (message 17070, the row-122 close); 17069 is the `daily_summary` at 00:00:06Z. Note: the file is a rolling window, not append-only (87 rows at P22-114 → 86 now while message_id advanced 17068 → 17070).
- **Forward window:** 113 rows, window net **−2.1017** (binance 111 rows −2.0539, fees 5.4451; oanda 2 rows −0.0478). Window-definition check: the first-87 prefix gives **78 rows / −109.8331 — exactly run 29** — so the exit_time ≥ 1794722389 window definition is confirmed and the window arithmetic reproduces.
- **Closing re-check:** ledger sha unchanged `e3b21c385b87`, 122 rows — no movement during this leg (00:44:40 → 00:49:37 UTC).

## §2 — Venue reconciliation (daily file — reads DISCREPANCY, same file as P22-114)

- **Status: DISCREPANCY, residual −60.6672 vs tolerance 10.67.** The file is the **Dec 7 run** (`state/reconciliation/daily_2026-12-07.json`, TASK-STR-044), run **2026-12-06T22:30:30Z** — the same file P22-114 read; no newer daily has landed, and it was generated against the 121-row ledger, so row 122 postdates it. Errors: [].
- **Matching (121-row ledger):** 119 rows matched; classes NO_MATCH 91 / EXIT_ONLY 8 / BOTH 19 / ENTRY_ONLY 1; matched exit realized 39.4058 vs matched ledger net 37.5452 (diff +1.8606), **no diffs over 0.5**.
- **Window identity (121-row ledger):** venue realized **223.723** vs expected **284.3902** (ledger window net 8.863 + missing closes 252.9192 + aged-out carry 17.2118 + ledger window fees 5.3962 = 284.3902 ✓), residual **−60.6672** ✗.
- **Venue-vs-ledger gap (daily file's own gaps):** G1 — **11 venue closes have no ledger row (+252.92 USDT realized)**: BTCUSDT +60.63, ALGOUSDT +39.57, XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66, and 6 more; G1-carry — **35 aged-out missing closes (+17.21)**, all income-confirmed; G-recon — residual −60.67 exceeds tolerance 10.67 (venue realized 223.72 vs expected 284.39); G-trace — 103/121 ledger rows carry no `order_id` (stale count — now 104/122).
- **Forward window (daily file):** 112 fills, ledger net 8.8152; **158 closes on venue**, venue true net 278.9462.
- **Unmatched zero-realized fills: 20** (entry legs, expected zero realized).
- **Resets:** 6 faucet resets detected Nov 19 (USDT +0.01 / +5000.00 ×3); **new resets: none** this run.
- **Venue account (daily file):** wallet 10,593.59, margin 10,674.10, **unrealised +80.5029**, available 9,934.96. Open positions: **30, unrealised +80.3391**.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +281.50, cross-check does NOT close

- `forward_scorecard.json` (generated **2026-12-07T00:42:45Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **5279.45** (latest snapshot @ 00:31:21Z), ledger window net −2.0539 over 111 fills, expected equity 4997.9461, **unexplained +281.5039 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0.
- **Movement since run 29:** unexplained **+36.0453 → +281.5039** — the ledger window net moved −109.7853 → −2.0539 (+107.73 of new fills), current equity moved 4940.66 → 5279.45, and the missing-closes term grew (1 LTC close −9.41 → 11 closes +252.92). **Since P22-114 (+287.507 → +281.5039, −6.0031):** current equity −16.92 (5296.37 → 5279.45) and ledger window net −10.9169 (row 122); −16.92 − (−10.9169) = −6.0031 ✓ exact.
- **First-hand cross-check — DOES NOT CLOSE this leg (run 29 did not close at +9.75; P22-114 did not close, −55.74 to −63.13):** the three disclosed terms using every available unrealised reading around the 00:42:45Z generation (`unrealized_now` is still **null** in the scorecard):
  - Heartbeat **+80.9892 @ 00:46:43Z** (4 min after): 17.2118 + 252.9192 + 80.9892 = 351.1202 vs unexplained 281.5039, residual **−69.6163** — outside tolerance.
  - Daily file venue unrealised **+80.5029 @ 22:30:30Z**: sum 350.6339, residual **−69.1300** — outside tolerance.
  - Daily file open-positions unrealised **+80.3391**: sum 350.4701, residual **−68.9662** — outside tolerance.
  - Omitting unrealised entirely: sum 270.1310, residual **+11.3729** — outside tolerance.
  - The residuals (−68.97 to −69.62 with unrealised) are the same order as the daily identity residual (−60.67): **one underlying ~60–70 USDT shortfall, not two separate gaps**. The venue realized (223.72) is ~60 less than the ledger-implied expectation (284.39) even after adding every missing close and the aged-out carry — the 11 "missing" closes do not fully explain the identity, and the scorecard cannot be closed from its own terms. Root cause is coordinator-side: backfill rides TASK-P22-932 (WATCH734 §1). Carried (same ask as run 29): the scorecard generator should record `unrealized_now` when it runs, so the identity closes from the scorecard alone.
- **Measurement alerts ACTIVE** (`forward_scorecard.json` `active_measurement_alerts`): `fill_ledger_reconciliation_discrepancy` active since 2026-11-28T01:00:48Z, count 14, last rejected Dec 6 residual −60.6672; `fill_ledger_reconciliation_reset` active since 2026-12-03T12:44:55Z, count 5, 6 faucet resets. (The heartbeat still lists both.)
- Carried, not re-probed here: the FU-A union-cycle question (Dec-5 00:00Z union cycle fired 2 more TRADED, still zero union ledger rows; exit leg NOT YET PROVEN) — separate mechanism from the fill ledger; the daily reconciliation file above is the authoritative reconciliation for this task.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 113 rows; window net −2.1017 (binance −2.0539, oanda −0.0478).
- 22 new trials since run 29 (counter 4019 → 4041); 2 since P22-114. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips by this leg; one daemon restart Dec 3 (not by this leg); no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic, window arithmetic, identity arithmetic and all cross-checks independently re-derived, 0 mismatches in my recomputes; the DISCREPANCY is the system's state, reported as the finding (acceptance not met).
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; acceptance not met (discrepancy open); production verification via coordinator live probes.

— Muse TP1
