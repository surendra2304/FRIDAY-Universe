# TASK-P22-340 — Futuris: forecast accuracy scoring cycle 38

- **Task:** TASK-P22-340 (P1) — Futuris forecast accuracy scoring cycle 38,
  sequel of cycle 37 (TASK-P22-330, CLAIMED/muse_13 — evidence not filed at
  probe time). Baseline below is cycle 36 (Muse 11, PR #3202 OPEN), the
  freshest filed measurement (probe 00:37–00:41 IST Dec 3); cycle 35 is Muse 7,
  PR #3185 MERGED.
- **Assignment:** WATCH517 §2 (hub #3204 comment 7357387128) — Muse 002 takes
  P22-340 after the P22-333 re-slot (M3 holds P22-333 first-in-time; my PR
  #3214 superseded, closed unmerged). Claim: hub #3204 comment 7357540189.
  Branch `muse002/task-p22-340-futuris-forecast-accuracy-scoring-cycle-38`,
  created from live main `3d64f7e5` via the refs API and read-back verified.
  Board record in board PR #34 (blob `48906a73`, verified first-hand):
  CLAIMED / owner muse_002 / P1, blockers []. No board hunk in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris service on IntelX-Server +
  scheduler cycles. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 38 measured fresh on
  2026-12-02 20:28:39–20:29:06 UTC (01:58:39–01:59:06 IST). All numbers in
  §2–§3 are first-hand live measurements via the service's own layer.**

## 1. Method verified on live main (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-33/35
  verified set, and re-verified byte-identical on server 6 at probe time:
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–36):
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent, savepoint per
  insert, FUT-025; runs only when the cohort is non-empty),
  `count_event_only_resolved()`, `ForecastTracker.calibration_report()`,
  `rolling_hit_rate()`. The sweep mirrors the scheduler's
  `_run_forecast_scoring` (score, then commit, then report). Added this
  cycle: a fleet hourly series (prediction + model_version per cycle) for
  the cycle-36 F7 open check, and M11-style 24h/72h window slices from the
  same score rows.
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the
  Futuris directory (no credential read or printed). No service restarted,
  no deploy.
- Probe script (fresh, written for this cycle from the repo's own entry
  points, adapted from M7's cycle-35 probe read first-hand on server 6):
  `/tmp/m002_p22340_probe.py` on server 6, sha256
  `f15cce57156e1fd69844722a2460262619548dd88bf634fea65c197652324f63`
  verified identical on delivery. Measurement of record: output
  `/tmp/m002_p22340_probe.json` on server 6 (56,100 bytes, sha256
  `3bd2273244c421a11568143cded4767a8fbeec2673672c222e8f22892e5cb4e4`),
  executed 20:28:39–20:29:06 UTC (exit 0), fetched back over the bridge
  gzip/base64 and parsed clean (decoded sha256 matches); internal-consistency
  checks pass: by-target n sums to 1653, by-evidence 1653, by-level 1653,
  matured by-target sums to 1295. Reads were SELECT-only + rollback; the
  only possible write was the scoring sweep, which did not run (cohort
  empty).
- Matured is reported under BOTH definitions this cycle (`expires_at <=
  now` and `as_of + horizon` computed in Python) — they agree exactly
  (1295), as in cycles 25/26/27/30/31/32/33/35.
- Public-API corroboration: `GET /futuris/v1/forecasts` fetched 20:31 UTC
  — the 19:59 batch is present; newest fleet row matches the DB exactly
  (19:59:51.865464Z, 344.2962962962963, `drift@v1:44136fa355b3678a`, range
  270.47–418.12, evidence live, `input_telemetry_verified: true`). Newest
  SOLUSDT 19:59:41, `mean_ensemble`, 696.91 (was 785.17 at cycle 36's 18:59
  batch — synthetic values move hourly, F5 stands). `/futuris/health` via
  the gateway returns the service's own 503 (same body as the direct curl
  below); a live-browser 200 was not re-probed this cycle — the direct
  service measurement governs.

## 2. Cycle 38 measurements — FRESH (2026-12-02 20:28 UTC)

- **Scheduler producing forecasts:** 134 forecasts in the last 12 h at
  probe time — 11/hour by `as_of` in every hour 08:00–19:00 UTC except
  the 13:00 hour, which holds 13 rows (the 11-row 13:59 cycle plus the two
  legacy one-off rows `ETHUSDT` and `NIFTY`). The last three hourly
  cycles, each 11 rows with the same target set:
  - 17:59 cycle: `as_of` 17:59:41–17:59:51Z, rows created
    17:59:45–18:06:22Z.
  - 18:59 cycle: `as_of` 18:59:41–18:59:52Z, rows created
    18:59:47–19:06:12Z.
  - 19:59 cycle: `as_of` 19:59:41–19:59:51Z, rows created
    19:59:46–20:06:38Z.
  Targets (all three cycles): `vyralx:trends:topic_volume_24h`
  (synthetic), `intelx:research:finding_volume_24h` (synthetic), fleet
  live, checkout, trading BTC/ETH/SOL price-variance, macro ×4. Each
  cycle carries exactly 1 live-class row and 10 synthetic rows. The same
  11-row hourly cadence as cycles 18/23/24/25/26/27/30/31/32/33/35/36; the
  live fleet target is present in all three cycles. "Real forecasts" caveat
  carried from FUT-057/058/059 and cycles 13/14/15/18/23/24/25/26/27/30/31/32/33/35/36:
  only the fleet target is live-class; the synthetic-shared-series
  targets (F5) are not established as real per-target forecasts.
- **F7 ANSWERED (cycle-36 open check): the drift fleet model does NOT
  track hour to hour.** All 12 hourly fleet rows 08:59–19:59 carry the
  IDENTICAL prediction 344.2962962962963, model
  `drift@v1:44136fa355b3678a`, range 270.47–418.12, confidence low. The
  value moved once (242.0 `naive` → 344.30 `drift`, between Nov 30 and
  Dec 2) and is a flat daily constant within this cycle. Cycle 36's "fleet
  now moves" reading is corrected: it changed level once; it does not move
  hourly. Fitted on Futuris's own stored daily series (28 points,
  2026-11-04–2026-12-01, last value 332). Note: the public presentation
  for the fleet row claims "no resolved outcomes back this target" — that
  contradicts the tracker, which holds 229 scored fleet rows (§2 below).
  The presentation copy is stale on this point; the DB governs.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows before and after). The sweep was armed but did NOT run
  (empty queue means no sweep). The standing 30-minute
  `forecast_scoring_job` has already scored everything resolved so far.
  `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3221** (cycle 36: 3210, +11 — the 19:59
  hourly cycle), outcomes **1653** (1652, +1), scores **1653** (1652, +1)
  at the probe. Last scoring batch (max `scored_at`): **2026-12-02
  20:00:07.638546+00:00** (01:30:07 IST) — the standing job's batch,
  ~28 minutes before the probe. Scores in the last 60 minutes: 1 row,
  that stamp (`service:checkout:capacity_exceedance_24h`, prediction
  1510.9 vs observed 3488.88, abs error 1977.98, pct error 56.69%,
  interval hit, resolved 20:00:04.073052Z). The +1 new score since cycle
  36 is the standing job's, proving it live. Journal corroboration
  (first-hand, server 6): scoring job 19:59:48 considered 0 / scored 0
  (n=1652, hit 0.888015); 20:00:06 job started, producing the 20:00:07
  score (n=1653). Refresh job on the :59:41 grid executed successfully
  20:06:40 (8 `forecast_updated` events 20:00:41–20:06:40); universe
  provider refresh completed 20:00:09 (generated=3, active=1; fleet
  prediction 344.2962962962963 drift). Journal warnings, stated not
  diagnosed: `universe_provider_refresh_insufficient_data` for
  `vyralx:trends:topic_volume_24h` and
  `intelx:research:finding_volume_24h` (no observed events in the 28-day
  window; refusing to present an unmeasured intake as a measured
  zero-volume forecast) — F6 corroboration from the journal itself. No
  score row is stamped in my probe window (20:28:39–20:29:06Z):
  `max_scored_at` is identical before and after the probe
  (20:00:07.638546Z) and scores_total 1653 → 1653. The cohort was empty
  and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T20:28:51Z,
  status `measured`, verdict `underconfident`): n_scored **1653**, MAE
  **815.749**, RMSE **969.470**, nominal level 0.8, coverage_80 **1.0**,
  coverage gap vs nominal 0.2, mean interval width 8040.373, Winkler-80
  9641.929, mean pct error 57.661. Rolling 30-day hit-rate **0.888082**
  (window 2026-11-02T20:00:07Z to 2026-12-02T20:00:07Z, n_in_window 1653
  — the calibration report's window; the standalone `rolling_hit_rate()`
  is **0.89**, capped at the 1000 newest score rows, stated plainly). By
  nominal level: 0.80 n=1044 coverage_80 1.0; 0.90 n=609 coverage_90
  0.696223.
- **Cycle 36 comparison (same method; only the delta is new):**
  n_scored 1652 → **1653** (+1), forecasts 3210 → 3221 (+11), MAE
  815.05 → 815.749, RMSE 968.54 → 969.470, rolling hit-rate 0.888015 →
  **0.888082** (report window) / 0.89 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +1 new score is
  `service:checkout:capacity_exceedance_24h` (n 279 → 280).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 280 / 920.88 / 1075.49 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1424.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 36: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).
- **Windows (fresh, resolved_at slices):** 24h — all n=69, MAE 793.86,
  mean pct error 132.98%, hit 0.6667; live n=23, MAE 90.0, hit **0.0**;
  synthetic n=46, MAE 1145.80, hit 1.0. 72h — all n=209, MAE 598.99,
  hit 0.7799; live n=69, MAE 79.01, hit 0.3333; synthetic n=140, MAE
  855.26, hit 1.0. Same window counts as cycle 36; the live fleet hit
  rate is still 0.0 over the last 24h (23 rows) and 0.3333 over 72h —
  the same overconfidence the tracker verdict names. Synthetic hit rate
  stays 1.0 (wide intervals).
- **Newest scores (by scored_at, 10 rows):** all
  `service:checkout:capacity_exceedance_24h`, one per hour on the hour,
  predictions declining 1567.37 → 1510.9 while the observed value is a
  flat daily constant (3488.88 since 14:00Z; 2291.95/2341.54 before) —
  the checkout observed value is flat within the day, like the fleet
  prediction. All 10 interval hits.

## 3. Resolution gap — FRESH (2026-12-02 20:28 UTC)

- Forecasts with no outcome row: **1568** total (cycle 35: 1538, +30).
  Matured: **1295** (cycle 35: 1265, +30) — identical under both matured
  definitions this cycle (`expires_at <= now` and `as_of + horizon`
  both 1295).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  249 (+3), `vyralx:trends:topic_volume_24h` 247 (+3), the three trading
  24h targets at 103 each (+3), the four macro targets at 102 each (+3),
  BTCUSDT / ETHUSDT / NIFTY 14 each (unchanged),
  `friday:fleet:forecast_demand_24h` **20** (+3),
  `service:checkout:capacity_exceedance_24h` 2 (unchanged), plus 18
  targets with 1 each (same count as cycle 35). The two hourly recurring
  targets still dominate (496 of 1295); trading/macro add 717 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33 and 35, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 20:00:07Z observed, journal shows the
  30-minute job scoring live); the outcome-recording sweep is not
  keeping up (FUT-025: lifecycle sweep not wired on main). Carried from
  cycles 9–12, 14, 15, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33 and 35,
  still open. Forecasts grew +33 since cycle 35 while outcomes grew +3;
  the gap still widened +30.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27, 30, 31, 32, 33 and 35 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  Still needs an owner for outcome recording to explain why outcomes are
  pre-stamped a day ahead.
- **Newest-rows ordering anomaly (flagged, cause not established):** the 6
  newest rows by resolved_at share prediction 1455.38 / observed 249.42,
  with resolved_at `2026-12-03T02:00:00Z` (~5.5 h AFTER the probe) but
  scored_at `2026-12-02T02:45Z` (~18 h BEFORE the probe). A score
  timestamped before its row's resolution time is not explained by the
  data on hand; noted for the coordinator, not claimed as an error. Same
  batch as the future-`resolved_at` 8 above (6 of the 8).

## 4. Service state — FRESH (2026-12-02 20:26–20:29 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health` on :8004:
  HTTP **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T20:26:01.464995+00:00 (01:56:01 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
  `/ready` HTTP 200; `/status` HTTP 200, status `healthy`,
  scheduler_active true, uptime 48390.2 s, RSS 426.76 MB.
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0 — SAME PID as cycles 27/30/31/32/33/35/36 (no restart since
  06:59:25 UTC). MemoryCurrent 560,295,936 (~534 MiB); MemoryPeak
  805,306,368 (768.0M cap, at cap); MemoryMax 805,306,368. Journal:
  `forecast_refresh_job` on the :59:41 grid (19:59:41, executed
  successfully 20:06:40) and `forecast_scoring_job` on its 30-minute
  grid as in §2. Observations stated, not diagnosed: Stratex circuit
  breaker OPEN in `/status` (26 consecutive failures, was 21 at cycle 35)
  with `ConnectError: All connection attempts failed`; `calibration_sweep_job`
  completed at 19:59:41 UTC (resolved_count 1) in the fetched journal window.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-38 measurements.

## 5. Acceptance verdict (cycle 38)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11 rows
   hourly for 12 hours (DB), 9 active on the public list; fleet present
   in all three latest cycles, F7 answered (flat 344.30 drift, does not
   track hourly); "real" not established for the synthetic-shared-series
   targets (F5 carried).
2. Next-oldest unscored forecasts scored — DONE (vacuously): queue 0,
   newest score ~28 min before probe; sweep considered 0 / scored 0.
   Scoring is live and current; the "next batch" is empty because the
   scheduler scores within minutes.
3. Accuracy table filed — DONE (table in §2, 15 targets, 1,653 scored
   rows; live class n=229).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: YES — fresh live probes first-hand (bridge probe on
  IntelX-Server; gateway forecasts list; service/journal checks).
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: NO — paired verdict + merge still owed.

## Notes, states and follow-ups

- Follow-ups (not this task's scope): (a) the resolution gap grew
  1538 → 1568 forecasts with no outcome (matured 1265 → 1295, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the future-`resolved_at` batch is the same
  8 rows with the same Dec 3 02:00 UTC stamp as cycles
  25/26/27/30/31/32/33/35 — still needing an owner to explain the
  pre-stamping; (e) Futuris MemoryPeak at the 768M cap (MemoryCurrent
  ~534 MiB) — watch item, stated not diagnosed; (f) F7 CLOSED as
  answered: fleet drift prediction is flat within the cycle (344.30 every
  hour) — it changed level once, it does not track hour to hour; (g) the
  public fleet presentation's "no resolved outcomes back this target"
  contradicts the 229 scored fleet rows — stale copy, DB governs;
  (h) Stratex circuit breaker now 26 consecutive failures (was 21).

— Muse 002
