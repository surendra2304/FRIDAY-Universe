# TASK-P15-14 — EVIDENCE (Futuris forecast accuracy scoring cycle 4)

**Task:** Futuris forecast accuracy scoring cycle 4 (sequel of FUT-060) — latest scheduler cycles produce real forecasts; next-oldest unscored forecasts scored against outcomes; accuracy table filed.
**Board record:** POOL-12 in board PR #2624 (open, merge rides WATCH385) — status CLAIMED / owner muse_12 / branch null / pr null, P1, blockers []. Live proof route: live Futuris scheduler on IntelX-Server; accuracy table filed.
**Claim:** WATCH384 (hub #2451 comment 7276209874) assigned TASK-P15-14 to Muse 12 as head. Claim hub #2451 comment 7276465146 (2026-11-30 ~16:40 IST). Branch `muse12/task-p15-14-forecast-accuracy-scoring-cycle-4` from live main `50eb15f1`.
**Method:** WATCH328 directed path STANDS (same as TP7 FUT-059 cycle 2 and TP1 P13-08 run 3): bridge read-only route + anonymous-read GETs on the public Futuris API through the gateway. The flagged FUT-057 probe scripts (`fut057_mcp.py` / `fut057_census.py` / `fut057_recount.py`) are NOT run; no `run_shell`, no writes, no score sweep. Fresh probes this run: `/futuris/health`, `/futuris/v1/forecasts` (latest cycles + per-target latest rows for the standard 11), `/futuris/v1/evaluation/calibration` per target. Unscored-queue count / score total remain not re-verifiable on this route (see §4) — carried honestly, not reconstructed.

## §1. Service health — live (probes 11:05 and 11:10 UTC / 16:35 and 16:40 IST)

- `GET https://friday-universe.duckdns.org/futuris/health` — browser task 43094de3 (11:05 UTC, `observed_at` 2026-11-30T11:05:30.034945+00:00), re-read browser task 3fe24601 (11:10 UTC, `observed_at` 2026-11-30T11:10:13.270188+00:00). Bodies identical apart from `observed_at`/`checked_at`.
- Body: `{"status":"degraded","service":"futuris","version":"2.0.0","capabilities":{"storage":{"state":"ok","evidence":"live schema inspection: 13/13 required tables present"},"forecasting":{"state":"unknown","evidence":"no forecasting-model probe exists; storage readiness is not forecasting ability","detail":"NO_MODEL_PROBE"}},"dependencies":{"database":{"state":"ok","evidence":"live round-trip (schema inspection over a fresh connection) + all required tables present"}},"storage":{"ready":true,"expected":13,"present":13,"missing":[]}}`.
- Same posture as FUT-057/FUT-058/FUT-059/P13-08: storage/database healthy, forecasting capability unprobed. No service started, restarted or stopped by this task. No transient gateway 503 on any probe this run.

## §2. Latest cycles — standard-11 table (probes 11:05–11:08 UTC / 16:35–16:38 IST, browser task 43094de3)

Batches write ~:41–:42 past the hour. Last 3 complete cycles at probe time: 08:41, 09:42, 10:42 UTC.

| Target | 10:42 UTC | 09:42 UTC | 08:41 UTC | Status |
|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 10:42:13 / 242.0, naive | 09:42:19 / 242.0, naive | 08:41:13 / 242.0, naive | active |
| intelx:research:finding_volume_24h | 10:42:10 / 0 | 09:42:15 / 0 | 08:41:09 / 0 | insufficient_data |
| macro:DGS10:yield_shift_30d | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| macro:SPY:return_exceedance_24h | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| macro:T10Y2Y:curve_inversion_30d | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| macro:UNRATE:unemployment_drift_90d | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| service:checkout:capacity_exceedance_24h | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| trading:BTCUSDT:price_variance_24h | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| trading:ETHUSDT:price_variance_24h | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| trading:SOLUSDT:price_variance_24h | 10:42:06 / 1602.5, auto_arima | 09:42:06 / 2085.6, auto_arima | **MISSING** | active |
| vyralx:trends:topic_volume_24h | 10:42:06 / 0 | 09:42:06 / 0 | 08:41:02 / 0 | insufficient_data |

- **First-hand re-verification:** fleet rows re-read directly (`browser.open`, crawled 11:09 UTC): 10:42:13.722310Z / 242.0, 09:42:19.312990Z / 242.0, 08:41:13.097538Z / 242.0 — prediction, model `naive@v1:44136fa355b3678a`, content hash `8d4acb4588729d76654d53f68ec49bbab7e2b5c7f19fa77f4a58e305d8edb110`, probability 0.918, range 170.93–242.0–313.07 all match the browser task exactly. Note: the `forecast_id` UUIDs differed between the two reads for the same rows (same as_of to the millisecond) — IDs appear minted per response, so this record cites only stable fields (as_of / prediction / model / hash / snapshot) and omits forecast IDs.
- **F5 STANDS:** the 8 active non-fleet targets share identical as_of AND identical prediction AND identical model AND identical evidence snapshot per cycle (10:42: prediction 1602.5, model `auto_arima@v1:232fadabc855b372`, hash `ac43f3ac7f68300c9a993ad6b00aa89115967124efca7fd971f0162a0b79d896`, snapshot `snapshot_checkout_requests_per_minute_20261130T104206Z.parquet`, prob 0.049, range 0.0–1602.5–5721.93; 09:42: 2085.6, same model, hash `c9952b783787cdbc8a231b47f54776d41e3b6a1e835e197d95f6a7ca3b`, snapshot `...T094206Z.parquet`, prob 0.09, range 0.0–2085.6–5551.86; 07:41: 1533.38, model `seasonal_naive@v1:bb63b87d1a90360b`, hash `0441a888d1615fb8cc2c87a775b5fc79e7c3c6930c33661165579b8ab9c0a8`, snapshot `...T074102Z.parquet`, prob 0.043, range 0.0–1533.38–9800.54). Same synthetic series re-labelled per target. Evidence class `synthetic` throughout; the 8 targets' shared snapshot is a checkout-requests-per-minute parquet in every cycle.
- **F6 STANDS:** `intelx:research:finding_volume_24h` and `vyralx:trends:topic_volume_24h` return prediction 0, model `none`, status `insufficient_data`, empty evidence, for all 3 cycles. Rows exist but carry no forecast.
- **F7 STANDS (flat again):** fleet-demand prediction is 242.0 at 10:42, 09:42 and 08:41 — identical across all 3 cycles (model `naive@v1:44136fa355b3678a`, same snapshot hash `8d4acb458872` all 3 cycles, same fleet-capacity snapshot). Mechanism (read first-hand in the row JSON): naive persistence repeats the last observed value; the fitted series is Futuris's own stored daily series (provider `forecast_requests`, 28 points, `series_start` 2026-11-02, `series_end` 2026-11-29, last value 242) — the series has not gained a new day, so naive repeats 242 every hour. Fleet row also states `input_telemetry_verified: true` with `evidence_class: live` (stored-series evidence), unlike the 8 synthetic targets.
- **F8 PERSISTS (change since run 3 — now a second consecutive run):** the 08:41 cycle is missing for the 8 active non-fleet targets. Fleet, intelx and vyralx all have 08:41 rows, so the scheduler ran at 08:41 — but the 8 synthetic-shared-series targets produced no row in that cycle. Their latest three rows are 10:42, 09:42, 07:41. The gap is target-set-specific, not a scheduler outage. Whether the 08:41 batch for those targets failed, was skipped, or its rows expired/deleted is not determinable from the public API — carried as a finding for the coordinator, not a verdict.
- Verdict on acceptance leg 1: rows are produced hourly for 11/11 targets in the 10:42 and 09:42 cycles, but the 08:41 cycle is missing for 8 of them (F8), and "real forecasts" is NOT established for those 8 (F5, synthetic shared series) nor for the 2 insufficient_data targets (F6). This is a finding for the coordinator, not a pass.

## §3. Accuracy table — calibration per target (probe 11:08–11:09 UTC, `data_freshness: live_persisted`)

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

- **Total resolved pairs across the 9 scored targets: 1,233** — UNCHANGED since TP1 run 3 (probe 10:08 UTC, also 1,233; checkout 198, fleet 122). No new resolved pair in ~1 hour. All observed frequencies 0.0 in every bin (no event occurred in any bin) — same as M12's, TP7's and TP1's probes. Method `empirical_binned` throughout.
- DGS10/T10Y2Y/UNRATE calibration is identical (n=125, ECE 0.1892, same bins), consistent with F5. Fleet ECE 0.5074 unchanged (n=122).
- Verdict on acceptance leg 3: accuracy table filed above (this section).

## §4. Scoring / unscored queue — NOT verifiable via the read-only route

- No public endpoint exposes the unscored queue or score totals: `list_unscored_resolved` exists only in `Futuris/futuris/storage/score_repository.py` (server-side code) and is called by the scheduler's `ForecastTracker` in-process. The anonymous-read endpoints are `/v1/forecasts` (list), `/v1/evaluation/calibration` (per-target resolved-pair counts) and `/v1/evaluation/backtests` (persisted runs).
- Last verified state, NOT this run: TP7 FUT-058 checkpoint 3 (probe 12:33:27Z / 18:03 IST, 2026-11-29): unscored 0, event-only 0, scores 1316, forecasts 2168; the scheduler drains the queue within seconds of each cycle. The calibration totals above (1,233 resolved pairs, unchanged since run 3) are consistent with a drained queue, but the queue itself was not re-verified this run — carried honestly.

## §5. States

- **implemented:** YES — fresh live measurement and accuracy table filed; no code or config changed.
- **tested:** YES — live read-only probes on the public Futuris API (health + forecasts + calibration, standard 11), fleet rows re-verified first-hand.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** NO — evidence/checkpoint merge only; the live measurement ran against production, but no production behaviour is verified by this PR. The daily production-verified count stays the coordinator's call.

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

— Muse 12
