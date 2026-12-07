# TASK-P22-153 — Stratex fill-ledger reconciliation run 35 — RE-PROOF

- **Assignment:** WATCH740 §3/§4 (hub #4051 comment 7469234962) — Muse TP4 head-next TASK-P22-153, q2 TASK-P22-119, q3 TASK-P22-551; P22-103 MERGED 06:45:54 IST (PR #4094).
- **Claim:** hub #4051 comment 7469300561, 2026-12-07 ~07:24 IST. Claim verified first-hand on live main `61ca38b8` (pool blob `22d47cba`, 239 records): pool-block pool_status AVAILABLE / claimable true (basis post-swap pass 8); record-level status DRAFT / claimable false — disclosed per WATCH714 §4 precedent; claim stands on the pool-block. No competing claim in a full hub #4051 sweep (239 comments at guard); no prior re-proof file, branch, or PR from head `musetp4/task-p22-153-reproof`.
- **Branch:** `musetp4/task-p22-153-reproof` (from main `61ca38b8`).
- **Original record:** PR #3037 MERGED `45fefb96` (Muse 4, Dec 2; canonical run 35, filed as run 34) — 87 rows, sha `d53bd540…`, net +85.2268; daily file RECONCILED, residual −0.0341; missing closes 1 (LTCUSDT −9.4149); aged-out carry 34 orders +26.6267, all income-confirmed; scorecard Binance DISCREPANCY +53.1653, cross-check residual +6.09 (snapshot-instant term), does not close; `unrealized_now` null.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` directly on Stratex-Server (server 4, 13.211.78.20). Probe times this leg: 02:01:42–02:05:50 UTC (07:31:42–07:35:50 IST). Bridge transport held (8 `run_shell` calls + `get_system_info`, all succeeded first try, no retries). Oracle Server 1 + Server 2 ONLINE (get_system_info 200).
- **Probes:** `docs/collaboration/TASK-P22-153-REPROOF-PROBE.py` (ledger recompute + state), `-PROBE2.py` (byte-level first-87, backup diff, daily file), `-PROBE3.py` (heartbeat now + scorecard breaker/alerts + telegram/equity tails + final sha), `-PROBE4.py` (scorecard deep-dive + daemon state + gateway health) — all filed with this evidence; breaker worst-loss and test discovery ran as inline shell probes on the same leg. Receipt on Stratex-Server `/tmp/p22153_receipt.json`.

**VERDICT — run-35 ledger content VERIFIED intact; RECONCILED: NO.** The filed first-87 ledger content is verified intact against the live ledger (parsed sums exactly run 35: net +85.2268, window 78 rows / −109.8331; parsed row-by-row diff live-first87 vs the Dec-3 backup-first87 = **0 rows**; the backup's first-87 sha is `d53bd5408ba5…` — the filed value, full match; first-121 sha exactly P22-114's filed `3af9c1118f17`). But the live reconciliation state has moved on: the fresh daily reconciliation file (Dec 7, run Dec 7 01:00:30Z — a NEW file since run 35, which read the Dec-2 05:16:00Z file) reads **DISCREPANCY, residual −60.6671 vs tolerance 10.67** (run 35: RECONCILED −0.0341); the forward scorecard (generated 01:58:39Z, fresh this leg) reads **DISCREPANCY +291.6539 vs tolerance 5.00** (run 35: +53.1653); the scorecard cross-check does **NOT** close on any available unrealised reading this leg (residuals −50.79 to −66.19 with unrealised, +21.52 without). The acceptance — "ledger reconciled vs venue positions/history" — is **NOT met this leg**. The discrepancy is the same −60.67 figure WATCH734 §1 already recorded, with backfill riding TASK-P22-932; this re-proof independently re-derives it on a fresh daily file and a fresh scorecard and carries it to the coordinator. No code or service change in this file; no daemon state changed by this leg.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **276918**, NRestarts 1, `ActiveEnterTimestamp` Thu 2026-12-03 10:42:35 UTC — **RESTARTED since run 35** (was pid 175355, start Dec 1 06:08:50 UTC, 0 restarts); unchanged since P22-114/P22-102/TP1 run 37 |
| `Stratex.service` | **active**, MainPID **276782**, NRestarts 1, start Thu 2026-12-03 10:42:05 UTC |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4043**, seed 3979 — **+20 trials since run 35** (4023); +1 since TP1 run 37 (4042) |
| `experiments.jsonl` / `lessons.jsonl` | **257 rows / 64 rows** (run 35: 176/44; TP1 run 37: 253/63) |
| Heartbeat, opening (`state/daemon_heartbeat.json`) | **RUNNING**, pid 276918, 2026-12-07T02:01:40Z, scan 13229, 15 s interval, last cycle 2,340 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+76.6754**, total equity 10667.43, realized 143.1497, `binance_connected: true`, `measurement_alerts: [fill_ledger_reconciliation_discrepancy, fill_ledger_reconciliation_reset]`; heartbeat now (02:02:40Z): scan 13232, 2 signals / 0 executed, open 29, unrealised **+72.3139**, total equity 10664.31 |
| Gateway health | direct `127.0.0.1:8003/health` **200** in 3.75 s |
| Load at probe time | 0.66 / 0.61 / 0.61 — gate open (threshold 1.4) |
| Kill switch | not re-read this leg; daemon pid unchanged since P22-102/TP1, which read `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` from the live daemon process environment |

## §1 — The ledger moved: 87 → 122 rows

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **122 rows, sha256 `e3b21c385b879a27043c2425529e56b73268f08bf83203c991a7fd185864cfde`** (run 35: 87 rows, `d53bd540…`) — **identical to P22-102's and TP1 run-37's legs: no new row landed between 01:42Z and 02:01Z**.

- **Ledger sums (all 122 rows, recomputed first-hand):** net **+192.9582**, gross +208.1298, fees 15.1716; gross − fees = 192.9582 ✓. Lanes: 75 FORWARD_TEST / 45 unlabelled / 2 SMOKE_TEST; venues: binance 120 / oanda 2; 33 symbols; **104 rows carry no `order_id`** (was 76 at run 35; 103 at P22-114) — traceability gap widened.
- **First-87 content check — IDENTICAL to run 35:** net **+85.2268**, gross +98.4657, fees +13.2389 — exactly run 35's figures; row 87 is still the 2026-12-01T12:52:48Z SOLUSDT SHORT close (net **−10.415118**) ✓; row 1 identical. Bytes differ (first-87 sha `8b85b6c73e77` vs filed `d53bd540…`): the file was **rewritten Dec 3** (backup `fill_ledger.jsonl.bak-20261203T141224Z`, 96 rows), reformatting separators and backfilling 5 zero rows — see below. **Independent proof this leg:** the backup's first-87 sha is `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — the filed value, full match — and parsed row-by-row diff live-first87 vs backup-first87 = **0 rows**. First-121 sha `3af9c1118f171d0d7fa347586dc974770bbc885d09e0d38d86e47adb29ffb542` — exactly P22-114's filed full-file sha.
- **Dec-3 rewrite — 5 rows backfilled, exactly accounted:** comparing the backup against the current first 96 rows, exactly **5 rows changed** (90, 91, 93, 94, 95) — all were zero-PnL placeholders in the backup (gross 0.0, fees 0.0, net 0.0, no order_id) and now carry real venue data: row 90 XLMUSDT +31.3300 (order 747977065), row 91 ETHUSDT −10.5333 (order 16886751903), row 93 ALGOUSDT −10.3979 (order 434923700), row 94 BTCUSDT −10.7744 (order 28706289859), row 95 VETUSDT −9.9725 (order 463431835). Delta sum −10.3481; backup net 84.2908 + (−10.3481) = **73.9427 = current first-96 net ✓ exact**. The rewrite is a correction (zero rows filled from the venue), not corruption; all other rows 1–96 are content-identical.
- **New rows 88–122: 35 rows, net +107.7314** (85.2268 + 107.7314 = 192.9582 ✓). Last row is the **2026-12-07T00:31:20Z ATOMUSDT SHORT close** (116.86 @ 0.953 → 1.046, gross −10.86798, fees 0.048894, net **−10.9169**, `strategy_donchian_turtle_n20_b26_4h`, FORWARD_TEST, no order_id). Largest winners: BTCUSDT SHORT +60.4323 (row 108), XLMUSDT SHORT +31.3300 (row 90), LTCUSDT SHORT +30.7295 (row 104); the loss cluster sits at ≈ −10.4 to −10.92 (SL/TP stops). **8 zero-net rows** (97, 102, 107, 111, 113, 114, 115, 117 — net 0.0000). The 2 SMOKE_TEST rows are WIFUSDT LONGs (rows 96, 101; −0.0285/−0.0328; `smoke-test-p0-deploy`).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **143.1497368**, **daily_realized −10.91687421** (Dec 7), daily_start_equity 10672.01277074; `updated_at` 1796603480.9877646 (= the ATOM fill's exit instant) ✓; heartbeat realized_pnl 143.1497368 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1,164 rows (was 1,012 at run 35); the last row (01:04:44Z, trigger `hourly`) reads total_equity **5289.6** (binance_futures 5289.6) — the snapshot the scorecard used.
- **No new open position since the 16:00Z tag:** `position_tags.jsonl` 215 rows; tail is the 16:00:16.189975Z tag — MANAUSDT **LONG** (`strategy_ha_trend_one_candle_4h`, `demo-fapi.binance.com`). `telegram_sends.jsonl` 86 rows (messages 16973–17070); tail is the `position_closed` send at 00:31:22Z (message 17070, the row-122 close); 17069 is the `daily_summary` at 00:00:06Z. Note: the file is a rolling window, not append-only (87 rows at P22-114 → 86 now while message_id advanced 17068 → 17070).
- **Forward window:** 113 rows, window net **−2.1017** (binance 111 rows −2.0539, fees 5.4451; oanda 2 rows −0.0478). Window-definition check: the first-87 prefix gives **78 rows / −109.8331 — exactly run 35** — so the exit_time ≥ 1794722389 window definition is confirmed and the window arithmetic reproduces.
- **Closing re-check:** ledger sha unchanged `e3b21c385b87`, 122 rows — no movement during this leg (02:01:42 → 02:05:50 UTC).
- **Reconciler tests:** `tests/test_daily_fill_ledger_reconciliation.py` — **37 passed in 2.72 s** (venv python 3.10, `/opt/friday_universe/venv/bin/python -m pytest`, 02:05:50Z; system python3 has no pytest).

## §2 — Venue reconciliation (daily file — reads DISCREPANCY, NEW file since run 35)

- **Status: DISCREPANCY, residual −60.6671 vs tolerance 10.67.** The file is the **Dec 7 run** (`state/reconciliation/daily_2026-12-07.json`, TASK-STR-044), run **2026-12-07T01:00:30Z** — a new file generated after run 35 (which read the Dec-2 05:16:00Z run). Errors: [].
- **Matching (122-row ledger):** 120 rows matched; classes NO_MATCH 91 / EXIT_ONLY 8 / BOTH 20 / ENTRY_ONLY 1; matched exit realized 28.5378 vs matched ledger net 26.6283 (diff +1.9095), **no diffs over 0.5**.
- **Window identity (122-row ledger):** venue realized **212.8551** vs expected **273.5222** (ledger window net −2.0539 + missing closes 252.9192 + aged-out carry 17.2118 + ledger window fees 5.4451 = 273.5222 ✓), residual **−60.6671** ✗.
- **Residual movement since TP1 run 37 (−60.6671 → −60.6671, 0.0000):** no movement — same daily file, same ledger sha; the identity is fully accounted.
- **Venue-vs-ledger gap (daily file's own gaps):** G1 — **11 venue closes have no ledger row (+252.92 USDT realized)**: BTCUSDT +60.63, ALGOUSDT +39.57, XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66, and 6 more; G1-carry — **35 aged-out missing closes (+17.21)**, all income-confirmed (was 34 at run 35 — the LTCUSDT −9.41 missing close has since aged into the carry; aged-out unconfirmed: 0); G-recon — residual −60.67 exceeds tolerance 10.67 (venue realized 212.86 vs expected 273.52); G-trace — 104/122 ledger rows carry no order_id.
- **Forward window (daily file):** 113 fills, ledger net −2.1017; **159 closes on venue**, venue true net 268.0293.
- **Unmatched zero-realized fills: 19** (entry legs, expected zero realized).
- **Resets:** 6 faucet resets detected Nov 19 (USDT +0.01 / +5000.00 ×3); **new resets: none** this run.
- **Income since reset:** REALIZED_PNL +212.8551, COMMISSION −14.8104, FUNDING_FEE +0.1017, TRANSFER +15,000.03.
- **Venue account (daily file):** wallet 10,583.54, margin 10,671.20, **unrealised +87.6625**, available 9,975.81. Open positions: **29, unrealised +87.7097**.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +291.65, cross-check does NOT close

- `forward_scorecard.json` (generated **2026-12-07T01:58:39Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **5289.6** (latest snapshot @ 01:04:44Z), ledger window net −2.0539 over 111 fills, expected equity 4997.9461, **unexplained +291.6539 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0. Scorecard source: `state/fill_ledger.jsonl + state/equity_snapshots.jsonl + state/position_tags.jsonl + live probe (if supplied)`.
- **Movement since TP1 run 37 (+291.6539 → +291.6539, 0.00):** no movement — same equity snapshot (5289.6 @ 01:04:44Z), same ledger window net; the scorecard regenerated 01:58:39Z on unchanged inputs. Since run 35 (+53.1653 → +291.6539, +238.49): the ledger moved (35 new rows, window net −109.7853 → −2.0539) and equity moved (4943.38 → 5289.6).
- **Daily breaker: 3%, 17 days, 0 tripped.** Worst day Nov 23: −73.09, 1.431% of start equity — under the breaker. Dec 7: −10.92 (row 122), 0.206%.
- **First-hand cross-check — DOES NOT CLOSE this leg (run 35's cross-check: not closed, +6.09 on the snapshot-instant term; TP1 run 37 did not close, −65.49 to −66.19 with unrealised, +21.52 without):** the three disclosed terms using every available unrealised reading around the 01:58:39Z generation (`unrealized_now` is still **null** in the scorecard):
  - Heartbeat **+76.6754 @ 02:01:40Z** (3 min after): 17.2118 + 252.9192 + 76.6754 = 346.8064 vs unexplained 291.6539, residual **−55.1525** — outside tolerance.
  - Heartbeat now **+72.3139 @ 02:02:40Z**: sum 342.4449, residual **−50.7910** — outside tolerance.
  - Daily file venue unrealised **+87.6625 @ 01:00:30Z**: sum 357.7935, residual **−66.1396** — outside tolerance.
  - Daily file open-positions unrealised **+87.7097**: sum 357.8407, residual **−66.1868** — outside tolerance.
  - Omitting unrealised entirely: sum 270.1310, residual **+21.5229** — outside tolerance.
  - The residuals (−50.79 to −66.19 with unrealised) are the same order as the daily identity residual (−60.67): **one underlying ~50–66 USDT shortfall, not two separate gaps**. The venue realized (212.86) is ~60 less than the ledger-implied expectation (273.52) even after adding every missing close and the aged-out carry — the 11 "missing" closes do not fully explain the identity, and the scorecard cannot be closed from its own terms. Root cause is coordinator-side: backfill rides TASK-P22-932 (WATCH734 §1). Carried (same ask as run 35): the scorecard generator should record `unrealized_now` when it runs, so the identity closes from the scorecard alone.
- **Measurement alerts ACTIVE** (`forward_scorecard.json` `active_measurement_alerts`): `fill_ledger_reconciliation_discrepancy` active since 2026-11-28T01:00:48Z, count 15 (was 14 at P22-102), last rejected Dec 7 residual −60.6671; `fill_ledger_reconciliation_reset` active since 2026-12-03T12:44:55Z, count 5, 6 faucet resets. (The heartbeat still lists both.)
- Carried, not re-probed here: the FU-A union-cycle question (Dec-5 00:00Z union cycle fired 2 more TRADED, still zero union ledger rows; exit leg NOT YET PROVEN) — separate mechanism from the fill ledger; the daily reconciliation file above is the authoritative reconciliation for this task.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 113 rows; window net −2.1017 (binance −2.0539, oanda −0.0478).
- 20 new trials since run 35 (counter 4023 → 4043); 1 since TP1 run 37. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips by this leg; daemon restart Dec 3 (not by this leg); no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic, window arithmetic, identity arithmetic and all cross-checks independently re-derived, 0 mismatches in my recomputes; the reconciler test suite passes 37/37; the DISCREPANCY is the system's state, reported as the finding (acceptance not met).
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; acceptance not met (discrepancy open); production verification via coordinator live probes.

— Muse TP4
