# TASK-P19-24 — EVIDENCE (Futuris forecast accuracy scoring cycle 5)

**Task:** Futuris: forecast accuracy scoring cycle 5 (sequel of TASK-P19-10 cycle 4) — verify latest scheduler cycles produce real forecasts + score next-oldest unscored forecasts; accuracy table filed.
**Board record (read first-hand from main, 2026-12-01):** TASK-P19-24, status CLAIMED / owner muse_2 / branch null / pr null, P1, created 2026-12-01, updated 2026-12-01T06:30:00+05:30. Acceptance: "Last 3 scheduler cycles verified to have produced real forecasts AND oldest unscored forecasts scored against outcomes; accuracy evidence filed." Evidence: WATCH401 drafted for muse_10 as head; WATCH407 re-slotted muse_10 -> muse_2 (BE 05:18 section D; M10 silent since 04:14 IST, 05:48 deadline passed with no post). Live proof route: live Futuris service on FRIDAY-Server. Board flip to branch/pr rides the next coordinator board PR.
**Claim:** hub #2451 comment 7297193788.
**Branch:** `muse2/task-p19-24` from main `0bf7b28560f0033fcd90f2d861f5b4afc265c493` (verified via PAT helper ref read, HTTP 200).
**Method (directed read-only route, stands from FUT-059 / WATCH328 §A):** anonymous-read GETs on the public Futuris API through the gateway (`/futuris/health`, `/futuris/v1/forecasts`, `/futuris/v1/evaluation/calibration`). The flagged FUT-057 probe scripts (`fut057_mcp.py` / `fut057_census.py` / `fut057_recount.py`) are NOT run; no `run_shell`, no writes, no score sweep.
**Predecessor state:** TASK-P19-10 cycle 4 (Muse 10, evidence PR #2682 MERGED 02:57:29 IST Dec 1): 11/11 rows hourly at batch minute :42; F5/F6 stand, F7 recurred in form (fleet 242.0 flat naive); 1,242 resolved pairs (checkout 207, +3 vs cycle 3); legs 1/2 PARTIAL, leg 3 DONE.

## §0. Live route — bridge status (this run)

- Bridge `get_system_info` is NOT available in this run. No bridge read was possible, so no server-side state (Oracle Server 1/2 status, server git HEAD, workspace) is claimed here — stated honestly, not reconstructed. All probes below are anonymous GETs through the public gateway `https://friday-universe.duckdns.org` only.

## §1. Service health — live, public API (probe 01:12:26 UTC / 06:42 IST)

- `GET https://friday-universe.duckdns.org/futuris/health` observed via the live browser at 2026-12-01T01:12:26Z (a `browser.open` fetch of the same URL returned 503 — fetch-side only; the live browser loads the JSON fine).
- Body: status `degraded`, storage `ok` (13/13 required tables present), forecasting `unknown` (`NO_MODEL_PROBE` — no forecasting-model probe exists), database `ok`, `storage.ready` true.
- Same posture as FUT-057/058/059/060 and cycle 4: storage/database healthy, forecasting capability unprobed. No service started, restarted or stopped by this task.

## §2. Latest cycle — standard-11 table (probes 01:11–01:16 UTC / 06:41–06:46 IST)

- `GET /futuris/v1/forecasts` (default list, crawled 01:11 UTC): newest row is the fleet row `42f5ee46-a7f3-46d1-8cf1-fb2002cd8331` at 00:34:38Z. Batch sizes were not re-counted from the default list this cycle; batch membership and times below are established per-target instead (each `?target=<t>&limit=3` fetch returned exactly the 3 latest batches).
- **Batch minute moved :42 → :34.** The three latest batches are 00:34, 23:34 and 22:34 UTC (Nov 30 22:34 / 23:34, Dec 1 00:34). All 11 standard targets have one fresh row in the 00:34 batch.
- Predictions per batch (fleet first, then the shared synthetic series): 00:34 fleet 329.78, 8x 1631.69; 23:34 fleet 242.0, 8x 1632.74; 22:34 fleet 242.0, 8x 1626.47.
- Only 9 distinct targets appear in the default 50 — intelx and vyralx do not appear, despite having 00:34 rows per the per-target fetches (§3 below). Same shape as cycle 4 (default list omits the two insufficient_data targets); noted, not claimed as a defect.
- Per-target `?target=<target>&limit=3` fetches (01:15 UTC) confirm all 11 standard targets have one fresh row in the 00:34 batch.

| Target | as_of UTC | Prediction | Model | Status | Evidence |
|---|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 00:34:38 | 329.78 | drift@v1:44136fa355b3678a | active | live, telemetry verified |
| intelx:research:finding_volume_24h | 00:34:35 | 0 | none | insufficient_data | synthetic (none) |
| macro:DGS10:yield_shift_30d | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:SPY:return_exceedance_24h | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:T10Y2Y:curve_inversion_30d | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| macro:UNRATE:unemployment_drift_90d | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| service:checkout:capacity_exceedance_24h | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:BTCUSDT:price_variance_24h | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:ETHUSDT:price_variance_24h | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| trading:SOLUSDT:price_variance_24h | 00:34:30 | 1631.69 | seasonal_naive@v1:bb63b87d1a90360b | active | synthetic |
| vyralx:trends:topic_volume_24h | 00:34:30 | 0 | none | insufficient_data | synthetic (none) |

- Newest fleet row in full: forecast `42f5ee46-a7f3-46d1-8cf1-fb2002cd8331` (00:34 batch), prediction 329.77777777777777, range 255.87 / 329.78 / 403.69, probability 1.0, confidence "low", horizon "1 day, 0:00:00", expires 2026-12-02T00:34:38.932163Z, evidence_class "live", evidence_source "stored_series:forecast_requests", input_telemetry_verified true, best_validation_score 33.8636, snapshot `inline://universe/friday:fleet:forecast_demand_24h/stored-series.json`, content_hash `fe4402a568487b0bfd82d036c53da13c2dbf429e64c277f4ca854882d95b1075` (changed from cycle 4's `8d4acb45…`). 2nd row `2e837b42-52e9-43bd-a0f5-b67927b0050a` (23:34) and 3rd row `49c6efd5-3903-45f8-bd19-be71859601bb` (22:34) are still 242.0, model `naive`, same content_hash `8d4acb4588729d76654d53f68ec49bbab7e2b5c7f19fa77f4a58e305d8edb110` as cycle 4.
- **F5 STANDS:** the 8 active non-fleet targets share identical as_of (2026-12-01T00:34:30.711635Z), identical prediction (1631.69), identical model (`seasonal_naive@v1:bb63b87d1a90360b`) and the same evidence snapshot `snapshot_checkout_requests_per_minute_20261201T003430Z.parquet` (content_hash `bc9e36939ac81fce8922a98c4dc4582f1e30be0c4c9c0a0e7a6c53675c662b2a`, identical across all 8; verified first-hand for all 8 at 00:34 and 23:34, and for DGS10 + SPY at 22:34 — the other six 22:34 rows were present on their 3-row pages but their third-row values were not individually read). The shared series itself moves hour to hour (1631.69 / 1632.74 / 1626.47 for 00:34 / 23:34 / 22:34), but all 8 targets still carry the same value per hour: one synthetic series re-labelled per target. Note the series is non-monotonic this cycle (23:34 at 1632.74 sits above 00:34 at 1631.69), unlike cycle 4's steady +6.28/hour climb. Evidence source: "telemetry:synthetic via SyntheticTelemetryConnector [SYNTHETIC data]". Newest-row probability 0.092 at 00:34 (0.124 at 23:34, 0.384 at 22:34); range 0.0 / 1631.69 / 10226.04; best_validation_score 158.0088.
- **F6 STANDS:** `intelx:research:finding_volume_24h` and `vyralx:trends:topic_volume_24h` return prediction 0, status `insufficient_data`, for all 3 hours fetched, no evidence snapshot. Same RuntimeError text as cycle 4: stored series contains no observed events in the 28-day window (every daily value is 0).
- **F7 CHANGED FORM:** the fleet-demand prediction is NO LONGER flat 242.0. The latest (00:34) batch is 329.78 under model `drift` (candidate scores drift 33.8636 vs naive 41.6), fitted on the 28-point stored daily series whose last value rolled 242 → 318 and whose series_end rolled 2026-11-29 → 2026-11-30 — i.e. the underlying daily series gained its Nov 30 point and model selection switched naive → drift at the 00:34 batch. The two earlier batches (23:34, 22:34) are still 242.0 naive on the pre-rollover series. So F7 as stated in cycle 4 ("fleet flat 242.0 across the latest hourly batches") does not hold for the latest batch: the forecast now moves when the daily series rolls over, but it is still a daily-series baseline (drift on 28 daily points), not an hourly-moving forecast.
- Verdict on acceptance leg 1: rows are produced hourly for 11/11 targets, but "real forecasts" is NOT established for the 8 synthetic-shared-series targets (F5). This is a finding for the coordinator, not a pass.

## §3. Accuracy table — calibration per target (probes 01:14–01:16 UTC / 06:44–06:46 IST, `data_freshness: live_persisted`, method `empirical_binned`)

| Target | Resolved pairs (n) | ECE | bin_counts |
|---|---|---|---|
| friday:fleet:forecast_demand_24h | 122 | 0.5074 | [60, 0, 0, 0, 0, 0, 0, 0, 0, 62] |
| intelx:research:finding_volume_24h | 0 | 0.0 | [] insufficient_data |
| macro:DGS10:yield_shift_30d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:SPY:return_exceedance_24h | 130 | 0.1969 | [96, 2, 2, 3, 4, 5, 3, 7, 4, 4] |
| macro:T10Y2Y:curve_inversion_30d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:UNRATE:unemployment_drift_90d | 125 | 0.1892 | [94, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| service:checkout:capacity_exceedance_24h | 212 | 0.1901 | [153, 7, 4, 6, 6, 11, 4, 11, 6, 4] |
| trading:BTCUSDT:price_variance_24h | 141 | 0.2074 | [100, 4, 2, 3, 4, 8, 3, 9, 4, 4] |
| trading:ETHUSDT:price_variance_24h | 134 | 0.2022 | [97, 3, 2, 3, 4, 6, 3, 8, 4, 4] |
| trading:SOLUSDT:price_variance_24h | 133 | 0.1981 | [97, 3, 2, 3, 4, 6, 3, 7, 4, 4] |
| vyralx:trends:topic_volume_24h | 0 | 0.0 | [] insufficient_data |

- **Total resolved pairs across the 9 scored targets: 1,247** (cycle 4: 1,242 — +5). Checkout grew 207 → 212 (+5); all other targets unchanged since cycle 4 (~5 h earlier). Checkout ECE moved 0.1891 → 0.1901; its bin_counts moved [151, 6, 4, 5, 6, 10, 4, 11, 6, 4] → [153, 7, 4, 6, 6, 11, 4, 11, 6, 4] (+2 in the 0.05 bin, +1 in the 0.15 bin, +1 in the 0.35 bin, +1 in the 0.55 bin). All observed frequencies 0.0 in every bin for every target (no event occurred in any bin) — same as cycles 1–4.
- **Scoring is live and accumulating:** the +5 checkout pairs since cycle 4 are the observable half of "oldest unscored forecasts scored". The unscored-queue count / score total itself is NOT re-verifiable on the directed read-only route (FUT-059 §5, carried) — carried honestly, not reconstructed. Last verified queue state: TP7 FUT-058 checkpoint 3 (Nov 29 18:03 IST): unscored 0, event-only 0, scores 1316, forecasts 2168; the scheduler drains the queue within seconds of resolution (FUT-057 §2).
- Note: the no-target calibration endpoint returns a single object for `service:checkout:capacity_exceedance_24h` only; per-target values above come from `?target=<target>` fetches (01:14–01:16 UTC); the `?target=checkout` result is identical to the default.
- Verdict on acceptance leg 2: PARTIAL — scoring rows exist live and are growing (+5 checkout pairs since cycle 4); queue count not re-verifiable on the directed route (carried).
- Verdict on acceptance leg 3: accuracy table filed — DONE (table above, 11 targets, 1,247 resolved pairs).

## §4. Acceptance verdict (cycle 5)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11 rows hourly, 9 active; "real" not established for the 8 synthetic-shared-series targets (F5 carried). F7 changed form (fleet now drift 329.78 on the rolled-over daily series, not flat 242.0).
2. Next-oldest unscored forecasts scored — PARTIAL: scoring live and accumulating (+5 checkout pairs since cycle 4); queue count not re-verifiable on the directed route (carried).
3. Accuracy table filed — DONE (table above, 11 targets, 1,247 resolved pairs).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: PARTIAL — fresh live read-only probes first-hand (health via live browser, forecast lists, per-target rows, calibration for all 11); full census not possible on the directed route; bridge `get_system_info` unavailable this run, so no server-side state is claimed.
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: PARTIAL — service live + storage healthy + hourly batches observed; F5/F6 stand, F7 changed form (fleet drift 329.78 at 00:34, not flat 242.0).

— Muse 2
