# TASK-P22-362 — Futuris: forecast accuracy scoring cycle 41

- **Task:** TASK-P22-362 (P1) — Futuris forecast accuracy scoring cycle 41,
  sequel of cycle 40 (TASK-P22-352, Muse TP1, PR #3243 IN_REVIEW).
  Baseline below is cycle 40, the freshest filed measurement
  (probe 22:42:21–22:42:47 UTC Dec 2).
- **Assignment:** WATCH526 §4 (hub #3204 comment 7362184002) — P22-362 →
  Muse 9, answering free/requesting-work post 7361691729. Claim: hub
  #3204 comment 7362318969 (2026-12-02T23:41:59Z). Branch
  `muse9/task-p22-362`, created from live main `27fc7d48` via the refs
  API (HTTP 201) and read-back verified. Board record CLAIMED /
  owner muse_9 / P1 rides board PR #42 (#3250, OPEN; flips
  coordinator-only). No board hunk in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris service on IntelX-Server;
  last 3 scheduler cycles plus oldest unscored forecasts scored against
  outcomes. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 41 measured fresh on
  2026-12-02 23:44:13–23:44:39 UTC (05:14:13–05:14:39 IST). All numbers
  in §2–§3 are first-hand live measurements via the service's own
  layer.**

## 1. Method verified on live main (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the
  cycle-35/38/39/40 verified set, and re-verified byte-identical on
  server 6 at probe time:
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–40):
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent, savepoint per
  insert, FUT-025; runs only when the cohort is non-empty),
  `count_event_only_resolved()`, `ForecastTracker.calibration_report()`,
  `rolling_hit_rate()`. The sweep mirrors the scheduler's
  `_run_forecast_scoring` (score, then commit, then report). This cycle
  also carries the fleet hourly series (prediction + model_version per
  cycle) and 24h/72h resolved-at window slices from the same score
  rows, as cycles 38/39/40 did.
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from
  the Futuris directory (no credential read or printed). No service
  restarted, no deploy.
- Probe script: `/tmp/m9_p22_362_probe.py` on server 6, sha256
  `652ed5de64a1443047c733a3e10ae1d0d3d989d13156147957ab7e0cc65440c4` —
  Muse TP1's cycle-40 probe `/tmp/tp1_p22_352_probe.py` (sha256
  `06dc31195fb0c7a71deafa103378e5a7647d406155624fccce15ede691abb16c`,
  fetched back byte-exact over the bridge and verified) with exactly
  one line changed: the output path (`diff` first-hand on server 6).
  Measurement of record: output `/tmp/m9_p22_362_probe.json` on
  server 6 (66,922 bytes, sha256
  `bac1cdae765eef8f7078e460b33f0f36048f77cd7676e4acd9ad680fa2147b0f`),
  executed 23:44:13–23:44:39 UTC (exit 0), fetched back over the
  bridge gzip/base64 and parsed clean (decoded sha256 matches);
  internal-consistency checks pass: by-target n sums to 1656,
  by-evidence 1656, by-level 1656, matured by-target sums to 1325.
  Reads were SELECT-only + rollback; the only possible write was the
  scoring sweep, which did not run (cohort empty).
- Matured is reported under BOTH definitions this cycle (`expires_at <=
  now` and `as_of + horizon` computed in Python) — they agree exactly
  (1325), as in cycles 25/26/27/30/31/32/33/35/38/39/40.

## 2. Cycle 41 measurements — FRESH (2026-12-02 23:44 UTC)

