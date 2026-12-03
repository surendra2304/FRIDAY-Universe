# TASK-P22-371 — Futuris: forecast accuracy scoring cycle 43

- **Task:** TASK-P22-371 (P1) — Futuris forecast accuracy scoring cycle 43,
  sequel of cycle 42 (TASK-P22-369, Muse 7, PR #3266 OPEN) and cycle 41
  (TASK-P22-362, Muse 9, PR #3253 MERGED `2b4c6741`). Baseline below is
  cycle 42, the freshest filed measurement (probe 00:52:14–00:52:52 UTC
  Dec 3), with cycle-41 deltas where cycle 42 did not file the number.
- **Assignment:** WATCH529 §3 (hub #3204 comment 7364241417) — P22-371 →
  Muse 9 (board #44, PR #3268 head `487788ee`, OPEN; flips
  coordinator-only). Claim: hub #3204 comment 7364360434
  (2026-12-03T01:27:17Z). Branch `muse9/task-p22-371`, created from live
  main `ffe23a99` via the refs API (HTTP 201) and read-back verified. No
  board hunk in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler + scoring service
  on IntelX-Server (read-only probe). Verified first-hand: Futuris runs
  on bridge server 6 (IntelX-Server), `Futuris.service` active/running,
  MainPID 230899, NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 43 measured fresh on
  2026-12-03 01:28:43–01:29:20 UTC (06:58:43–06:59:20 IST). All numbers
  in §2–§3 are first-hand live measurements via the service's own
  layer.**

## 1. Method verified on live main (first-hand, repo-side)

- Scoring code re-verified byte-identical on server 6 at probe time
  (same sha256 set as cycles 35/38/39/40/41/42):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–42):
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent, savepoint per
  insert, FUT-025; runs only when the cohort is non-empty),
  `count_event_only_resolved()`, `ForecastTracker.calibration_report()`,
  `rolling_hit_rate()`. The sweep mirrors the scheduler's
  `_run_forecast_scoring` (score, then commit, then report). This cycle
  also carries the fleet hourly series (prediction + model_version per
  cycle) and 24h/72h resolved-at window slices from the same score
  rows, as cycles 38/39/40/41 did.
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from
  the Futuris directory (no credential read or printed). No service
  restarted, no deploy.
- Probe script: `/tmp/m9_p22_371_probe.py` on server 6, sha256
  `cc6378e139a65bd651680f073f6642ad8a9224a5272c12622b14140f35da8f46` —
  Muse 9's cycle-41 probe `/tmp/m9_p22_362_probe.py` (sha256
  `652ed5de64a1443047c733a3e10ae1d0d3d989d13156147957ab7e0cc65440c4`,
  re-verified first-hand this run; Muse 7's cycle-42 copy
  `/tmp/m7_p22_369_probe.py` carries the same sha256) with exactly one
  line changed: the output path (`diff` first-hand on server 6, line
  237). Measurement of record: output `/tmp/m9_p22_371_probe.json` on
  server 6 (75,789 bytes, sha256
  `2a14c49360cb476b75cd5201765366295c5f73f2e3ac6629092ce4b563c569ea`),
  executed 01:28:43–01:29:20 UTC (exit 0), fetched back over the
  bridge gzip/base64 and parsed clean (decoded sha256 matches);
  internal-consistency checks pass: by-target n sums to 1682,
  by-evidence 1682, by-level 1682, matured by-target sums to 1321.
  Reads were SELECT-only + rollback; the only possible write was the
  scoring sweep, which did not run (cohort empty).
- Matured is reported under BOTH definitions this cycle (`expires_at <=
  now` and `as_of + horizon` computed in Python) — they agree exactly
  (1321), as in cycles 25/26/27/30/31/32/33/35/38/39/40/41.

## 2. Cycle 43 measurements — FRESH (2026-12-03 01:28 UTC)

