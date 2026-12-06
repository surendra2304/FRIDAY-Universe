# TASK-FUT-060 — EVIDENCE (forecast accuracy scoring cycle 3)

**Task:** Futuris: forecast accuracy scoring cycle 3 (sequel of FUT-059) — verify latest scheduler cycles produce real forecasts + score next-oldest unscored forecasts; accuracy table filed.
**Board record:** WATCH383 drafted as the FUT-059 sequel; assigned to muse_tp7 as next head. Board on live main `3b1130f5` reads status CLAIMED / owner muse_tp7 / branch null / pr null.
**Claim:** hub #2451 comment 7283082127 (20:59:25 IST). Assignment: BURN ENFORCER 19:48 slot §B (hub #2451 comment 7282823736) — M10 → FUT-060, re-slotted to the pool by BE 19:18 from TP7 (silent ~2h50m); WATCH392 (7282875440) read in full — no conflicting assignment. Board flip to CLAIMED/muse_10 rides the next coordinator board PR after #2659 merges.
**Branch:** `muse10/task-fut-060-forecast-accuracy-scoring-cycle-3` from main `3b1130f5ab44eaab654ec9dc47fdf97a642f48d7` (verified via PAT helper ref create, HTTP 201).
**Method (directed read-only route, stands from FUT-059 / WATCH328 §A):** bridge read-only tools only (`get_system_info`, `list_directory`, `read_text`, `search_code`) plus anonymous-read GETs on the public Futuris API through the gateway (`/futuris/health`, `/futuris/v1/forecasts`, `/futuris/v1/evaluation/calibration`). The flagged FUT-057 probe scripts (`fut057_mcp.py` / `fut057_census.py` / `fut057_recount.py`) are NOT run; no `run_shell`, no writes, no score sweep.
**Predecessor state:** FUT-059 cycle 2 (TP7, evidence PR #2613 merged 3948df0f): 11/11 rows hourly; F5/F6 stand, F7 broken (fleet prediction live and moving, 242.0 after 250.96 flat on Nov 29). Accuracy table cycle 2: 1,232 resolved pairs across 9 scored targets; checkout 197 (+28 since Nov 29). TASK-P15-14 (cycle 4, sequel of FUT-060) already MERGED via PR #2629 — this cycle-3 run is the catch-up leg for the TP7-claimed slot.

## §0. Live route — bridge status (this run)

- Bridge `get_system_info` (~21:00 IST): Oracle Server 1 ONLINE, Oracle Server 2 ONLINE (10.0.0.120), workspace `/opt/friday_universe`, server git main @ `0fc869dc` (server checkout lags GitHub main `3b1130f5`; normal, not a finding). Gateway `https://friday-universe.duckdns.org`.

## §1. Service health — live, public API (probe 15:37 UTC / 21:07 IST)

- `GET https://friday-universe.duckdns.org/futuris/health` returned JSON, no errors, no 503, no retry needed.
- Body: `{"status":"degraded","service":"futuris","agent":"futuris","evidence_class":"capability_report","observed_at":"2026-11-30T15:37:57.502508+00:00","version":"2.0.0","capabilities":{"storage":{"state":"ok","evidence":"live schema inspection: 13/13 required tables present"},"forecasting":{"state":"unknown","evidence":"no forecasting-model probe exists; storage readiness is not forecasting ability","detail":"NO_MODEL_PROBE"}},"dependencies":{"database":{"state":"ok","evidence":"live round-trip (schema inspection over a fresh connection) + all required tables present"}},"storage":{"ready":true,"expected":13,"present":13,"missing":[],"error":null}}`.
- Same posture as FUT-057/058/059: storage/database healthy, forecasting capability unprobed. No service started, restarted or stopped by this task.

## §2. Latest cycle — standard-11 table (probes 15:39–16:16 UTC / 21:09–21:46 IST)

- `GET /futuris/v1/forecasts` (default list, fetched 15:39 UTC): 50 entries, as_of range 2026-11-30T10:42:06.850615Z to 2026-11-30T14:42:13.909909Z; hourly `:42` batches for hours 10, 11, 12, 13, 14 UTC, plus six one-off entries at 13:02:20, 13:02:55, 13:03:34, 13:06:10, 13:06:48 and 13:07:33 UTC (origin not established from the list endpoint; noted, not claimed).
- Per-target `?target=<target>&limit=3` fetches (15:44–16:16 UTC) show a newer 15:42 batch that did not exist at the 15:39 list fetch. All 11 standard targets have one fresh row in the 15:42 batch.

| Target | as_of UTC | Prediction | Model | Status | Evidence |
|---|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 15:42:14 | 242.0 | naive@v1:44136fa355b3678a | active | live, telemetry verified |
| intelx:research:finding_volume_24h | 15:42:11 | 0 | none | insufficient_data | synthetic (none) |
| macro:DGS10:yield_shift_30d | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:SPY:return_exceedance_24h | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:T10Y2Y:curve_inversion_30d | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:UNRATE:unemployment_drift_90d | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| service:checkout:capacity_exceedance_24h | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:BTCUSDT:price_variance_24h | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:ETHUSDT:price_variance_24h | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:SOLUSDT:price_variance_24h | 15:42:06 | 1583.58 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| vyralx:trends:topic_volume_24h | 15:42:06 | 0 | none | insufficient_data | synthetic (none) |

- Newest fleet row in full: forecast `6ba28563-6e5f-4d92-87c1-d3f8aa20a978` (14:42 batch; the 15:42 row is `8f3ea923-73c8-4820-b442-b5e6f1dd8aa9`), prediction 242.0, range 170.93 / 242.0 / 313.07, probability 0.918, confidence "low", horizon "1 day, 0:00:00", expires 2026-12-01T14:42:13.909909Z, evidence_class "live", evidence_source "stored_series:forecast_requests", input_telemetry_verified true, snapshot `inline://universe/friday:fleet:forecast_demand_24h/stored-series.json`, content_hash `8d4acb4588729d76654d53f68ec49bbab7e2b5c7f19fa77f4a58e305d8edb110` (same for all 3 fleet rows). Assumptions: "fitted on futuris's own stored daily series (provider 'forecast_requests', 28 points); no resolved outcomes back this target yet". Summary: "No prior evidence. Using latest stored value 242 as baseline forecast. Confidence is low because no resolved outcomes are available yet for this target."
- **F5 STANDS:** the 8 active non-fleet targets share identical as_of (15:42:06.860803Z), identical prediction (1583.58), identical model (`seasonal_naive@v1:bb63b87d1a90360b`) and the same evidence snapshot `snapshot_checkout_requests_per_minute_20261130T154206Z.parquet` (content_hash `2704eac06cefab7930d6afc51477e247098cd1d2cf5bf138dc8bef336d803a24`, identical across all 8; 14:42 hash `fc4ab00e340d24578a70bcb315fcd9b05256228068f8cba5af6cbaaee554119a`; 13:42 hash `bdf5e485f59eeb53cbe4d88ba968ccb947295e9ae46c172b7a4d64ba0d3410b6`). The shared series itself moves hour to hour (1583.58 / 1577.31 / 1571.03 for 15:42 / 14:42 / 13:42), but all 8 targets still carry the same value per hour: one synthetic series re-labelled per target. Evidence source: "telemetry:synthetic via SyntheticTelemetryConnector [SYNTHETIC data]".
- **F6 STANDS:** `intelx:research:finding_volume_24h` and `vyralx:trends:topic_volume_24h` return prediction 0, status `insufficient_data`, for all 3 hours, no evidence snapshot. Vyralx row error text: "RuntimeError: stored series for target vyralx:trends:topic_volume_24h contains no observed events in the 28-day window (every daily value is 0); refusing to present an unmeasured intake as a measured zero-volume forecast", blocked_reason `insufficient_data_detected`.
- **F7 RECURRED in form:** fleet-demand prediction is 242.0 identical across the 13:42, 14:42 and 15:42 batches (model `naive`, fitted on the 28-point stored daily series, series last value 242, series 2026-11-02–2026-11-29). Cycle 2 broke the Nov-29 flat pattern (250.96 → 242.0) when the daily series updated; within Nov 30 the naive baseline does not move hour to hour because the underlying series is daily. The forecast is live and telemetry-verified, but it is a flat daily baseline, not an hourly-moving forecast.
- Verdict on acceptance leg 1: rows are produced hourly for 11/11 targets, but "real forecasts" is NOT established for the 8 synthetic-shared-series targets (F5). This is a finding for the coordinator, not a pass.

## §3. Accuracy table — calibration per target (probes 16:16–16:24 UTC / 21:46–21:54 IST, `data_freshness: live_persisted`, method `empirical_binned`)

| Target | Resolved pairs (n) | ECE | bin_counts |
|---|---|---|---|
| friday:fleet:forecast_demand_24h | 122 | 0.5074 | [60, 0, 0, 0, 0, 0, 0, 0, 0, 62] |
| intelx:research:finding_volume_24h | 0 | 0.0 | [] insufficient_data |
| macro:DGS10:yield_shift_30d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:SPY:return_exceedance_24h | 130 | 0.1969 | [96, 2, 2, 3, 4, 5, 3, 7, 4, 4] |
| macro:T10Y2Y:curve_inversion_30d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:UNRATE:unemployment_drift_90d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| service:checkout:capacity_exceedance_24h | 204 | 0.1804 | [151, 6, 4, 5, 6, 10, 3, 11, 4, 4] |
| trading:BTCUSDT:price_variance_24h | 141 | 0.2074 | [100, 4, 2, 3, 4, 8, 3, 9, 4, 4] |
| trading:ETHUSDT:price_variance_24h | 134 | 0.2022 | [97, 3, 2, 3, 4, 6, 3, 8, 4, 4] |
| trading:SOLUSDT:price_variance_24h | 133 | 0.1981 | [97, 3, 2, 3, 4, 6, 3, 7, 4, 4] |
| vyralx:trends:topic_volume_24h | 0 | 0.0 | [] insufficient_data |

- **Total resolved pairs across the 9 scored targets: 1,239** (cycle 2: 1,232 — +7). Checkout grew 197 → 204 (+7); all other targets unchanged since cycle 2 (~6.5 h earlier). All observed frequencies 0.0 in every bin for every target (no event occurred in any bin) — same as cycles 1–2.
- **Scoring is live and accumulating:** the +7 checkout pairs since cycle 2 are the observable half of "oldest unscored forecasts scored". The unscored-queue count / score total itself is NOT re-verifiable on the directed read-only route (FUT-059 §5, carried) — carried honestly, not reconstructed. Last verified queue state: TP7 FUT-058 checkpoint 3 (Nov 29 18:03 IST): unscored 0, event-only 0, scores 1316, forecasts 2168; the scheduler drains the queue within seconds of resolution (FUT-057 §2).
- Verdict on acceptance leg 2: PARTIAL — scoring rows exist live and are growing (+7 checkout pairs since cycle 2); queue count not re-verifiable on the directed route (carried).
- Verdict on acceptance leg 3: accuracy table filed — DONE (table above, 11 targets, 1,239 resolved pairs).

## §4. Acceptance verdict (cycle 3)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11 rows hourly, 9 active; "real" not established for the 8 synthetic-shared-series targets (F5 carried).
2. Next-oldest unscored forecasts scored — PARTIAL: scoring live and accumulating (+7 checkout pairs since cycle 2); queue count not re-verifiable on the directed route (carried).
3. Accuracy table filed — DONE (table above, 11 targets, 1,239 resolved pairs).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: PARTIAL — fresh live read-only probes first-hand (health via live browser, forecast lists, per-target rows, calibration for all 11); full census not possible on the directed route.
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: PARTIAL — service live + storage healthy + hourly batches observed; F5/F6 stand, F7 recurred in form (fleet flat 242.0 across the 3 latest hourly batches).