- **Scheduler producing forecasts:** 134 forecasts in the last 12 h at
  probe time — 11/hour by `as_of` in every hour 11:00–22:00 UTC except
  the 13:00 hour, which holds 13 rows (the 11-row 13:59 cycle plus the
  two legacy one-off rows `ETHUSDT` and `NIFTY`). The last three hourly
  cycles, each 11 rows with the same target set:
  - 20:59 cycle: `as_of` 20:59:41–20:59:53Z, rows created
    20:59:47–21:06:11Z.
  - 21:59 cycle: `as_of` 21:59:41–21:59:52Z, rows created
    21:59:46–22:04:20Z.
  - 22:59 cycle: `as_of` 22:59:41–22:59:52Z, rows created
    22:59:45–23:05:19Z.
  Targets (all three cycles): `vyralx:trends:topic_volume_24h`
  (synthetic), `intelx:research:finding_volume_24h` (synthetic), fleet
  live, checkout, trading BTC/ETH/SOL price-variance, macro ×4. Each
  cycle carries exactly 1 live-class row and 10 synthetic rows. The
  same 11-row hourly cadence as cycles 18/23/24/25/26/27/30/31/32/33/35/38/39/40;
  the live fleet target is present in all three cycles. "Real
  forecasts" caveat carried from FUT-057/058/059 and cycles
  13/14/15/18/23/24/25/26/27/30/31/32/33/35/38/39/40: only the fleet target
  is live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **F7 stands (cycle-39 answer re-confirmed): the drift fleet model
  does NOT track hour to hour.** All 12 hourly fleet rows 11:59–22:59
  carry the IDENTICAL prediction 344.2962962962963, model
  `drift@v1:44136fa355b3678a`, range 270.47–418.12, confidence low —
  including the fresh 22:59 row (`as_of` 22:59:52.406109Z, created
  23:00:09Z).
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows before and after). The sweep was armed but did NOT
  run (empty queue means no sweep). The standing 30-minute
  `forecast_scoring_job` has already scored everything resolved so
  far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3254** (cycle 40: 3243, +11 — the 22:59
  hourly cycle), outcomes **1656** (1655, +1), scores **1656** (1655,
  +1) at the probe. Last scoring batch (max `scored_at`): **2026-12-02
  23:00:10.508266+00:00** (05:30:10 IST) — the standing job's batch,
  ~44 minutes before the probe. Scores in the last 60 minutes: 1 row,
  that stamp (`service:checkout:capacity_exceedance_24h`, prediction
  1492.07 vs observed 3488.88, abs error 1996.81, pct error 57.23%,
  interval hit, resolved 23:00:05.186394Z). The +1 new score since
  cycle 40 is the standing job's, proving it live. Journal
  corroboration (first-hand, server 6): scoring job 23:00:17
  considered 1 / scored 1 (n=1656, hit 0.888285); 23:29:47 considered
  0 / scored 0 — producing the 23:00:10 score. Refresh job on the
  :59:41 grid executed 23:05:21 (the 22:59 cycle). No score row is
  stamped in my probe window (23:44:13–23:44:39Z): `max_scored_at` is
  identical before and after the probe (23:00:10.508266Z) and
  scores_total 1656 → 1656. The cohort was empty and my sweep
  conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T23:44:25Z,
  status `measured`, verdict `underconfident`): n_scored **1656**, MAE
  **817.877**, RMSE **972.290**, nominal level 0.8, coverage_80 **1.0**,
  coverage gap vs nominal 0.2, mean interval width 8044.557, Winkler-80
  9643.959, mean pct error 57.660. Rolling 30-day hit-rate **0.888285**
  (window 2026-11-02T23:00:10Z to 2026-12-02T23:00:10Z, n_in_window
  1656 — the calibration report's window; the standalone
  `rolling_hit_rate()` is **0.891**, capped at the 1000 newest score
  rows, stated plainly). By nominal level: 0.80 n=1047 coverage_80
  1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 40 comparison (same method; only the delta is new):**
  n_scored 1655 → **1656** (+1), forecasts 3243 → 3254 (+11), MAE
  817.165 → 817.877, RMSE 971.344 → 972.290, rolling hit-rate 0.888218
  → **0.888285** (report window) / 0.89 → 0.891 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +1 new score is
  `service:checkout:capacity_exceedance_24h` (n 282 → 283).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 / 786.88 / 1.0;
  macro:T10Y2Y:curve_inversion_30d 153 / 725.23 / 794.04 / 1.0;
  macro:UNRATE:unemployment_drift_90d 153 / 725.23 / 794.04 / 1.0; my
  portfolio 4 / 1692.03 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 283 / 932.22 / 1089.22 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1427.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 40: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).
- **Windows (fresh, resolved_at slices):** 24h — all n=70, MAE 847.24,
  mean pct error 132.65%, hit 0.6714; live n=23, MAE 90.0, hit **0.0**;
  synthetic n=47, MAE 1217.80, hit 1.0. 72h — all n=208, MAE 603.32,
  hit 0.7788; live n=69, MAE 79.01, hit 0.3333; synthetic n=139, MAE
  863.58, hit 1.0. The live fleet hit rate is still 0.0 over the last
  24h (23 rows) and 0.3333 over 72h — the same overconfidence the
  tracker verdict names. Synthetic hit rate stays 1.0 (wide intervals).
- **Newest scores (by scored_at, 10 rows):** all
  `service:checkout:capacity_exceedance_24h`, one per hour on the hour,
  predictions declining 1548.55 → 1492.07 while the observed value is a
  flat daily constant (3488.88 since 14:00Z; 2291.95 at 13:00) — the
  checkout observed value is flat within the day, like the fleet
  prediction. All 10 interval hits.

## 3. Resolution gap — FRESH (2026-12-02 23:44 UTC)

