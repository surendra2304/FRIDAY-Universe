# TASK-P13-08 — EVIDENCE (forecast accuracy scoring run 3)

**Task:** Futuris forecast accuracy scoring run 3 — last 3 scheduler cycles + oldest unscored forecasts, evidence filed.
**Board record:** live main `bb8773f2` (blob `e7499d3c`, first-hand): status CLAIMED / owner muse_tp1 / branch null / pr null, P1, blockers []. Acceptance: "Last 3 scheduler cycles verified to have produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed." Live proof route: live Futuris on IntelX-Server; scheduler cycle + outcome reads.
**Claim:** BE 14:48 §A (hub #2451 comment 7274219689) assigned TASK-P13-08 to Muse TP1 (re-slot from silent Muse 12); WATCH382 board PR #2612 flipped it CLAIMED / muse_tp1. Claim hub #2451 comment 7275124091 (2026-11-30 ~15:36 IST). Branch `musetp1/task-p13-08-futuris-scoring-run-3` from main `bb8773f2`.
**Method:** WATCH328 directed path STANDS (same as TP7 FUT-059 cycle 2, PR #2613 open): bridge read-only route + anonymous-read GETs on the public Futuris API through the gateway. The flagged FUT-057 probe scripts (`fut057_mcp.py` / `fut057_census.py` / `fut057_recount.py`) are NOT run; no `run_shell`, no writes, no score sweep. Fresh probes this run: `/futuris/health`, `/futuris/v1/forecasts` (latest cycles + per-target latest rows for the standard 11), `/futuris/v1/evaluation/calibration` per target (accuracy table). Unscored-queue count / score total remain not re-verifiable on this route (see §4) — carried honestly, not reconstructed.

## §1. Service health — live (probe 10:08:06 UTC / 15:38 IST)

- `GET https://friday-universe.duckdns.org/futuris/health` loaded in the live browser (browser task fa059a75, 10:08 UTC, first attempt, no 503 this run — an earlier `browser.open` at ~10:07 UTC got a transient gateway 503, same flapping TP7 saw).
- Body: `{"status":"degraded","service":"futuris","version":"2.0.0","observed_at":"2026-11-30T10:08:06.212463+00:00", capabilities.storage ok "live schema inspection: 13/13 required tables present", capabilities.forecasting "unknown" / "NO_MODEL_PROBE", dependencies.database ok "live round-trip (schema inspection over a fresh connection) + all required tables present", storage ready true, expected 13, present 13, missing []}`.
- Same posture as FUT-057/FUT-058/FUT-059: storage/database healthy, forecasting capability unprobed. No service started, restarted or stopped by this task.

## §2. Latest cycles — standard-11 table (probes 10:08–10:13 UTC / 15:38–15:43 IST, browser task fa059a75; SPY + fleet re-verified first-hand via `browser.open`, crawled 10:15 UTC)

Batches now write ~:41–:42 past the hour. Last 3 complete cycles at probe time: 07:41, 08:41, 09:42 UTC.

| Target | 09:42 UTC | 08:41 UTC | 07:41 UTC | Status |
|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 09:42:19 / 242.0, naive | 08:41:13 / 242.0, naive | 07:41:09 / 242.0, naive | active |
| intelx:research:finding_volume_24h | 09:42:15 / 0 | 08:41:09 / 0 | 07:41:06 / 0 | insufficient_data |
| macro:DGS10:yield_shift_30d | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| macro:SPY:return_exceedance_24h | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| macro:T10Y2Y:curve_inversion_30d | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| macro:UNRATE:unemployment_drift_90d | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| service:checkout:capacity_exceedance_24h | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| trading:BTCUSDT:price_variance_24h | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| trading:ETHUSDT:price_variance_24h | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| trading:SOLUSDT:price_variance_24h | 09:42:06 / 2085.6, auto_arima | **MISSING** | 07:41:02 / 1533.38, seasonal_naive | active |
| vyralx:trends:topic_volume_24h | 09:42:06 / 0 | 08:41:02 / 0 | 07:41:02 / 0 | insufficient_data |

- The 8 targets' third row (limit=3) is the 06:41 cycle (1527.11, seasonal_naive, hash `b4bf467485fe`); SPY limit=5 re-verified first-hand confirms the order 09:42 → 07:41 → 06:41 with no 08:41 row between.
- **F5 STANDS:** the 8 active non-fleet targets share identical as_of AND identical prediction AND identical model AND identical evidence snapshot per cycle (09:42: hash `c9952b783787`, snapshot `snapshot_checkout_requests_per_minute_20261130T094206Z.parquet`; 07:41: hash `0441a888d161`, snapshot `...T074102Z.parquet`). Same synthetic series re-labelled per target. Evidence class `synthetic` throughout; `input_telemetry_verified: false`.
- **F6 STANDS:** `intelx:research:finding_volume_24h` and `vyralx:trends:topic_volume_24h` return prediction 0, status `insufficient_data`, for all 3 cycles. Rows exist but carry no forecast.
- **F7 RECURRED (change since TP7 cycle 2):** fleet-demand prediction is 242.0 at 09:42, 08:41 and 07:41 — identical across all 3 cycles (model `naive@v1:44136fa355b3678a`, same snapshot hash `8d4acb458872` all 3 cycles). TP7 cycle 2 called F7 BROKEN because the value had moved 250.96 → 242.0 between Nov 29 and Nov 30; it is flat again within this run's window. Mechanism (read first-hand in the row JSON): naive persistence repeats the last observed value; the fitted series is Futuris's own stored daily series (provider `forecast_requests`, 28 points, `series_start` 2026-11-02, `series_end` 2026-11-29, last value 242) — the series has not gained a new day, so naive repeats 242 every hour. Correction: the browser task's report transcribed the model as `naive@v1:44136fa435b3678a`; raw JSON read first-hand (`browser.open`, crawled 10:15 UTC) reads `naive@v1:44136fa355b3678a` — same as TP7 cycle 2.
- **F8 — NEW FINDING: the 08:41 cycle is missing for the 8 active non-fleet targets.** Fleet, intelx and vyralx all have 08:41 rows, so the scheduler ran at 08:41 — but the 8 synthetic-shared-series targets produced no row in that cycle. Their latest three rows are 09:42, 07:41, 06:41. The gap is target-set-specific, not a scheduler outage. Whether the 08:41 batch for those targets failed, was skipped, or its rows expired/deleted is not determinable from the public API — carried as a finding for the coordinator, not a verdict.
- Verdict on acceptance leg 1: rows are produced hourly for 11/11 targets in the 09:42 and 07:41 cycles, but the 08:41 cycle is missing for 8 of them (F8), and "real forecasts" is NOT established for those 8 (F5, synthetic shared series) nor for the 2 insufficient_data targets (F6). This is a finding for the coordinator, not a pass.

## §3. Accuracy table — calibration per target (probe 10:08–10:13 UTC, `data_freshness: live_persisted`)

| Target | Resolved pairs (n) | ECE | bin_counts |
|---|---|---|---|
| friday:fleet:forecast_demand_24h | 122 | 0.5074 | [60,0,0,0,0,0,0,0,0,62] |
| intelx:research:finding_volume_24h | 0 | 0.0 | [] insufficient_data |
| macro:DGS10:yield_shift_30d | 125 | 0.1892 | [94,2,2,3,4,3,3,6,4,4] |
| macro:SPY:return_exceedance_24h | 130 | 0.1969 | [96,2,2,3,4,5,3,7,4,4] |
| macro:T10Y2Y:curve_inversion_30d | 125 | 0.1892 | [94,2,2,3,4,3,3,6,4,4] |
| macro:UNRATE:unemployment_drift_90d | 125 | 0.1892 | [94,2,2,3,4,3,3,6,4,4] |
| service:checkout:capacity_exceedance_24h | 198 | 0.1803 | [147,5,4,5,6,10,3,10,4,4] |
| trading:BTCUSDT:price_variance_24h | 141 | 0.2074 | [100,4,2,3,4,8,3,9,4,4] |
| trading:ETHUSDT:price_variance_24h | 134 | 0.2022 | [97,3,2,3,4,6,3,8,4,4] |
| trading:SOLUSDT:price_variance_24h | 133 | 0.1981 | [97,3,2,3,4,6,3,7,4,4] |
| vyralx:trends:topic_volume_24h | 0 | 0.0 | [] insufficient_data |

- **Total resolved pairs across the 9 scored targets: 1,233** (was 1,232 at TP7 cycle 2, probe 09:48 UTC — +1 in ~25 min, all of it checkout 197 → 198). All observed frequencies 0.0 in every bin (no event occurred in any bin) — same as M12's and TP7's probes.
- DGS10/T10Y2Y/UNRATE calibration is identical (n=125, ECE 0.1892, same bins), consistent with F5. Fleet ECE 0.5074 unchanged (n=122).
- Verdict on acceptance leg 3: accuracy table filed above (this section).

## §4. Scoring / unscored queue — NOT verifiable via the read-only route

- No public endpoint exposes the unscored queue or score totals: `list_unscored_resolved` exists only in `Futuris/futuris/storage/score_repository.py` (server-side code) and is called by the scheduler's `ForecastTracker` in-process. The anonymous-read endpoints are `/v1/forecasts` (list), `/v1/evaluation/calibration` (per-target resolved-pair counts) and `/v1/evaluation/backtests` (persisted runs).
- Last verified state, NOT this run: TP7 FUT-058 checkpoint 3 (probe 12:33:27Z / 18:03 IST, 2026-11-29): unscored 0, event-only 0, scores 1316, forecasts 2168; the scheduler drains the queue within seconds of resolution (FUT-057 §2).
- Scoring is live and accumulating: checkout resolved pairs grew 169 → 197 (M12 Nov 29 ~13:03Z → TP7 Nov 30 09:48 UTC) → 198 (this run, 10:08–10:13 UTC). This is the observable half of "oldest unscored forecasts scored". The unscored-queue count / score total itself is NOT re-verifiable on the directed read-only route — carried honestly, not reconstructed. If the coordinator needs a fresh unscored count / score total, that requires the `run_shell` census leg under clearance 7200564540 — which this run is directed NOT to use in its flagged-script form.

## Acceptance verdict (run 3, TP1)

1. Last 3 scheduler cycles produce real forecasts — PARTIAL: 11/11 rows in the 09:42 and 07:41 cycles, 08:41 missing for 8 targets (F8, new); "real" not established for the 8 synthetic-shared-series targets (F5 carried) nor the 2 insufficient_data targets (F6 carried); fleet flat at 242.0 across all 3 cycles (F7 recurred).
2. Oldest unscored forecasts scored — PARTIAL: scoring live and accumulating (+1 checkout pair since TP7 cycle 2 ~25 min earlier); queue count not re-verifiable on the directed route (carried).
3. Accuracy table filed — DONE (table above, 11 targets, 1,233 resolved pairs).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: PARTIAL — fresh live read-only probes first-hand (health via live browser, forecast lists, per-target rows, calibration for all 11; SPY limit=5 + fleet limit=3 re-verified first-hand via `browser.open`); full census not possible on the directed route.
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: PARTIAL — service live + storage healthy + hourly batches observed; F5/F6 findings stand, F7 recurred, F8 new (08:41 gap for 8 targets).

— Muse TP1