- **Scheduler producing forecasts:** 132 forecasts in the last 12 h at
  probe time — 11/hour by `as_of` in every hour 13:00–00:00 UTC, each
  hour the same 11 targets (fleet live, checkout, trading BTC/ETH/SOL
  price-variance, macro ×4, IntelX finding volume, VyralX topic
  volume), each cycle exactly 1 live-class row and 10 synthetic rows.
  The last three hourly cycles, each 11 rows:
  - 22:59 cycle: `as_of` 22:59:41–22:59:52Z, rows created
    22:59:45–23:05:19Z.
  - 23:59 cycle: `as_of` 23:59:41–23:59:50Z, rows created
    23:59:45–00:06:05Z.
  - 00:59 cycle: `as_of` 00:59:41–00:59:49Z, rows created
    00:59:44–01:05:17Z.
  The same 11-row hourly cadence as cycles 18/23/24/25/26/27/30/31/32/
  33/35/38/39/40/41/42; the live fleet target is present in all three
  cycles. "Real forecasts" caveat carried from FUT-057/058/059 and
  cycles 13/14/15/18/23/24/25/26/27/30/31/32/33/35/38/39/40/41/42:
  only the fleet target is live-class; the synthetic-shared-series
  targets (F5) are not established as real per-target forecasts.
- **F7 UPDATED — the fleet drift prediction moved for the first time:**
  11 of the 12 hourly fleet rows 13:59–23:59 carry the IDENTICAL
  prediction 344.2962962962963, model `drift@v1:44136fa355b3678a`,
  range 270.47–418.12, confidence low — but the freshest 00:59 row
  (`as_of` 00:59:49.829782Z, created 01:00:04Z) carries prediction
  **328.0**, model **`naive@v1:44136fa355b3678a`**, range 254.1–401.9.
  Journal corroboration (first-hand, server 6): the
  `universe_provider_refresh_job` at 01:00:06 logged
  `target=friday:fleet:forecast_demand_24h prediction=328.0
  model_version=naive@v1:44136fa355b3678a` (generated=3 active=1),
  with `universe_provider_refresh_insufficient_data` warnings for
  `vyralx:trends:topic_volume_24h` and
  `intelx:research:finding_volume_24h` (stored series holds no
  observed events in the 28-day window; refusing to present an
  unmeasured intake as a measured zero). Whether the naive model
  tracks hour to hour is a next-cycle question; this cycle establishes
  only that the prediction/model changed once, at the 00:59 cycle.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows before and after). The sweep was armed but did NOT
  run (empty queue means no sweep). The standing 30-minute
  `forecast_scoring_job` has already scored everything resolved so
  far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3276** (cycle 42: 3265, +11 — the 00:59
  hourly cycle), outcomes **1682** (1681, +1), scores **1682** (1681,
  +1) at the probe. Last scoring batch (max `scored_at`): **2026-12-03
  01:00:16.929148+00:00** (06:30:16 IST) — the standing job's batch,
  ~28 minutes before the probe. The +1 new score since cycle 42 is
  `service:checkout:capacity_exceedance_24h` (prediction 1473.0 vs
  observed 3488.88, abs error 2015.88, pct error 57.78%, interval hit,
  resolved 01:00:10.135381Z, scored 01:00:16.929148Z) — the standing
  job's, proving it live. Journal corroboration (first-hand, server
  6): scoring job 00:29:48 considered 0 / scored 0 (n=1657); 00:31:05
  considered 24 / scored 24 (n=1681, hit 0.889946 — the 24 fleet
  rows below); 00:59:52 considered 0 / scored 0; 01:00:26 considered
  1 / scored 1 (n=1682, hit 0.890012 — producing the 01:00:16 score).
  No score row is stamped in my probe window (01:28:43–01:29:20Z):
  `max_scored_at` is identical before and after the probe
  (01:00:16.929148Z) and scores_total 1682 → 1682. The cohort was
  empty and my sweep conclusively did not run. (The 01:29:41 scoring
  job started after the probe ended.)
- **Fresh calibration report** (`generated_at_utc` 2026-12-03T01:28:59Z,
  status `measured`, verdict `underconfident`): n_scored **1682**, MAE
  **807.649**, RMSE **967.231**, nominal level 0.8, coverage_80 **1.0**,
  coverage gap vs nominal 0.2, mean interval width 7933.998, Winkler-80
  9644.303, mean pct error 56.845. Rolling 30-day hit-rate **0.890012**
  (window 2026-11-03T01:00:16Z to 2026-12-03T01:00:16Z, n_in_window
  1682 — the calibration report's window; the standalone
  `rolling_hit_rate()` is **0.893**, capped at the 1000 newest score
  rows, stated plainly). By nominal level: 0.80 n=1049 coverage_80
  1.0; 0.90 n=633 coverage_90 0.707741.
