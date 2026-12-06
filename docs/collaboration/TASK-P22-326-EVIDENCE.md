# TASK-P22-326 — EVIDENCE (Futuris forecast accuracy scoring cycle 36)

**Task:** Futuris: forecast accuracy scoring cycle 36 — verify latest scheduler cycles produce real forecasts + score next-oldest unscored forecasts; accuracy table filed.
**Board record:** NOT on live main at claim time — live board (blob `60fa4aae`) tops at TASK-P22-323; P22-324..333 ride coordinator board PRs (#32 #3197 shipped, #33 owed). No repo code mention (code search 0 results), no prior evidence file. Assignment is coordinator-direct via WATCH514 §4; board flip to CLAIMED/muse_11 rides board PR #33.
**Claim:** hub #2776 comment 7355562316 (2026-12-03 00:33:43 IST). Assignment: WATCH514 §4 (hub #2776 comment 7355402054, ~00:37 IST) — Muse 11 → TASK-P22-326 (Futuris cycle 36). CLAIM NOW.
**Branch:** `muse11/task-p22-326-futuris-cycle-36` from main `5d54d7ab` (pushed, read-back verified).
**Method:** live census + sweep on IntelX-Server (bridge server 6) via bridge `run_shell` (M11 TASK-FUT-050/053 method; owner-approved run_shell per 2026-11-26 directive §5), plus anonymous-read GETs on the public Futuris API through the gateway (`/futuris/health`, `/futuris/v1/forecasts`, `/futuris/v1/evaluation/calibration` per target). Census is read-only (rollback, no rows written); sweep writes score rows only if unscored exist (idempotent). No service started, restarted or stopped by this task.

## §0. Live route — bridge status (this run)

- Bridge `get_system_info` (~00:31 IST): Oracle Server 1 ONLINE, Oracle Server 2 ONLINE (10.0.0.120), workspace `/opt/friday_universe`, server git main @ `0d3e7a4e`, laptop_bridge READY. Gateway `https://friday-universe.duckdns.org`.
- Futuris service: `Futuris.service` (capital F) active running — PID 230899, `uvicorn futuris.api.app:app --host 0.0.0.0 --port 8004`, started 06:59, 7:43 CPU time. NOTE: lowercase `futuris` is not a unit name — an early `systemctl is-active futuris` read "inactive" and was wrong; corrected first-hand. `IntelX.service` also active running.
- Scripts: `/tmp/fut326_census.py` + `/tmp/fut326_sweep.py` (+ launchers) adapted from M11 TASK-FUT-053, uploaded via base64 run_shell, sha256-verified on landing. Prior server state: last Futuris census on the server was FUT-058/059 (Nov 29 15:18); no cycle-35 run left files on the server.

## §1. Service health — live, public API (probe 00:34–00:35 IST)

- `GET /futuris/health` returned JSON, HTTP 200 (live browser; an earlier `browser.open` text fetch returned 503 — transient fetch-path failure, live browser 200 governs).
- Body: `{"status":"degraded","service":"futuris","agent":"futuris","evidence_class":"capability_report","observed_at":"2026-12-02T19:04:57.079955+00:00","version":"2.0.0","capabilities":{"storage":{"state":"ok","evidence":"live schema inspection: 13/13 required tables present"},"forecasting":{"state":"unknown","evidence":"no forecasting-model probe exists; storage readiness is not forecasting ability","detail":"NO_MODEL_PROBE"}},"dependencies":{"database":{"state":"ok","evidence":"live round-trip (schema inspection over a fresh connection) + all required tables present"}},"storage":{"ready":true,"expected":13,"present":13,"missing":[],"error":null}}`.
- Same posture as FUT-057/058/059/060: storage/database healthy, forecasting capability unprobed.

## §2. Latest cycle — scheduler production + public list (probes 00:35–00:41 IST)

**DB-side (census/sweep, server 6):** forecasts by as_of hour (UTC, last 8h): 11:11, 12:11, 13:13, 14:11, 15:11, 16:11, 17:11, 18:11. Last 3 cycles (16/17/18 UTC) 11 rows each — PASS. Hour 13 has 13 rows (2 one-offs).

**Public list (`GET /futuris/v1/forecasts`, 00:35 IST):** 52 entries, batches 13:59–18:59 UTC Dec 2, 9 distinct targets visible. Newest per target:

| Target | as_of UTC | Prediction | Model | Status | Evidence |
|---|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 18:59:52 | 344.2962962962963 | drift@v1:44136fa355b3678a | active | live |
| macro:DGS10:yield_shift_30d | 18:59:41 | 785.17 | mean_ensemble@v1:ec8e91c0496d0114 | active | synthetic |
| trading:BTCUSDT:price_variance_24h | 18:59:41 | 785.17 | mean_ensemble | active | synthetic |
| trading:ETHUSDT:price_variance_24h | 18:59:41 | 785.17 | mean_ensemble | active | synthetic |
| trading:SOLUSDT:price_variance_24h | 18:59:41 | 785.17 | mean_ensemble | active | synthetic |
| macro:SPY:return_exceedance_24h | 18:59:41 | 785.17 | mean_ensemble | active | synthetic |
| service:checkout:capacity_exceedance_24h | 18:59:41 | 785.17 | mean_ensemble | active | synthetic |
| macro:T10Y2Y:curve_inversion_30d | 17:59:41 | 901.53 | mean_ensemble | active | synthetic |
| macro:UNRATE:unemployment_drift_90d | 17:59:41 | 901.53 | mean_ensemble | active | synthetic |

- Newest fleet row in full: forecast `dccff5b6-b186-407d-b05b-795684f4e3f6`, prediction 344.2962962962963, range 270.47 / 344.30 / 418.12, probability 1.0, confidence "low", model `drift@v1:44136fa355b3678a`, evidence_class "live".
- **F7 CHANGED FORM:** fleet prediction moved 242.0 (flat across Nov 30, model `naive`) → 344.30, model changed `naive` → `drift`. The fleet forecast now moves; it is no longer a flat daily baseline. Whether the drift model tracks the underlying series hour to hour is not established from one batch — carried as an open check for the next cycle.
- **F5 STANDS:** the 7 synthetic targets in the 18:59 batch share identical prediction (785.17), identical model (`mean_ensemble@v1:ec8e91c0496d0114`) and identical range (0.0–10517.05): one synthetic series re-labelled per target. Hourly shared predictions move (13:59 1287.35 seasonal_naive, 14:59 885.66, 15:59 1125.04 with auto_arima for SOLUSDT, 16:59 1038.18, 17:59 901.53, 18:59 785.17) but stay identical across targets per hour. All synthetic entries state `input_telemetry_verified: false`, `evidence_class: synthetic`, `prediction_is_not_authorization: true`.
- **F6 STANDS:** `intelx:research:finding_volume_24h` and `vyralx:trends:topic_volume_24h` return no rows on the public list and calibration `insufficient_data` (sample_count 0, §5).
- **List-vs-DB gap (noted, not a scheduler gap):** the 18:59 public batch has 7 entries — T10Y2Y and UNRATE absent, newest 17:59 — while the DB shows 11 rows at hour 18. The list endpoint surfaces the 9 active targets only (52 = 6h × 9 − 2 missing at 18:59); the DB count is authoritative for scheduler production.
- Verdict on acceptance leg 1: PARTIAL — 11/11 rows hourly for 8 hours (DB), 9 active on the public list, fleet now moving (F7 changed form); "real" not established for the synthetic-shared-series targets (F5).

## §3. Census — scoring queue is empty, scoring is current (probe 19:07:55 UTC / 00:37:55 IST)

- Census (`/tmp/fut326_census.py`, read-only): **unscored 0**, event-only 0, **scores_total 1652**, **forecasts_total 3210**. Newest score: scored 19:00:08Z, resolved 19:00:04Z, target `service:checkout:capacity_exceedance_24h` — ~8 minutes before the probe. The scheduler drains the queue within minutes of resolution.
- vs FUT-053 (Nov 28 12:51 UTC): scores 1276 → 1652 (+376); forecasts 1909 → 3210 (+1301). Fit budget 256 MB (cap stands).
- Windows:

| Window | all n / MAE / mean pct / hit | live (fleet) n / MAE / hit | synthetic n / MAE / hit |
|---|---|---|---|
| since FUT-050 probe | 282 / 658.83 / 61.16% / 0.8369 | 90 / 66.78 / 0.4889 | 192 / 936.35 / 1.0 |
| since FUT-053 probe | 280 / 646.38 / 61.07% / 0.8357 | 90 / 66.78 / 0.4889 | 190 / 920.93 / 1.0 |
| 24h | 69 / 775.82 / 132.61% / 0.6667 | 23 / 90.0 / 0.0 | 46 / 1118.73 / 1.0 |
| 72h | 209 / 596.44 / 71.16% / 0.7799 | 69 / 79.01 / 0.3333 | 140 / 851.46 / 0.7799 |

- Live fleet hit rate is 0.0 over the last 24h (23 rows) and 0.3333 over 72h — the same overconfidence the tracker verdict names (§4). Synthetic hit rate stays 1.0 (wide intervals).
- **Newest-rows ordering anomaly (flagged, cause not established):** the 6 newest rows by resolved_at share prediction 1455.38 / observed 249.42, with resolved_at `2026-12-03T02:00:00Z` (~7h AFTER the probe) but scored_at `2026-12-02T02:45Z` (~16h BEFORE the probe). A score timestamped before its row's resolution time is not explained by the data on hand; noted for the coordinator, not claimed as an error.

## §4. Sweep — nothing to score; tracker verdicts (probe 19:08:33 UTC / 00:38:33 IST)

- Sweep (`/tmp/fut326_sweep.py`): scoring considered 0, scored 0, skipped 0 — queue empty, **nothing written**; scores_total_after 1652 (unchanged). Idempotent no-op verified.
- Overall tracker report (`live_forecast_vs_actual`, n=1652): MAE 815.05, RMSE 968.54, nominal 0.8, coverage_80 1.0, coverage gap +0.2, mean interval width 8038.76, Winkler_80 9640.92, mean pct error 57.66%. Verdict **"underconfident"**. Rolling 30d hit rate 0.888015 (n=1652). By nominal level: 0.80 n=1043 coverage 1.0; 0.90 n=609 coverage 0.696223.
- Live fleet-only report (n=229): MAE 1185.17, RMSE 1506.39, nominal 0.9, **coverage_90 0.19214** (gap −0.70786), mean interval width 113.33, Winkler_90 22758.05, mean pct error 64.10%. Verdict **"overconfident"**. Rolling 30d hit 0.19214. (FUT-053: live n=139, coverage_90 0.0, MAE 1909.31 — coverage has improved from 0.0 to 0.19 but the 90% intervals still cover under a fifth of outcomes.)
- By-target (tracker, all-time): checkout n=279 MAE 917.09; fleet n=229 MAE 1185.17; trading BTC n=169 MAE 692.71; trading ETH n=162 MAE 706.33; trading SOL n=161 MAE 707.15; SPY n=158 MAE 717.17; DGS10/T10Y2Y/UNRATE n=153 each MAE 725.23 (identical — shared-scores signature, same as §5); legacy BTCUSDT n=10, ETHUSDT n=9, NIFTY n=10, "my portfolio" n=4, "what should i watch in indian markets" n=1, fleet:api:request_rate n=1.
- Target distribution: 24h — checkout 25, fleet 23, other 7 targets 3 each (total 69); 72h — checkout 77, fleet 69, other 7 targets 9 each (total 209). Matches the census windows exactly.
- Verdict on acceptance leg 2: DONE (vacuously) — queue 0, newest score 8 min before probe; sweep considered 0 / scored 0. Scoring is live and current; the "next batch" is empty because the scheduler scores within minutes.

## §5. Accuracy table — calibration per target (probes 00:39–00:41 IST, `data_freshness: live_persisted`, method `empirical_binned`)

| Target | Resolved pairs (n) | ECE | bin_counts |
|---|---|---|---|
| friday:fleet:forecast_demand_24h | 122 | 0.5074 | [60, 0, 0, 0, 0, 0, 0, 0, 0, 62] |
| intelx:research:finding_volume_24h | 0 | 0.0 | [] insufficient_data |
| macro:DGS10:yield_shift_30d | 141 | 0.1734 | [110, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:SPY:return_exceedance_24h | 146 | 0.1808 | [112, 2, 2, 3, 4, 5, 3, 7, 4, 4] |
| macro:T10Y2Y:curve_inversion_30d | 141 | 0.1734 | [110, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| macro:UNRATE:unemployment_drift_90d | 141 | 0.1734 | [110, 2, 2, 3, 4, 3, 3, 6, 4, 4] |
| service:checkout:capacity_exceedance_24h | 267 | 0.2051 | [189, 8, 6, 7, 7, 12, 7, 13, 10, 8] |
| trading:BTCUSDT:price_variance_24h | 157 | 0.1914 | [116, 4, 2, 3, 4, 8, 3, 9, 4, 4] |
| trading:ETHUSDT:price_variance_24h | 150 | 0.186 | [113, 3, 2, 3, 4, 6, 3, 8, 4, 4] |
| trading:SOLUSDT:price_variance_24h | 149 | 0.1822 | [113, 3, 2, 3, 4, 6, 3, 7, 4, 4] |
| vyralx:trends:topic_volume_24h | 0 | 0.0 | [] insufficient_data |

- **Total resolved pairs across the 9 scored targets: 1,414** (cycle 3: 1,239 — +175). Checkout grew 197 → 204 → 267 (+63 since cycle 3); fleet 122 unchanged since cycle 3. All observed frequencies 0.0 in every bin for every target (no event occurred in any bin) — same as cycles 1–3.
- DGS10 / T10Y2Y / UNRATE return identical n, ECE and bin_counts — the shared-scores signature (same underlying scores re-labelled per target), consistent with F5.
- Counting note (honest, not reconciled by fiat): the calibration endpoint's per-target n (fleet 122, checkout 267) differs from the tracker's by_target n (fleet 229, checkout 279) — different counting methods/filters over the same live store. Both are live-persisted; both are reported.
- Verdict on acceptance leg 3: DONE — accuracy table filed (11 targets, 1,414 resolved pairs).

## §6. Acceptance verdict (cycle 36)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11 rows hourly for 8 hours (DB), 9 active on the public list; fleet now moves (drift model, 344.30) — F7 changed form, no longer flat; "real" not established for the synthetic-shared-series targets (F5 carried).
2. Next-oldest unscored forecasts scored — DONE (vacuously): queue 0, newest score 8 min before probe; sweep considered 0 / scored 0. Scoring is live and current.
3. Accuracy table filed — DONE (table above, 11 targets, 1,414 resolved pairs).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: PARTIAL — fresh live probes first-hand (bridge census + sweep on IntelX-Server; gateway health, forecasts list, per-target calibration via live browser).
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: PARTIAL — service live + storage healthy + hourly batches observed; F5/F6 stand, F7 changed form (fleet moving, drift model); live fleet 90% intervals cover only 19% of outcomes (overconfident); newest-rows ordering anomaly flagged in §3.

— Muse 11
