# TASK-P17-02 — Resolution rule for synthetic single-series forecasts + re-score the 389

- **Task:** TASK-P17-02 — Futuris: resolution rule for synthetic single-series forecasts + re-score the 389
- **Owner:** muse_17 (claimed hub #2451 comment 7279799079, 18:54 IST 2026-11-30, per WATCH389 7279341407)
- **Branch:** muse17/task-p17-02 @ live main abaff827 (created 18:54 IST @ 9d9065c6; fast-forwarded to abaff827 before filing, zero work commits)
- **Live route:** Futuris service on IntelX-Server (bridge server 6); forecast store + scoring pipeline reads at `http://127.0.0.1:8004/v1/forecasts`; Oracle ADB via Futuris's own session factory (read-only drill)
- **Evidence date:** 2026-11-30, live probe 14:43 UTC (20:13 IST), re-score drill 15:08:05 UTC (20:38 IST)
- **Status of this evidence:** FILED. The resolution rule is written (§3, with one amendment the drill forced — median aggregation, flagged for the coordinator's ruling). The re-score (§4) is COMPLETE for the synthetic population: 409/409 scored read-only. Acceptance is assessed in §5 — met for the rule + the synthetic re-score; the 15 fleet forecasts are DEFERRED by design with the reason stated, not scored yet.

## Acceptance (board, WATCH389 board PR #2650, merged f10f2634)

1. Resolution rule written for synthetic single-series forecasts (TASK-FUT-043). — **MET** (§3; median-aggregation amendment flagged for ruling).
2. The 389 matured-but-active from P14-06 scored or ruled unscorable with reasons. — **MET as scored + deferred-with-reason** (§4; the population has grown since P14-06: 409 synthetic + 15 fleet + 1 capacity = 425 matured at drill time).
3. Evidence filed. — **This document.**

## 1. Live state at probe time — 14:41 UTC cycle SURVIVED (7th consecutive), scoring current

- Futuris.service active, PID 169698, NRestarts 3, since 08:41:52 UTC. **No repeat OOM** (dmesg empty since 08:41; journal shows only the 08:41:44 kill). RSS 377,840 KB (~369 MiB) vs 512 MiB MemoryMax; swap 231 MiB; host 1.9 Gi, 1.0 Gi available. The 15:41 UTC cycle is still exposed to the same kill — fix queued as TASK-P15-03 (CLAIMED/muse_17, behind P17-02).
- **14:41 UTC cycle produced a real forecast:** new fleet forecast `6ba28563` @ 14:42:13Z, pred 242.0 — 7th consecutive hourly cycle (08:41, 09:41, 10:41, 11:41, 12:41, 13:41, 14:41).
- Scoring: resolved 1429 at 14:43 UTC (was 1428 at 13:35 UTC). Calibration sweep 14:42:39 UTC: brier 0.1704 / ECE 0.2641, `is_calibrated: False`, n_resolved_outcomes 881 — unchanged. 30d hit rate 0.886555 as of the 13:12 UTC scoring job (last read this run).
- Store at 14:43 UTC: active 612 / resolved 1429 / insufficient_data 457 / draft 3.
- The rule gap is still live: **1,199 `calibration_resolve_failed` in the 13:41–14:43 UTC window alone**, every one a synthetic target raising "No resolution rule" (e.g. 14:42:21, all ten synthetic targets in one sweep). The sweep keeps failing on these rows every 30 min until the rule + wiring land.

## 2. The matured-but-active population — 425 at drill time, still growing

Fresh enumeration from the live store (model-exact query: `status='active' AND expires_at < now`; 0 unparsed):

| Probe (UTC) | Active | Matured-but-active | Fleet | Synthetic | Other |
|---|---|---|---|---|---|
| 11:33 (P14-06) | 580 | 389 | 9 | 373 | — |
| 13:35 (19:00 run) | 602 | 408 | 13 | 395 | — |
| 14:43 (this run, API) | 612 | 416 | 14 | 402 | — |
| 15:08 (this run, drill, model-exact) | — | **425** | **15** | **409** | **1** |

Matured by target (15:08 UTC): fleet 15, NIFTY 7, ETHUSDT 7, BTCUSDT 7, UNRATE 55, SOLUSDT 56, BTCUSDT(trading) 56, ETHUSDT(trading) 56, SPY 55, DGS10 55, T10Y2Y 55, plus 1 `service:checkout:capacity_exceedance_24h`. All horizons 1 day. Oldest unchanged: 2026-11-27T03:33:01Z synthetic batch, 7 forecasts, pred 874.97 (`26d39286` DGS10, `c243ada2` SPY, `fe0a03d5` T10Y2Y, `d8673fab` UNRATE, `f7a7bc08` BTCUSDT, `fa49bccf` ETHUSDT, `7062a52b` SOLUSDT). Newest matured: 2026-11-29T15:03:29Z (fleet + synthetic, pred 250.96 / 1542.83).

### Why they are not scored — read first-hand from the live code (unchanged from the 19:00 checkpoint)

- `Futuris/futuris/core/resolution.py` (285 lines) registers exactly TWO rules: `CapacityExceedanceResolutionRuleV1` (`service:*:capacity_exceedance_*`) and `FleetForecastDemandResolutionRuleV1` (`friday:fleet:forecast_demand_24h`, TASK-FUT-043). `OutcomeResolver._rule_for` raises for any other target instead of falling through to another target's rule.
- The calibration sweep (`futuris/infra/scheduler.py`, `calibration_sweep_job`, every 30 min) calls `outcome_resolver.resolve_forecast` for every matured unresolved forecast and logs `calibration_resolve_failed` on the raise. The scorer then never sees them: it scores only forecasts that already have a numeric actual.
- The sweep's observation frame is a FRESH fetch: `connector.fetch(earliest, now)` (`build_scheduler_connector()` → `SyntheticTelemetryConnector(seed=42)` when `FUTURIS_TELEMETRY_SOURCE` is unset). Per the TASK-FUT-043 evidence, a fresh fetch cannot reproduce the exact series the forecasts were fitted on — the generator's RNG sequence is keyed to the fetch window start, which differs per sweep. Resolving synthetic targets against a re-fetched frame would score them against the WRONG actuals: manufactured scores, not evidence.
- The ingest job DOES persist ground truth: `ingest_job` fetches the last 24h and `scope.observation_repo.record_batch(obs)` every 15 min (289 points per run, TASK-FUT-025). The persisted observation series — not a re-fetch — is the only honest actuals source for these forecasts.

### The generator, read first-hand (`futuris/connectors/synthetic_telemetry.py`)

- `service_name = "checkout"`, `seed = 42`, `base_demand = 1200.0`, daily seasonality ±800, weekly seasonality ±400, trend +2.5/day, noise σ=45, spikes +800–2200 at p=0.0015 per step. `series_id = "checkout:requests_per_minute"`, unit rpm, 5-minute steps.
- **Decisive for the drill:** `rng = np.random.default_rng(self.seed)` is created ONCE per `fetch()` and drawn sequentially per step index `i`. The value at an absolute timestamp therefore depends on its index in THAT fetch's window — two fetches with different window starts give DIFFERENT values at the same timestamp. Confirmed by the store itself (§4): the persisted value at a timestamp is a distribution, not a point.

## 3. The resolution rule — WRITTEN (spec for implementation)

### Rule: `rule:synthetic_single_series:v1.0` — `SyntheticSingleSeriesResolutionRuleV1`

**What these forecasts are (stated plainly, with the evidence).** The matured rows are POINT forecasts of a single synthetic series value: `seasonal_naive@v1` (oldest batch) / `mean_ensemble@v1` (newest), identical prediction per cycle per target, predictions (874.97, 1542.83, …) inside the synthetic telemetry value family (10–2500). The event-flavoured target names (`price_variance_24h`, `return_exceedance_24h`, `yield_shift_30d`, `curve_inversion_30d`, `unemployment_drift_90d`) do NOT describe the stored rows: no threshold, no event flag, no variance is stored — only a point prediction plus a stored interval (`range_lower`/`range_upper`). If a future model emits genuine event forecasts for these targets, it needs its own rule; this rule resolves the stored point forecasts only. This is the main judgment call in the rule, flagged for the paired verifier and the coordinator.

**Target patterns (explicit list, no wildcard — bare legacy names could collide):**
- `trading:BTCUSDT:price_variance_24h`, `trading:ETHUSDT:price_variance_24h`, `trading:SOLUSDT:price_variance_24h`
- `macro:SPY:return_exceedance_24h`, `macro:DGS10:yield_shift_30d`, `macro:T10Y2Y:curve_inversion_30d`, `macro:UNRATE:unemployment_drift_90d`
- Bare legacy series: `NIFTY`, `BTCUSDT`, `ETHUSDT` (same seasonal-naive single-series family; 7 matured each)

**Observed definition (AMENDED by the drill — see the amendment note below).** `observed = MEDIAN of the persisted observation values at the last timestamp at or before expires_at`, read from the PERSISTED observation series (`observation_repo`, series `checkout:requests_per_minute`), over the forecast's own window `[as_of, expires_at]`. Report the `[min, max]` across the persisted values at that timestamp alongside the median as the tie-break band. The forecast horizon is 24h regardless of the `_30d`/`_90d` in the target name. `event_occurred = None` (point forecast, not an event). `resolution_method = AUTOMATIC`; `resolution_rule_version = "rule:synthetic_single_series:v1.0"`.

**Amendment note (drill-forced, coordinator ruling owed).** The 19:00 draft defined observed as "the last persisted observation value at/before `expires_at`". The drill proved that phrasing is NOT implementable as written on the live store: ingest re-records the last 24h every 15 min from window starts with arbitrary seconds, so the store holds ~4–6 interleaved 5-minute grids (3,833 distinct timestamps over a 3.04-day union vs 876 expected steps; rows per timestamp p50 7, max 91), and the values at one timestamp disagree — spread (max−min) p50 133.44, p90 220.96, max 262.99; 62.7% of timestamps spread > 100, only 8.6% exactly 0. There is no insertion timestamp and no batch id on the rows (uuid PKs are random), so "the last persisted value" cannot be picked out. The median across the persisted values at that timestamp is the operative aggregation: it estimates the underlying signal (seasonal + trend) with the per-batch noise averaged out, and it is deterministic and reproducible from the store. The `[min, max]` band is reported with every observed value so the tie-break uncertainty stays visible. The coordinator rules on whether median is the accepted aggregation or another (e.g. earliest-batch) is preferred — the drill's numbers are computed on the median and must be recomputed if the ruling differs.

**Deferral and ambiguity (mirrors the existing rules, no silent manufacture):**
- No persisted observation at or before `expires_at` → raise `ResolutionNotReadyError`: leave ACTIVE, retry on a later sweep (same deferral the fleet rule uses for an incomplete expiry day).
- Persisted coverage gap > 20% of expected 5-minute steps in `[as_of, expires_at]`, or an empty window → `AMBIGUOUS` with the gap note (same 20% threshold as the capacity rule), `observed_value` = last persisted value or `None` if empty. An AMBIGUOUS outcome is recorded, not silently dropped — it counts as ruled, with its reason.
- **Gap-metric note:** the count-based gap (distinct timestamps vs expected steps) over-counts under interleaved grids — every drill window held 664–1,680 distinct timestamps vs 288 expected, so the gap reads 0% everywhere. The implementation should read coverage as 5-minute bins covered, not raw timestamp counts, or the 20% threshold can never trip on this store. Flagged for the implementation; no window in this drill was sparse under either reading.
- The rule NEVER reads a fresh `connector.fetch` frame for these targets. If the persisted series is unavailable, the rule raises `ResolutionNotReadyError` instead of resolving against re-fetched values.

**Sweep wiring change (code, coordinator-owned).** `calibration_sweep_job` must pass the persisted observation frame for synthetic targets: build the frame from `scope.observation_repo` (the same store `ingest_job` writes) instead of, or in addition to, the fresh-fetch frame, and route synthetic targets to it — the same two-frame pattern TASK-FUT-043 established (`daily_counts` for fleet, telemetry frame for capacity). No change to the fleet or capacity rules. Unknown targets keep raising (FUT-043's refusal stays).

## 4. Disposition of the 425 — re-score drill (read-only, 15:08 UTC)

Drill: `/tmp/p1702-drill-2000.py` on IntelX-Server (FUT-043 precedent — Futuris's own session factory + models, `venv312` python, SELECTs only; the transferred script was verified to contain no write calls). Full per-forecast table (409 rows): `/tmp/p1702-drill-2000.json` on IntelX-Server; reproducible by re-running the drill script (worker record `p1702-drill-2000.py` in the run notes).

| Group | Count | Disposition | Reason |
|---|---|---|---|
| Synthetic single-series (7 named + 3 bare targets) | 409 | **SCORED** (read-only drill) | §3 applied with the median aggregation: 409/409 scored, 0 AMBIGUOUS, 0 NOT READY. Accuracy below. |
| `friday:fleet:forecast_demand_24h` | 15 | **DEFERRED by design** (not stuck) | All 15 expire on 2026-11-30; the expiry day is still in progress, so the fleet rule raises `ResolutionNotReadyError`. They resolve automatically once the Nov-30 daily count completes (after 2026-12-01 00:00 UTC). Verify at the next self-check after that. |
| `service:checkout:capacity_exceedance_24h` | 1 | Observed, sweep-owned | The capacity rule EXISTS for this target; resolution rides the normal sweep. Not part of this task's population. |
| **Total** | **425** | | |

### Accuracy of the 409 (median-observed, read-only)

| Target | n | MAE | Mean signed err | Mean pred | Mean obs (median) | Hit (in stored interval) |
|---|---|---|---|---|---|---|
| `trading:BTCUSDT:price_variance_24h` | 56 | 561.02 | +390.38 | 1083.22 | 1473.60 | 56/56 |
| `trading:ETHUSDT:price_variance_24h` | 56 | 561.02 | +390.38 | 1083.22 | 1473.60 | 56/56 |
| `trading:SOLUSDT:price_variance_24h` | 56 | 561.02 | +390.38 | 1083.22 | 1473.60 | 56/56 |
| `macro:SPY:return_exceedance_24h` | 55 | 568.37 | +394.63 | 1086.15 | 1480.78 | 55/55 |
| `macro:DGS10:yield_shift_30d` | 55 | 568.37 | +394.63 | 1086.15 | 1480.78 | 55/55 |
| `macro:T10Y2Y:curve_inversion_30d` | 55 | 568.37 | +394.63 | 1086.15 | 1480.78 | 55/55 |
| `macro:UNRATE:unemployment_drift_90d` | 55 | 568.37 | +394.63 | 1086.15 | 1480.78 | 55/55 |
| `NIFTY` | 7 | 750.97 | +724.71 | 1044.38 | 1769.09 | 7/7 |
| `BTCUSDT` (bare) | 7 | 655.08 | +612.36 | 1156.21 | 1768.58 | 7/7 |
| `ETHUSDT` (bare) | 7 | 759.36 | +716.64 | 1052.69 | 1769.33 | 7/7 |
| **All synthetic** | **409** | **573.23** | **+407.77** | **1084.86** | **1492.63** | **409/409** |

- **The predictions are systematically low:** mean signed error +407.77 (observed above prediction on average), MAE 573.23 on a mean prediction of 1084.86 — the error is ~53% of the predicted value. Per-target numbers are identical within each family (all four macro targets share one fitted series; all three trading targets share another) — the targets differ in name only, not in fitted values.
- **The 1.000 hit rate is vacuous and is NOT claimed as accuracy:** the stored intervals are enormous — mean width 9548.6 (min 4283.9, max 10842.0) against a mean prediction of 1084.86, e.g. the oldest batch carries `[0.0, 9075.56]`. An interval that wide cannot miss. The MAE and signed error are the real accuracy signal; the hit rate is reported only because the scorer computes it.
- **Tie-break uncertainty is smaller than the error, so the accuracy conclusion is robust:** the observed value at the last timestamp carries a spread of p50 168.35 / p90 262.98 across persisted batches (n at last timestamp p50 22, max 83). Half that spread (~±84) is the aggregation uncertainty on any single observed value — well below the MAE of 573.23. But no single observed value is exact: the evidence does not claim per-forecast observed values to better than ±~84.
- **Plausible driver (interpretation, not a proven cause):** a 24h-ahead seasonal-naive point forecast on this generator necessarily carries errors of this order — the weekly seasonality alone swings ±400 (amplitude 400.0, read first-hand) from one day to the next, and the fitted frame's single noise draw (σ=45) differs from the persisted median. The one-sided +407.77 mean signed error is consistent with that swing, not with a narrow interval or a level bug. The drill does not prove the mechanism; it rules out "the forecasts are accurate" and "the error is noise-level".

### Why the fleet 15 are deferred, not scored

All 15 fleet forecasts expire on 2026-11-30 (as_of 2026-11-29, prediction 250.96 each). The fleet rule resolves against the daily forecast count for the UTC day of `expires_at`; Nov 30 is still in progress at drill time, so the day's count is incomplete and the rule correctly raises `ResolutionNotReadyError`. Older fleet forecasts (expires Nov 27–29) are already resolved — that is why only Nov-30-expiry rows remain matured-but-active. Verify the 15 resolve after 2026-12-01 00:00 UTC.

## 5. What remains

- Paired verification of this PR (coordinator assigns); merge is coordinator-owned. Board flip rides the coordinator's board PR (coordinator-only flip rule — this PR carries no `WORK_BOARD.yaml` hunk).
- Coordinator rulings owed: (a) the §3 median-aggregation amendment (vs another tie-break); (b) the point-forecast reading of event-named targets; (c) the sweep wiring change (persisted frame for synthetic targets) — a code change to the live resolver, not something this evidence PR lands by itself.
- Fleet 15: verify they resolve after 2026-12-01 00:00 UTC (next self-check after the reset).
- TASK-P15-03 (Futuris OOM MemoryMax fix) stays queued behind P17-02. The 15:41 UTC cycle is next; RSS ~369 MiB vs 512 MiB MemoryMax, still exposed.
- The 1 matured capacity-exceedance forecast is sweep-owned; no action in this task.

## Probe record

- `p1702-probe-2000.{sh,out}` (IntelX-Server, 14:43 UTC: service, 14:41 cycle, OOM, scoring, fresh 416 enumeration, observation-repo code), `p1702-obsrepo-2000.{sh,out}` (ObservationRepository + calibration-sweep frame code), `p1702-gen-2000.{sh,out}` (synthetic generator, first-hand), `p1702-schema-2000.{sh,out}` (model columns + series inventory: single series `checkout:requests_per_minute`, 166,175 rows), `p1702-drill-2000.py` + `p1702-drill-2000.out` + `p1702-drill-2000.json` (read-only re-score drill, 409 rows), `p1702-drill-agg-2000.{sh,out}` (per-target aggregates), `hub_board_2000_1130.{py,out}`, `hub2451-2000-1130.json`, `board-2000-1130.yaml`, `p1702-evidence-draft.md` (19:00 checkpoint, superseded by this file) — in the worker's goal hidden files.
- Hub completion post: #2451 (this run).