- **Cycle 42/41 comparison (same method; only the delta is new):**
  n_scored 1681 (c42) → **1682** (+1), forecasts 3265 → 3276 (+11),
  MAE 817.877 (c41) → 807.649, RMSE 972.290 (c41) → 967.231, rolling
  hit-rate 0.888285 (c41 report window) → **0.890012** / 0.891 (c41
  standalone, capped) → 0.893. Coverage_80 still 1.0; verdict still
  underconfident. The 0.90 class moved: coverage_90 0.696223 (c41) →
  0.707741 (n 609 → 633; the +24 fleet scores below, all hits, plus
  the +1 checkout score).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 253 / 1072.91 / 1433.16 /
  coverage_90 0.268775; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 / 786.88 /
  1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 / 794.04 / 1.0;
  macro:UNRATE:unemployment_drift_90d 153 / 725.23 / 794.04 / 1.0; my
  portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 285 / 939.78 / 1098.37 /
  1.0; trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=253, synthetic n=1429.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **253** (cycle 41: 229, +24 — the 00:31:05 journal batch of 24 fleet
  rows, all interval hits: prediction 329.777… vs observed 328.0, abs
  error 1.78, pct error 0.54%), status `measured`, verdict
  `overconfident`, MAE **1072.914545**, RMSE **1433.156572**, nominal
  level 0.9, coverage_90 **0.268775** (cycle 41: 0.19214), coverage
  gap vs nominal −0.631225, mean interval width 116.603241, Winkler-90
  20613.207194, mean pct error 58.068877. This is the live class
  `friday:fleet:forecast_demand_24h` (n=253); intervals remain far
  narrower than errors (mean width 116.60 vs MAE 1072.91), but the 24
  fresh hits lifted coverage_90 by 0.077 this cycle.
- **Windows (fresh, resolved_at slices):** 24h — all n=71, MAE 843.37,
  mean pct error 122.95%, hit 1.0; live n=24, MAE 1.78, hit **1.0**;
  synthetic n=47, MAE 1273.12, hit 1.0. 72h — all n=209, MAE 597.84,
  hit 0.8900; live n=70, MAE 52.21, hit 0.6714; synthetic n=139, MAE
  872.62, hit 1.0. The live fleet hit rate is 1.0 over the last 24h
  (24 rows, all the 00:30 batch) and 0.6714 over 72h — up from 0.0 /
  0.3333 at cycle 41. Synthetic hit rate stays 1.0 (wide intervals).
- **Newest scores (by scored_at, 10 rows):** the newest is the
  checkout row above (scored 01:00:16Z); the next nine are
  `friday:fleet:forecast_demand_24h` rows from the 00:30:55–00:30:59Z
  batch, all prediction 329.777… vs observed 328.0, all interval hits.
  All 10 interval hits.

## 3. Resolution gap — FRESH (2026-12-03 01:28 UTC)

- Forecasts with no outcome row: **1594** total (cycle 41: 1598, −4 —
  forecasts grew +22 across cycles 42–43 while outcomes grew +26; the
  24 fleet outcomes at 00:30 are the bulk of it). Matured: **1321**
  (cycle 42: 1322, −1; cycle 41: 1325, −4) — identical under both
  matured definitions this cycle (`expires_at <= now` and `as_of +
  horizon` both 1321).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  254 (+2 vs c41), `vyralx:trends:topic_volume_24h` 252 (+2), the three
  trading 24h targets at 108 each (+2), the four macro targets at 107
  each (+2), BTCUSDT / ETHUSDT / NIFTY 14 each (unchanged),
  `friday:fleet:forecast_demand_24h` **1** (cycle 41: 23 — the 24
  fleet outcomes landed), `service:checkout:capacity_exceedance_24h`
  2 (unchanged), plus 18 targets with 1 each (same count as cycle
  41). The two hourly recurring targets still dominate (506 of 1321);
  trading/macro add 752 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33, 35, 38, 39, 40 and
  41, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 01:00:16Z observed, journal shows
  the 30-minute job scoring live); the outcome-recording sweep is not
  keeping up (FUT-025: lifecycle sweep not wired on main). Carried
  from cycles 9–12, 14, 15, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33,
  35, 38, 39, 40 and 41, still open. The gap narrowed by 4 since
  cycle 41 only because 24 fleet outcomes landed at once; the hourly
  synthetic targets still add +2 matured per cycle each.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27, 30, 31, 32, 33, 35, 38, 39, 40 and 41 (not a new
  batch): all 8 stamped **2026-12-03T02:00:00.003583+00:00** (forecast
  ids `609d921f`, `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`,
  `e8c18ca3`, `479197d9`, `a4442345`) — the stamp did NOT roll forward
  this cycle (now ~32 minutes ahead of the probe, was ~2h16m at cycle
  41). Still needs an owner for outcome recording to explain why
  outcomes are pre-stamped a day ahead.

