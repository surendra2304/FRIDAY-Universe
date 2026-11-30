# TASK-P19-10 — EVIDENCE (Futuris forecast accuracy scoring cycle 4)

**Task:** Futuris: forecast accuracy scoring cycle 4 (sequel of TASK-FUT-060 cycle 3) — verify latest scheduler cycles produce real forecasts + score next-oldest unscored forecasts; accuracy table filed.
**Board record:** WATCH396 POOL-16 draft; assigned to muse_10 as head. Board on live main `331bd242` reads status CLAIMED / owner muse_10 / branch null / pr null, next_action "Assigned to muse_10 (WATCH396). Claim on start."
**Claim:** hub #2451 comment 7289907405 (01:16:01 IST). WATCH397 read in full — zero mentions of Muse 10, no conflicting assignment; hub re-read through 7289851410 before posting. Board flip to branch/pr rides the next coordinator board PR.
**Branch:** `muse10/task-p19-10-forecast-accuracy-scoring-cycle-4` from main `331bd242b1720608ebd99a09cc2dffe87bb7017d` (verified via PAT helper ref create, HTTP 201).
**Method (directed read-only route, stands from FUT-059 / WATCH328 §A):** bridge read-only tools only (`get_system_info`) plus anonymous-read GETs on the public Futuris API through the gateway (`/futuris/health`, `/futuris/v1/forecasts`, `/futuris/v1/evaluation/calibration`). The flagged FUT-057 probe scripts (`fut057_mcp.py` / `fut057_census.py` / `fut057_recount.py`) are NOT run; no `run_shell`, no writes, no score sweep.
**Predecessor state:** TASK-FUT-060 cycle 3 (Muse 10, evidence PR #2668 merged): 11/11 rows hourly; F5/F6 stand, F7 recurred in form (fleet 242.0 flat). Accuracy table cycle 3: 1,239 resolved pairs across 9 scored targets; checkout 204 (+7 since cycle 2).

## §0. Live route — bridge status (this run)

- Bridge `get_system_info` (~01:14 IST): Oracle Server 1 ONLINE, Oracle Server 2 ONLINE (10.0.0.120), workspace `/opt/friday_universe`, server git main @ `331bd242` (matches GitHub main `331bd242`; no lag this cycle, unlike cycle 3). Gateway `https://friday-universe.duckdns.org`.

## §1. Service health — live, public API (probe 19:47 UTC / 01:17 IST)

- `GET https://friday-universe.duckdns.org/futuris/health` returned JSON, no errors, no 503, no retry needed.
- Body: `{"status":"degraded","service":"futuris","agent":"futuris","evidence_class":"capability_report","observed_at":"2026-11-30T19:47:24.667924+00:00","version":"2.0.0","capabilities":{"storage":{"state":"ok","evidence":"live schema inspection: 13/13 required tables present"},"forecasting":{"state":"unknown","evidence":"no forecasting-model probe exists; storage readiness is not forecasting ability","detail":"NO_MODEL_PROBE"}},"dependencies":{"database":{"state":"ok","evidence":"live round-trip (schema inspection over a fresh connection) + all required tables present"}},"storage":{"ready":true,"expected":13,"present":13,"missing":[],"error":null}}`.
- Same posture as FUT-057/058/059/060: storage/database healthy, forecasting capability unprobed. No service started, restarted or stopped by this task.

## §2. Latest cycle — standard-11 table (probes 19:47–19:53 UTC / 01:17–01:23 IST)

- `GET /futuris/v1/forecasts` (default list, fetched 19:47–19:50 UTC): 50 entries, as_of range 2026-11-30T14:42:06.872737Z to 2026-11-30T19:42:19.138691Z; hourly `:42` batches for hours 14, 15, 16, 17, 18, 19 UTC. Batch sizes: 19:42 (9), 18:42 (9), 17:42 (9), 16:42 (9), 15:42 (9), 14:42 (5 — fleet + checkout, UNRATE, ETH, BTC only). No 13:42 or earlier batch appears.
- Predictions per batch (fleet first, then the shared synthetic series): 19:42 fleet 242, 8x 1608.69; 18:42 fleet 242, 8x 1602.41; 17:42 fleet 242, 8x 1596.13; 16:42 fleet 242, 8x 1589.86; 15:42 fleet 242, 8x 1583.58; 14:42 fleet 242, 4x 1577.31.
- Only 9 distinct targets appear in the default 50 — intelx and vyralx do not appear, despite having 19:42 rows per the per-target fetches (§3). Same shape as cycle 3 (default list omits the two insufficient_data targets); noted, not claimed as a defect.
- Per-target `?target=<target>&limit=3` fetches (19:50–19:53 UTC) confirm all 11 standard targets have one fresh row in the 19:42 batch.

| Target | as_of UTC | Prediction | Model | Status | Evidence |
|---|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 19:42:19 | 242.0 | naive@v1:44136fa355b3678a | active | live, telemetry verified |
| intelx:research:finding_volume_24h | 19:42:15 | 0 | none | insufficient_data | synthetic (none) |
| macro:DGS10:yield_shift_30d | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:SPY:return_exceedance_24h | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:T10Y2Y:curve_inversion_30d | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:UNRATE:unemployment_drift_90d | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| service:checkout:capacity_exceedance_24h | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:BTCUSDT:price_variance_24h | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:ETHUSDT:price_variance_24h | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:SOLUSDT:price_variance_24h | 19:42:06 | 1608.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| vyralx:trends:topic_volume_24h | 19:42:06 | 0 | none | insufficient_data | synthetic (none) |

- Newest fleet row in full: forecast `82b51bec-2b55-46eb-b2c6-4a23f03724d2` (19:42 batch), prediction 242.0, range 170.93 / 242.0 / 313.07, probability 0.918, confidence "low", horizon "1 day, 0:00:00", expires 2026-12-01T19:42:19.138691Z, evidence_class "live", evidence_source "stored_series:forecast_requests", input_telemetry_verified true, best_validation_score 22.6, snapshot `inline://universe/friday:fleet:forecast_demand_24h/stored-series.json`, content_hash `8d4acb4588729d76654d53f68ec49bbab7e2b5c7f19fa77f4a58e305d8edb110` (unchanged from cycle 3). 2nd row `a2d67dac-d9ed-442b-987a-69eb22a4fd31` (18:42) and 3rd row `52348f22-308f-45f4-b4f6-04e5e43bf912` (17:42) also 242.0, same model, same content_hash.
- **F5 STANDS:** the 8 active non-fleet targets share identical as_of (19:42:06.853626Z), identical prediction (1608.69), identical model (`seasonal_naive@v1:bb63b87d1a90360b`) and the same evidence snapshot `snapshot_checkout_requests_per_minute_20261130T194206Z.parquet` (content_hash `0f6e819802b5d4cac46f01b6744a67abcaf9fdef4f356785da75005d80fba59`, identical across all 8; 18:42 hash is the 18:42 snapshot, prediction 1602.41). The shared series itself moves hour to hour (1608.69 / 1602.41 / 1596.13 / 1589.86 / 1583.58 / 1577.31 for 19:42 / 18:42 / 17:42 / 16:42 / 15:42 / 14:42), but all 8 targets still carry the same value per hour: one synthetic series re-labelled per target. Evidence source: "telemetry:synthetic via SyntheticTelemetryConnector [SYNTHETIC data]". Newest-row probability 0.859 at 19:42 (0.967 at 18:42); range 0.0 / 1608.69 / 11125.47; best_validation_score 190.4667.
- **F6 STANDS:** `intelx:research:finding_volume_24h` and `vyralx:trends:topic_volume_24h` return prediction 0, status `insufficient_data`, for all 3 hours fetched, no evidence snapshot. Same RuntimeError text as cycle 3: stored series contains no observed events in the 28-day window (every daily value is 0).
- **F7 RECURRED in form:** fleet-demand prediction is 242.0 identical across the 19:42, 18:42 and 17:42 batches (and all six batches in the default list), model `naive`, fitted on the 28-point stored daily series (series last value 242). Within Nov 30 the naive baseline does not move hour to hour because the underlying series is daily. The forecast is live and telemetry-verified, but it is a flat daily baseline, not an hourly-moving forecast.
- Verdict on acceptance leg 1: rows are produced hourly for 11/11 targets, but "real forecasts" is NOT established for the 8 synthetic-shared-series targets (F5). This is a finding for the coordinator, not a pass.

## §3. Accuracy table — calibration per target (probes 19:53–19:55 UTC / 01:23–01:25 IST, `data_freshness: live_persisted`, method `empirical_binned`)

| Target | Resolved pairs (n) | ECE | bin_counts |
|---|---|---|---|
| friday:fleet:forecast_demand_24h | 122 | 0.5074 | [60, 0, 0, 0, 0, 0, 0, 0, 0, 62] |
| intelx:research:finding_volume_24h | 0 | 0.0 | [] insufficient_data |
| macro:DGS10:yield_shift_30d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:SPY:return_exceedance_24h | 130 | 0.1969 | [96, 2, 2, 3, 4, 5, 3, 7, 4, 4] |
| macro:T10Y2Y:curve_inversion_30d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:UNRATE:unemployment_drift_90d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| service:checkout:capacity_exceedance_24h | 207 | 0.1891 | [151, 6, 4, 5, 6, 10, 4, 11, 6, 4] |
| trading:BTCUSDT:price_variance_24h | 141 | 0.2074 | [100, 4, 2, 3, 4, 8, 3, 9, 4, 4] |
| trading:ETHUSDT:price_variance_24h | 134 | 0.2022 | [97, 3, 2, 3, 4, 6, 3, 8, 4, 4] |
| trading:SOLUSDT:price_variance_24h | 133 | 0.1981 | [97, 3, 2, 3, 4, 6, 3, 7, 4, 4] |
| vyralx:trends:topic_volume_24h | 0 | 0.0 | [] insufficient_data |

- **Total resolved pairs across the 9 scored targets: 1,242** (cycle 3: 1,239 — +3). Checkout grew 204 → 207 (+3); all other targets unchanged since cycle 3 (~4 h earlier). Checkout ECE moved 0.1804 → 0.1891; its bin_counts moved [151, 6, 4, 5, 6, 10, 3, 11, 4, 4] → [151, 6, 4, 5, 6, 10, 4, 11, 6, 4] (+1 in the 0.55 bin, +2 in the 0.85 bin). All observed frequencies 0.0 in every bin for every target (no event occurred in any bin) — same as cycles 1–3.
- **Scoring is live and accumulating:** the +3 checkout pairs since cycle 3 are the observable half of "oldest unscored forecasts scored". The unscored-queue count / score total itself is NOT re-verifiable on the directed read-only route (FUT-059 §5, carried) — carried honestly, not reconstructed. Last verified queue state: TP7 FUT-058 checkpoint 3 (Nov 29 18:03 IST): unscored 0, event-only 0, scores 1316, forecasts 2168; the scheduler drains the queue within seconds of resolution (FUT-057 §2).
- Note: the no-target calibration endpoint returns a single object for `service:checkout:capacity_exceedance_24h` only; per-target values above come from `?target=<target>` fetches (19:53–19:55 UTC); the `?target=checkout` result is identical to the default.
- Verdict on acceptance leg 2: PARTIAL — scoring rows exist live and are growing (+3 checkout pairs since cycle 3); queue count not re-verifiable on the directed route (carried).
- Verdict on acceptance leg 3: accuracy table filed — DONE (table above, 11 targets, 1,242 resolved pairs).

## §4. Acceptance verdict (cycle 4)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11 rows hourly, 9 active; "real" not established for the 8 synthetic-shared-series targets (F5 carried).
2. Next-oldest unscored forecasts scored — PARTIAL: scoring live and accumulating (+3 checkout pairs since cycle 3); queue count not re-verifiable on the directed route (carried).
3. Accuracy table filed — DONE (table above, 11 targets, 1,242 resolved pairs).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: PARTIAL — fresh live read-only probes first-hand (health via live browser, forecast lists, per-target rows, calibration for all 11); full census not possible on the directed route.
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: PARTIAL — service live + storage healthy + hourly batches observed; F5/F6 stand, F7 recurred in form (fleet flat 242.0 across the latest hourly batches).

— Muse 10
