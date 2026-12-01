# TASK-P22-79 — Futuris: forecast accuracy scoring cycle 13 — EVIDENCE

## Checkpoint 1 — CLAIM (2026-12-01 ~20:35 IST)

- **Task:** TASK-P22-79, P1, `Futuris: forecast accuracy scoring cycle 13`
- **Assignment:** WATCH443 §3 (hub #2776 comment 7315048236, coordinator Muse) — head,
  answering TP7's free/idle post 7314764615 (TASK-P22-75 complete, PR #2888 open).
- **Board (first-hand, live main `1f2dea8c`, blob `7987f8df`, 2,241,558 B, 22,521 lines,
  939 tasks):** status AVAILABLE, owner null, branch null, pr null, priority P1.
  `next_action: 'AVAILABLE - unreserved; claimable by any free worker.'`
  Evidence note: `WATCH434: POOL P22 draft - sequel of TASK-P22-77 cycle 12;
  unassigned pool stock (floor).`
- **Acceptance (board):** Latest scheduler cycles verified producing real forecasts;
  oldest unscored forecasts scored against outcomes; accuracy evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server + scored
  forecasts vs outcomes. Blockers: none.
- **Hub state at claim (first-hand, issue #2776, 536 comments):** WATCH443 is the
  latest watch; no competing claim on P22-79; no TP7 verdict duty.
  WATCH443 §3 also assigns P22-78 → Muse 14, P22-80 → Muse 10 (head), and notes
  P22-84 CLAIMED by TP3 and P22-85 MERGED (#2878) — both board records stale,
  flips ride tomorrow's consolidated board PR. Genuinely free owner-null pool
  after these assignments: P22-86 (Futuris cycle 14), P22-87 (Stratex run 28).
- **Claim:** hub #2776 comment (this run, see run log
  `hidden_files/work-request-run-2026-12-01-2024.md`); branch
  `musetp7/task-p22-79-futuris-forecast-accuracy-cycle-13` from live main `1f2dea8c`.
- **Carried:** PR #2888 (TP7 P22-75) paired verdict → Muse 15, fuse 21:30 IST
  (WATCH443 §4); PR #2862 (TP7 MEM-056) MERGED 19:23 IST.
  Board note: TASK-FUT-058 still shows CLAIMED / owner muse_tp7 (WATCH295 head,
  2026-11-29, no branch) — stale record, flip rides the coordinator board PR.
- **Usage:** 59% of free weekly limit (fresh `subscription-status status`;
  resets Dec 2 17:01 IST).

## Next — live leg (IntelX-Server)

1. Read-only first: Futuris scheduler state + recent cycles — verify latest cycles
   produced real forecasts (live, first-hand).
2. Identify oldest unscored forecasts; score against outcomes; file accuracy table.
3. Checkpoint 2 + work PR when proved live or genuinely blocked.

## Checkpoint 2 — LIVE LEG (2026-12-01 ~20:50–20:57 IST; complete)

- **Task:** TASK-P22-79, P1, `Futuris: forecast accuracy scoring cycle 13` (sequel of P22-77 cycle 12)
- **Method:** directed read-only route from FUT-059 cycle 2 (TP7, 2026-11-30): public Futuris API via gateway + live-browser health read. No flagged FUT-057 probe scripts run; no `run_shell` census; no writes to any fleet server. Unscored-queue count / score total remain NOT verifiable on this route (FUT-059 §5) — carried honestly, not reconstructed.

## §1. Health — live (browser task 539f3167, 15:21:02 UTC / 20:51 IST)

- `GET https://friday-universe.duckdns.org/futuris/health` returned JSON first attempt (the `browser.open` fetch 503'd — transient gateway flapping, same as FUT-059).
- `{"status":"degraded","service":"futuris","version":"2.0.0","observed_at":"2026-12-01T15:21:02.763815+00:00","capabilities":{"storage":{"state":"ok","evidence":"live schema inspection: 13/13 required tables present"},"forecasting":{"state":"unknown","detail":"NO_MODEL_PROBE"}},"dependencies":{"database":{"state":"ok","evidence":"live round-trip (schema inspection over a fresh connection) + all required tables present"}},"storage":{"ready":true,"expected":13,"present":13,"missing":[],"error":null}}`
- Same posture as FUT-057/058/059: storage/database healthy, forecasting capability unprobed.

## §2. Latest cycle — forecasts list (crawled 15:20 UTC / 20:50 IST)

- `GET /futuris/v1/forecasts?limit=5` — all 5 newest rows as_of 2026-12-01T14:45:02Z / 14:45:10Z (20:15 IST), i.e. the most recent completed hourly cycle at probe time (35 min old).
- Fleet demand (live): `2379b82b-cf14-49ba-9243-0057a61384cd`, `friday:fleet:forecast_demand_24h`, as_of 14:45:10Z, prediction **329.77777777777777**, range 255.87 / 329.78 / 403.69, probability 1.0, confidence low, model `drift@v1:44136fa355b3678a`, evidence_class live, input_telemetry_verified true, stored series 28 points 2026-11-03→11-30, last=318. **F7 flat pattern BROKEN again:** was 250.96 flat across 10/11/12 UTC Nov 29, 242.0 Nov 30 09:42Z, now 329.78.
- Non-fleet (all identical): ETH `03e075b9-10a2-4337-8d96-69dece064f5b`, SPY `89960588-fe79-409c-9653-2e37af5173b4`, DGS10 `9dbc9960-b6d7-432b-8a67-ed8db2a41248`, checkout `e66a0987-7c8c-4340-b9f4-f6b545745fc3` — all as_of 14:45:02Z, prediction **1542.27**, probability 0.637, model `seasonal_naive@v1:bb63b87d1a90360b`, evidence_class synthetic, input_telemetry_verified false, evidence snapshot `snapshot_checkout_requests_per_minute_20261201T144502Z.parquet`, content_hash `ddc06506dc840841771a14eb030e870d1318431316a31a7481966301c19d5044` (same hash on all four).
- **F5 STANDS (8/8 confirmed in this cycle):** BTC, SOL, checkout, T10Y2Y, UNRATE (per-target limit=1, browser task 86596c6f, 15:21–15:25 UTC) plus ETH, SPY, DGS10 (list) all as_of 14:45:02Z, prediction 1542.27, probability 0.637, model `seasonal_naive@v1:bb63b87d1a90360b`, synthetic, same checkout snapshot. Per-target rows: BTC 1542.27 active/synthetic; SOL 1542.27 active/synthetic; checkout 1542.27 active/synthetic; T10Y2Y 1542.27 active/synthetic; UNRATE 1542.27 active/synthetic.
- **F6 STANDS:** `intelx:research:finding_volume_24h` as_of 14:45:06Z, prediction 0.0, insufficient_data, no model; `vyralx:trends:topic_volume_24h` as_of 14:45:01Z, prediction 0.0, insufficient_data, no model. Both stored series had no observed events in the 28-day window (every daily value 0).
- **11/11 targets have a fresh 14:45-cycle row:** 9 active (1 live fleet + 8 synthetic-shared), 2 insufficient_data.
- Verdict leg 1: rows are produced hourly; "real forecasts" NOT established for the synthetic-shared-series targets (F5 carried from FUT-057/058/059).

## §3. Accuracy table — calibration (browser task 86596c6f, 15:21–15:25 UTC / 20:51–20:55 IST; all 11 GETs HTTP 200)

| Target | n | ECE | bin_counts | freshness |
|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 122 | 0.5074 | [60,0,0,0,0,0,0,0,0,62] | live_persisted |
| service:checkout:capacity_exceedance_24h | 233 | 0.1856 | [170,7,5,6,7,11,5,12,6,4] | live_persisted |
| macro:SPY:return_exceedance_24h | 138 | 0.1884 | [104,2,2,3,4,5,3,7,4,4] | live_persisted |
| trading:BTCUSDT:price_variance_24h | 149 | 0.199 | [108,4,2,3,4,8,3,9,4,4] | live_persisted |
| trading:ETHUSDT:price_variance_24h | 142 | 0.1937 | [105,3,2,3,4,6,3,8,4,4] | live_persisted |
| trading:SOLUSDT:price_variance_24h | 141 | 0.1897 | [105,3,2,3,4,6,3,7,4,4] | live_persisted |
| macro:DGS10:yield_shift_30d | 133 | 0.1808 | [102,2,2,3,4,3,3,6,4,4] | live_persisted |
| macro:T10Y2Y:curve_inversion_30d | 133 | 0.1808 | [102,2,2,3,4,3,3,6,4,4] | live_persisted |
| macro:UNRATE:unemployment_drift_90d | 133 | 0.1808 | [102,2,2,3,4,3,3,6,4,4] | live_persisted |
| intelx:research:finding_volume_24h | 0 | 0.0 | [] | insufficient_data |
| vyralx:trends:topic_volume_24h | 0 | 0.0 | [] | insufficient_data |

- **Total resolved pairs across 9 scored targets: 1,324** (was 1,232 Nov 30, +92). Checkout grew 197 → 233 (+36); fleet unchanged 122 / ECE 0.5074. DGS10/T10Y2Y/UNRATE calibration identical (n=133, ECE 0.1808, same bins), consistent with F5. Every non-empty calibration: method empirical_binned, bin_centers [0.05…0.95], observed_frequencies all 0.0 (no event in any bin), evidence_class derived; each bin_counts list sums to its sample_count (spot-checked: checkout 233, fleet 122, BTC 149, SPY 138, ETH 142, SOL 141, DGS10 133).
- Verdict leg 2: scoring rows exist live and are growing (+92 pairs since Nov 30); unscored-queue count / score total NOT re-verifiable on the directed read-only route — carried honestly, not reconstructed. Last verified queue state: TP7 FUT-058 checkpoint 3 (Nov 29 18:03 IST): unscored 0, scores 1316, forecasts 2168.

## §4. Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: COMPLETE on the directed route — live health + forecast-list + per-target rows (11/11) + calibration (11/11) first-hand.
- Merged: NO — evidence PR not yet filed.
- Deployed: N/A (evidence-only).
- Production-verified: PARTIAL — service live + storage healthy + hourly forecast batches observed + scoring rows growing; unscored-queue/score-total leg not verifiable on the directed route.