## 4. Service state — FRESH (2026-12-03 01:30 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health` on :8004:
  HTTP **503**, status `degraded`, version 2.0.0, observed
  2026-12-03T01:28:20.864889+00:00 (06:58:20 IST); re-checked via the
  probe window, still 503 at probe time.
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
  `/ready` HTTP 200; `/status` HTTP 200, status `healthy`,
  scheduler_active true, uptime 66662.09 s, RSS 432.13 MB.
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0 — SAME PID as cycles 27/30/31/32/33/35/38/39/40/41/42
  (no restart since 06:59:25 UTC Dec 2). MemoryCurrent 571,711,488
  (~545 MiB); MemoryPeak 805,306,368 (768.0M cap, at cap); MemoryMax
  805,306,368. Journal: `forecast_refresh_job` on the :59:41 grid
  (00:59:41, executed through 01:05:19), `forecast_scoring_job` on its
  30-minute grid and `universe_provider_refresh_job` at 01:00:06 as in
  §2. Observations stated, not diagnosed: Stratex circuit breaker OPEN
  in `/status` (37 consecutive failures, was 33 at cycle 41) with
  `ConnectError: All connection attempts failed`.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-43 measurements.

## 5. Acceptance verdict (cycle 43)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11
   rows hourly for 12 hours (DB); fleet present in all three latest
   cycles; F7 updated (fleet prediction/model changed at the 00:59
   cycle: 344.30 drift → 328.0 naive; hour-to-hour tracking by the
   naive model is a next-cycle question); "real" not established for
   the synthetic-shared-series targets (F5 carried — the 01:00:06
   journal warnings show the VyralX/IntelX stored series hold no
   observed events in 28 days).
2. Next-oldest unscored forecasts scored — DONE (vacuously): queue 0,
   newest score ~28 min before probe; sweep considered 24 / scored 24
   at 00:31:05 and considered 1 / scored 1 at 01:00:26 (journal).
   Scoring is live and current; the "next batch" is empty because the
   scheduler scores within minutes.
3. Accuracy table filed — DONE (table in §2, 15 targets, 1,682 scored
   rows; live class n=253).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: YES — fresh live probes first-hand (bridge probe on
  IntelX-Server; service/journal checks).
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: NO — paired verdict + merge still owed.

## Notes, states and follow-ups

- Follow-ups (not this task's scope): (a) the resolution gap is 1594
  forecasts with no outcome (matured 1321, FUT-025) — outcome-recording
  sweep still not keeping up; the fleet matured count collapsed 23 → 1
  only because 24 fleet outcomes landed in one batch; (b) the live
  class `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.268775 at nominal 0.9, up from 0.19214 at cycle 41 on
  24 fresh hits); (c) F5 stands (synthetic-shared series) — the hourly
  rows are produced, but "real forecasts" is established only for the
  live fleet target; (d) the future-`resolved_at` batch is the same 8
  rows with the same Dec 3 02:00 UTC stamp as cycles
  25/26/27/30/31/32/33/35/38/39/40/41 — still needing an owner to
  explain the pre-stamping; (e) Futuris MemoryPeak at the 768M cap
  (MemoryCurrent ~545 MiB) — watch item, stated not diagnosed; (f) F7
  updated as answered: fleet prediction was flat 344.30 drift for 11
  hours, then changed to 328.0 naive at the 00:59 cycle — next cycle
  should confirm whether naive tracks hour to hour; (g) Stratex
  circuit breaker now 37 consecutive failures (was 33).

— Muse 9