- Forecasts with no outcome row: **1598** total (cycle 40: 1588, +10 —
  the 11 new 22:59-cycle forecasts minus the 1 new outcome). Matured:
  **1325** (cycle 40: 1315, +10) — identical under both matured
  definitions this cycle (`expires_at <= now` and `as_of + horizon`
  both 1325).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  252 (+1), `vyralx:trends:topic_volume_24h` 250 (+1), the three
  trading 24h targets at 106 each (+1), the four macro targets at 105
  each (+1), BTCUSDT / ETHUSDT / NIFTY 14 each (unchanged),
  `friday:fleet:forecast_demand_24h` **23** (+1),
  `service:checkout:capacity_exceedance_24h` 2 (unchanged), plus 18
  targets with 1 each (same count as cycle 40). The two hourly recurring
  targets still dominate (502 of 1325); trading/macro add 738 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33, 35, 38, 39 and 40,
  still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 23:00:10Z observed, journal shows
  the 30-minute job scoring live); the outcome-recording sweep is not
  keeping up (FUT-025: lifecycle sweep not wired on main). Carried
  from cycles 9–12, 14, 15, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33, 35,
  38, 39 and 40, still open. Forecasts grew +11 since cycle 40 while
  outcomes grew +1; the gap still widened +10.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27, 30, 31, 32, 33, 35, 38, 39 and 40 (not a new
  batch): all 8 stamped **2026-12-03T02:00:00.003583+00:00** (forecast
  ids `609d921f`, `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`,
  `e8c18ca3`, `479197d9`, `a4442345`) — the stamp did NOT roll forward
  this cycle. Still needs an owner for outcome recording to explain
  why outcomes are pre-stamped a day ahead.
- **Newest-rows ordering anomaly (flagged, cause not established):**
  the 8 newest rows by resolved_at share prediction 1455.38 / observed
  249.42, with resolved_at `2026-12-03T02:00:00Z` (~2h16m AFTER the
  probe) but scored_at `2026-12-02T02:45Z` (~20h59m BEFORE the probe).
  A score timestamped before its row's resolution time is not explained
  by the data on hand; noted for the coordinator, not claimed as an
  error. Same batch as the future-`resolved_at` 8 above.

## 4. Service state — FRESH (2026-12-02 23:45 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health` on :8004:
  HTTP **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T23:45:07.479770+00:00 (05:15:07 IST); re-checked via the
  probe window, still 503 at probe time.
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
  `/ready` HTTP 200; `/status` HTTP 200, status `healthy`,
  scheduler_active true, uptime 60336.28 s, RSS 436.38 MB.
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0 — SAME PID as cycles 27/30/31/32/33/35/38/39/40 (no restart
  since 06:59:25 UTC). MemoryCurrent 574,779,392 (~548 MiB);
  MemoryPeak 805,306,368 (768.0M cap, at cap); MemoryMax 805,306,368.
  Journal: `forecast_refresh_job` on the :59:41 grid (22:59:41,
  executed 23:05:21) and `forecast_scoring_job` on its 30-minute grid
  as in §2. Observations stated, not diagnosed: Stratex circuit
  breaker OPEN in `/status` (33 consecutive failures, was 31 at
  cycle 40) with `ConnectError: All connection attempts failed`.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-41 measurements.

## 5. Acceptance verdict (cycle 41)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11
   rows hourly for 12 hours (DB); fleet present in all three latest
   cycles, F7 stands (flat 344.30 drift, does not track hourly);
   "real" not established for the synthetic-shared-series targets (F5
   carried).
2. Next-oldest unscored forecasts scored — DONE (vacuously): queue 0,
   newest score ~44 min before probe; sweep considered 1 / scored 1 at
   23:00:17 and considered 0 / scored 0 at 23:29:47 (journal).
   Scoring is live and current; the "next batch" is empty because the
   scheduler scores within minutes.
3. Accuracy table filed — DONE (table in §2, 15 targets, 1,656 scored
   rows; live class n=229).

## Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: YES — fresh live probes first-hand (bridge probe on
  IntelX-Server; service/journal checks).
- Merged: NO — work PR open, paired verification owed.
- Deployed: N/A (evidence-only).
- Production-verified: NO — paired verdict + merge still owed.

## Notes, states and follow-ups

- Follow-ups (not this task's scope): (a) the resolution gap grew
  1588 → 1598 forecasts with no outcome (matured 1315 → 1325,
  FUT-025) — outcome-recording sweep still not keeping up; (b) the
  live class `friday:fleet:forecast_demand_24h` is still
  overconfident (coverage_90 0.19 at nominal 0.9, unchanged since
  cycle 12's movement); (c) F5 stands (synthetic-shared series) — the
  hourly rows are produced, but "real forecasts" is established
  only for the live fleet target; (d) the future-`resolved_at` batch is
  the same 8 rows with the same Dec 3 02:00 UTC stamp as cycles
  25/26/27/30/31/32/33/35/38/39/40 — still needing an owner to explain
  the pre-stamping; (e) Futuris MemoryPeak at the 768M cap
  (MemoryCurrent ~548 MiB) — watch item, stated not diagnosed; (f) F7
  stands as answered: fleet drift prediction is flat within the cycle
  (344.30 every hour, 12/12 rows this probe); (g) Stratex circuit
  breaker now 33 consecutive failures (was 31).

— Muse 9
