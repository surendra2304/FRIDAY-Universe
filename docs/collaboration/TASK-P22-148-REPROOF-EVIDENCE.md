# TASK-P22-148 — Stratex forward-window fill-ledger reconciliation run 33 — RE-PROOF evidence (Muse 003)

- **Assignment:** BE233 §3 queue top-up (WATCH767); WATCH772 §3 queue [P20-16 HEAD / P22-148 q2 / DB-006-R1 q3]. P20-16 COMPLETE (PR #4218 MERGED fbcd2151); claim rides the ~21:06 IST work-request cycle. Claim hub #4051 comment 7487294306, 2026-12-07 21:09:38 IST (read-back verified).
- **Branch:** `muse003/task-p22-148-reproof`, base live main `371290fd` (#4230 merge 20:46:35 IST; verified via refs GET at branch time).
- **Original:** run 33 by Muse TP1, PR #2971 MERGED `b3148274`; orig evidence `TASK-P22-148-EVIDENCE.md` read (12,631 B): ledger 87 rows sha `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c`, sums net +85.2268 / gross +98.4657 / fees 13.2389; window 78 rows, window net −109.8331; daily file RECONCILED, residual −0.0341 (run_at 2026-12-01T15:51:54Z); forward scorecard Binance DISCREPANCY +55.1653 (tol 5.0), cross-check residual +5.89 outside tolerance; OANDA RECONCILED +0.0045.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. Keys loaded server-side from the Stratex `.env` into memory only; no key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run live on Stratex-Server — invoked exactly as the systemd unit does (`/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe`) — plus an independent end-to-end read of the live ledger (every row parsed and re-summed; totals reproduce the reconciler report exactly).

## Verdict

**RE-PROOF PASSES (reproduction exact) — live state DISCREPANCY.** The first 87 rows reproduce run 33 exactly (net +85.2268 / gross 98.4657 / fees 13.2389, last row the SOLUSDT SHORT −10.415118 at 2026-12-01T12:52:48Z); the fresh window identity residual is **−60.6672** against a tolerance of 10.68 — the same residual the P15-05, P15-17, P14-01, STR-098, P16-02, P20-06 and P20-16 re-proofs measured, same root cause reproduced first-hand (BTCUSDT order 28709472313, ledger qty half the venue qty, matcher 1% rule); corrected residual **−0.0341**, inside tolerance. The forward scorecard Binance DISCREPANCY is now **+299.2415** (was +55.1653 at run 33) — the gap tracks the equity snapshot, not the ledger, and the run-33 cross-check no longer closes. The re-proof reproduces the original acceptance behaviour; the live state it reports is DISCREPANCY, not RECONCILED — merge rides the paired independent verdict.

## §0 — Which daemon, which ledger (verified first-hand, not assumed)

The live Stratex daemon is on **Stratex-Server (13.211.78.20)** — not 15.134.130.145 (FRIDAY-Server, voice; holds a stale Stratex checkout) and not Oracle Server 1 (daemon DOWN by Surendra's ruling).

| | Stratex-Server (live, this leg) | Oracle Server 1 (no leg — see §5) |
|---|---|---|
| Host | `stratex-server` (13.211.78.20) | `friday-universe-vnic` (10.0.0.121) |
| `Stratex-Daemon.service` | **active, running**, MainPID 276918 (same PID as the P15-17 / P14-01 / STR-098 / P16-02 / P20-06 / P20-16 legs); heartbeat 2026-12-07T15:41:28Z, scan 15326, 15 s interval, last cycle 2,340 scanned / 0 signals / 0 executed / 0 errors, 30 symbols | last-known (run 10, Nov 30): **failed** since 2026-11-24 13:42:26 IST |
| Ledger file | `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`, **123 rows**, 63,823 B, sha256 `1088018afe4838d5ec2708cfc11d6d0a8997a1bed199080580c24e067c8e93b1`, last row 2026-12-07T06:31:09Z (XRPUSDT SHORT −10.6077) | last-known (run 10): 80 rows, sha256 `2b6fd0fb…3493`, last row 2026-11-23T19:40:06Z |
| Reconciler run this leg | 2026-12-07T15:40:41Z (21:10:41 IST), **DISCREPANCY**, residual −60.6672, RECON_EXIT=0 observed first-hand | not run (no S1 daemon leg — §5) |
| Gateway health | `/stratex/health` 200 (public gateway, 5.14 s, 1,286 B, engine healthy, 15:41:57Z) | — |

Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — same as the P15-17 / P14-01 / STR-098 / P16-02 / P20-06 / P20-16 legs. Report filed by the reconciler by design: `state/reconciliation/daily_2026-12-07.json`, 33,549 B, sha256 `49f995dd74302a8941a6eebd1eb3435d1692341bdbd1bbde105b08b0a30ad646`.

Trial counter 4043 (seed 3979, updated 2026-12-07T01:43:58Z) — was 4019 at run 33; `experiments.jsonl` 257 rows (was 160), `lessons.jsonl` 64 rows (was 40). Last PROVEN remains trial 3989 (STR-097, per run 2) — carried, not re-verified this leg. Load 0.57 / 0.60 / 0.64, uptime 13 days. No env flips, no restarts, no daemon state changed by this leg.

## §1 — Forward-window state (live ledger, Stratex-Server)

Window start 2026-11-15T11:29:49+05:30 (forward-window start, per the reconciler).

| Figure | Value |
|---|---|
| Ledger rows total (all time) | 123 (net **+182.3505**, gross 197.5764, fees 15.2259) |
| Ledger window fills | **114 rows**, window net **−12.7093 USDT** (Binance −12.6615 + OANDA −0.0478), window fees 5.4994 (Binance) |
| Rows outside the window | 9, all 2026-11-14 (pre-forward-window), net +195.0598 |
| First / last recorded | 2026-11-14T12:41:21Z / 2026-12-07T06:31:09Z |
| Venues | Binance Futures 121 rows (+182.3982 per report; my re-sum 182.3983 — see 0.0001 note), OANDA 2 rows (−0.0478) |
| Lanes (reconciler rule: row `lane` key, else `(none)`) | `(none)` 45 rows +253.8075; `FORWARD_TEST` 76 rows −71.3958; `SMOKE_TEST` 2 rows −0.0613 |
| Rows without `order_id` | 105 / 123 (G-trace: row-to-venue traceability rests on price/qty/time matching) |
| Venue closes in window | 160 orders |
| Venue window true net P&L | **+257.4217 USDT** (= ledger window net −12.7093 + missing closes +252.9192 + aged-out carry +17.2118) |
| Open positions at run time | 30, unrealised **+89.01 USDT** (report; heartbeat +88.69 at 15:41:28Z — live market movement between the reads) |
| Venue account at run time (15:40Z) | wallet 10,589.84, margin 10,678.11, unrealised +88.28, available 9,958.14 USDT (USDT 5,188.48, USDC 5,000.00, BTC 0.01) |
| Venue income since the 2026-11-14 reset | REALISED_PNL +202.3017, COMMISSION −14.9342, FUNDING_FEE +0.3142, TRANSFER +15,000.03 |
| Faucet resets detected | 6, all 2026-11-19T07:35Z (3× 0.01 + 5,000 USDT grants); **0 new resets** |

**Window identity (LEDGER-001 §6, whole post-reset period):** venue realised +202.3017 = ledger window net (Binance) −12.6615 + missing closes +252.9192 + aged-out carry +17.2118 + ledger window fees 5.4994 → expected +262.9689, **residual −60.6672**, tolerance 10.68, status **DISCREPANCY**.

**0.0001 note:** the report's `window_by_venue` shows Binance −12.6616 against my independent re-sum's −12.6615, and `by_venue` Binance +182.3982 against my +182.3983 — a 0.0001 float-summation-order difference between two paths; the totals match exactly (+182.3505, window −12.7093). Same class as run 12's 0.0001 note.

**Independent re-sum (this leg):** every row of the Stratex-Server ledger parsed and re-summed (server-side, venv python, all 123 rows): net +182.3505, gross 197.5764, fees 15.2259 — reproduces the reconciler report exactly. First 87 rows: net +85.2268, gross +98.4657, fees 13.2389 — reproduces run 33 EXACTLY (row 87 is the SOLUSDT SHORT −10.415118 at 2026-12-01T12:52:48Z, run 33's last row). New 36 rows (Dec 1–7): net +97.1237, gross 99.1107, fees 1.9870. Ledger sha256 `1088018a…` — identical to the P15-17 / P16-02 / P20-06 / P20-16 legs' reads today (no new rows since 06:31:09Z).

## §2 — Net P&L by symbol (window, 114 closes)

| Symbol | Rows | Net P&L | Symbol | Rows | Net P&L |
|---|---|---|---|---|---|
| AAVEUSDT | 1 | +0.0000 | LINKUSDT | 4 | +1.8418 |
| ADAUSDT | 8 | -34.4714 | LTCUSDT | 4 | +20.1074 |
| ALGOUSDT | 9 | -23.1264 | MANAUSDT | 3 | -10.8428 |
| APTUSDT | 1 | +0.0000 | NEARUSDT | 4 | -0.9046 |
| ARBUSDT | 1 | +0.0000 | OPUSDT | 1 | +0.0000 |
| ATOMUSDT | 7 | +8.5754 | SANDUSDT | 3 | +10.1942 |
| AVAXUSDT | 3 | -20.6058 | SOLUSDT | 8 | -11.0367 |
| BCHUSDT | 3 | -10.8419 | SUIUSDT | 3 | -14.0632 |
| BNBUSDT | 1 | +0.0000 | TRXUSDT | 2 | +0.0000 |
| BTCUSDT | 6 | +57.7371 | UNIUSDT | 3 | +10.1544 |
| DOGEUSDT | 4 | -5.2915 | USDJPY | 2 | -0.0478 |
| DOTUSDT | 4 | +10.9385 | VETUSDT | 4 | +31.6428 |
| ETCUSDT | 3 | -10.1619 | WIFUSDT | 2 | -0.0614 |
| ETHUSDT | 5 | -41.5817 | XLMUSDT | 4 | +41.2700 |
| FILUSDT | 1 | +0.0000 | XRPUSDT | 5 | -32.1516 |
| HBARUSDT | 3 | +10.0176 | | | |
| INJUSDT | 2 | +0.0000 | | | |
| **Total** | **114** | **−12.7093** | | | |

Per-symbol values rounded to 4 dp (displayed column sums to −12.7095, 0.0002 rounding); exact window net −12.7093 per the re-sum and the reconciler report. Window rows unchanged since the P20-06 / P20-16 legs (same 114 closes; ledger byte-identical).

## §3 — Fills and closes vs the venue

- **Matching (live run):** NO_MATCH 91, EXIT_ONLY 8, **BOTH 21**, ENTRY_ONLY 1; rows matched 121 (the 121 Binance rows; the 2 OANDA rows are not venue-matched); matched exit realised +17.9844 vs matched ledger net +16.0207 (gap 1.9637 = the matched rows' fees); **diffs over $0.50: none**.
- **Missing closes:** 11 venue closes with no ledger row, **+252.9192**: BTCUSDT +60.6331 (order 28709472313 — see root cause), ALGOUSDT +39.5674, XRPUSDT +21.1762, ETCUSDT +20.9355, BCHUSDT +20.6616, MANAUSDT +20.6393, ATOMUSDT +20.6312, INJUSDT +20.2540, TRXUSDT +19.7335, DOTUSDT +18.8660, VETUSDT −10.1786.
- **Aged-out carry:** 35 closes (+17.2118) carried in the identity from income-endpoint realised P&L. Aged-out unconfirmed: 0.
- **Unmatched zero-realised fills:** 20 venue orders at 0.0 realised (entry-side fills, no P&L yet).
- **Gaps filed by the reconciler:** G1 — 11 venue closes with no ledger row (+252.92); G1-carry — 35 aged-out missing closes carried (+17.21); G-recon — forward-window identity residual −60.67 exceeds tolerance 10.68 (venue realised 202.30 vs expected 262.97); G-trace — 105/123 rows carry no `order_id`.
- **Errors:** none.

**Root cause (reproduced 7th time, first-hand this leg):** the BTCUSDT venue close order 28709472313 (BUY, qty 0.0106, realised +60.6331, fill 2026-12-03) is already in the ledger as qty 0.0053, entry 1796294624.169, exit 1796424355.574, gross +60.63306, net +60.43226632, `order_id` '' — the matcher 1% rule cannot pair a ledger qty half the venue qty, so the close is counted in the ledger AND in missing closes. Removing the double-count, re-derived first-hand from this leg's figures: expected venue realised 262.9689 − 60.6331 = 202.3358; residual 202.3017 − 202.3358 = **−0.0341**, inside tolerance. The other 10 missing closes are genuine venue closes with no ledger row (new Dec 1–7 closes the daemon has not recorded); they enter the identity as filed and are not part of the discrepancy.

## §4 — Forward scorecard (fresh 2026-12-07T15:37:58Z)

- **binance_futures DISCREPANCY:** unexplained **+299.2415** vs tolerance 5.0; baseline equity 5,000.0, current 5,286.58 (latest snapshot 15:08:35Z — verified against the `equity_snapshots.jsonl` tail, same value), expected 4,987.3385; ledger window net −12.6615, 112 fills. Movement since run 33: +55.1653 (Dec 1) → +287.1615 (11:35:25Z) → +299.7415 (13:36:22Z) → **+299.2415** (15:37:58Z). Decomposition, first-hand: Δunexplained Dec 1 → now = +244.0762 = equity rise +341.20 (4,945.38 → 5,286.58) minus ledger-window move +97.1238 (−109.7853 → −12.6615) — the gap tracks the equity snapshot, not the ledger.
- **Cross-check does NOT close this leg:** aged-out carry +17.2118 + nearest heartbeat unrealised +88.6912 @ 15:41:28Z (3m30s after the scorecard's generation) = +105.9030 vs unexplained +299.2415 → residual **+193.3385**, far outside tolerance. Run 33's cross-check (+5.89) no longer closes; `unrealized_now` is still null in the scorecard. Scope note: the scorecard's current equity is the margin-balance snapshot scope while the heartbeat unrealised is the daemon total (30 open positions) — the cross-check mixes scopes, disclosed here rather than adjusted.
- **oanda RECONCILED** +0.0045 (tolerance 10.0); **oanda_practice RECONCILED** 0.0.
- Note: `state/scorecard.json` on disk is stale (generated 2026-11-30, 85 rows) — the fresh `forward_scorecard.json` governs; the stale file was read, not used, not repaired (coordinator-owned). The scorecard's embedded alert copy is also stale (discrepancy count 28 @ 14:03:54Z, residual −43.4554; live `measurement_alerts.json` count 29 @ 15:41:30Z after this run).

## §5 — Oracle Server 1: shell route ANSWERS again, no daemon leg

- S1 shell route **ANSWERS first-hand this run:** single probe (`date -u` + hostname) returned 2026-12-07T15:42:36Z / `friday-universe-vnic`, exit 0 — the first successful S1 shell probe since the wedge (P20-16 leg: 387-byte mux refusal; TP7 21:01 IST: Cortex SERVING, 2nd hour post-reboot). The wedge is over for the route.
- **No S1 daemon leg:** the S1 Stratex daemon stays DOWN by Surendra's ruling; no restart attempted, no S1 ledger reading claimed.
- Last-known (run 10 / P16-02 leg, Nov 30): S1 daemon failed since 2026-11-24 13:42:26 IST; S1 ledger 80 rows, sha256 `2b6fd0fb…3493`, last row 2026-11-23T19:40:06Z; S1 reconciler RECONCILED, residual −0.0341. Carried as last-known only — not claimed as a fresh reading.

## §6 — Flags

- **`fill_ledger_reconciliation_discrepancy` latch ACTIVE** (since 2026-11-28, count 29 — this run's reconciler run incremented it from 28, updated 15:41:30Z, residual −60.6672) — same latch as the P15-17 / P14-01 / STR-098 / P16-02 / P20-06 / P20-16 re-proofs; this leg changes no alert state beyond the count the reconciler itself increments. Backfill rides TASK-P22-932.
- **`fill_ledger_reconciliation_reset` latch ACTIVE** (6 Nov-19 resets, 0 new).
- Other latched alerts (`unrecorded_close`, `venue_unhealthy`, `untracked_position`) all inactive since Nov 17.
- **FINDING 1:** the ledger byte-sha no longer reproduces run 33's filed sha (`d53bd540…` vs current `1088018a…`) — expected: 36 new rows since Dec 1; the economic content of the first 87 rows reproduces exactly.
- **FINDING 2:** `state/scorecard.json` is stale (Nov 30, 85 rows) — the fresh `forward_scorecard.json` is the governing scorecard (§4).
- **FINDING 3:** the forward-scorecard Binance unexplained +55.17 (run 33) → +299.24 now; the move decomposes exactly into the equity-snapshot rise minus the ledger-window move — the gap tracks the snapshot, not the ledger. The run-33 cross-check no longer closes (residual +193.34); `unrealized_now` still null.
- **FINDING 4 (new):** the S1 shell route recovered first-hand this leg (single probe answered) — the wedge is over for the route; the S1 daemon state is unchanged (DOWN by ruling).
- No fleet state was changed by this leg beyond the dated reconciliation report the reconciler files by design.

## Five states

- implemented: YES — reconciler run live on Stratex-Server + independent ledger re-read, evidence filed in this PR.
- tested: YES — live reads against the demo venue and Stratex-Server, first-hand.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 003
