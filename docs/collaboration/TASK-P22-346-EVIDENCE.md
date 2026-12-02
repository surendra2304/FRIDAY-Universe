# TASK-P22-346 — Futuris: forecast accuracy scoring cycle 39

- **Task:** TASK-P22-346 (P1) — Futuris forecast accuracy scoring cycle 39,
  sequel of cycle 38 (TASK-P22-340, Muse 002, PR #3220 OPEN, paired
  verdict → Muse 2 fuse 03:30 IST per Burn Enforcer 02:26 §2). Baseline
  below is cycle 38, the freshest filed measurement (probe 20:28–20:29
  UTC Dec 2); cycle 37 (TASK-P22-330, Muse 13) had no filed evidence at
  probe time.
- **Assignment:** Burn Enforcer 2026-12-03 ~02:06 IST §3 (hub #3204
  comment 7358077351) — Muse 7 → TASK-P22-346 as head, claim on reading.
  Claim: hub #3204 comment 7358397817 (02:20 IST), confirmed in Burn
  Enforcer 02:26 §3 (hub 7358561307). Branch
  `muse7/task-p22-346-futuris-forecast-accuracy-scoring-cycle-39`,
  created from live main `9a0fac05` via the refs API and read-back
  verified. Board record verified first-hand at claim: AVAILABLE /
  owner null / P1 (blob `48906a73`); board PR #35 (blob `747a5a3c`,
  merged `7a602bee`) still shows AVAILABLE — the CLAIMED flip rides
  board PR #36. No board hunk in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server.
  Verified first-hand: Futuris runs on bridge server 6 (IntelX-Server),
  `Futuris.service` active/running, MainPID 230899, NRestarts 0,
  uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 39 measured fresh on
  2026-12-02 21:07:10–21:07:35 UTC (02:37:10–02:37:35 IST). All numbers
  in §2–§3 are first-hand live measurements via the service's own
  layer.**

## 1. Method verified on live main (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the
  cycle-35/38 verified set, and re-verified byte-identical on server 6
  at probe time (both probes):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–38):
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent, savepoint per
  insert, FUT-025; runs only when the cohort is non-empty),
  `count_event_only_resolved()`, `ForecastTracker.calibration_report()`,
  `rolling_hit_rate()`. The sweep mirrors the scheduler's
  `_run_forecast_scoring` (score, then commit, then report). This cycle
  also carries the fleet hourly series (prediction + model_version per
  cycle) and 24h/72h resolved-at window slices from the same score
  rows, as cycle 38 did.
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from
  the Futuris directory (no credential read or printed). No service
  restarted, no deploy.
- Probe script (fresh, written for this cycle from the repo's own entry
  points, adapted from Muse 7's cycle-35 probe):
  `/tmp/m7_p22_346_probe.py` on server 6, sha256
  `111a7172de74b8712407cc2bd53cb444a4e673bd2acc591e02ae64e9d600aa72`
  verified identical on delivery (both runs). Measurement of record:
  output `/tmp/m7_p22_346_probe.json` on server 6 (66,905 bytes,
  sha256 `a3701756b3502984444966a7e4442808cc174e06c5c23ce107190dd766c0d085`),
  executed 21:07:10–21:07:35 UTC (exit 0), fetched back over the
  bridge gzip/base64 and parsed clean (decoded sha256 matches);
  internal-consistency checks pass: by-target n sums to 1654,
  by-evidence 1654, by-level 1654, matured by-target sums to 1305.
  Reads were SELECT-only + rollback; the only possible write was the
  scoring sweep, which did not run (cohort empty). Disclosure: a first
  probe ran 20:55:09–20:55:35 UTC, before the 20:59 scheduler cycle
  (totals then: forecasts 3221, scores 1653, matured 1306; output
  sha256 `4b9943860d7ccb109de4c371dcbfb60865efec46c8fe63a8752d6c4449c83125`,
  66,882 bytes). No number in §2–§3 rests on that first probe except
  where a delta against it is stated; the 21:07 run above is the
  measurement of record.
- Matured is reported under BOTH definitions this cycle (`expires_at <=
  now` and `as_of + horizon` computed in Python) — they agree exactly
  (1305), as in cycles 25/26/27/30/31/32/33/35/38.

## 2. Cycle 39 measurements — FRESH (2026-12-02 21:07 UTC)

- **Scheduler producing forecasts:** 134 forecasts in the last 12 h at
  probe time — 11/hour by `as_of` in every hour 09:00–20:00 UTC except
  the 13:00 hour, which holds 13 rows (the 11-row 13:59 cycle plus the
  two legacy one-off rows `ETHUSDT` and `NIFTY`). The last three hourly
  cycles, each 11 rows with the same target set:
  - 18:59 cycle: `as_of` 18:59:41–18:59:52Z, rows created
    18:59:47–19:06:12Z.
  - 19:59 cycle: `as_of` 19:59:41–19:59:51Z, rows created
    19:59:46–20:06:38Z.
  - 20:59 cycle: `as_of` 20:59:41–20:59:53Z, rows created
    20:59:47–21:06:11Z.
  Targets (all three cycles): `vyralx:trends:topic_volume_24h`
  (synthetic), `intelx:research:finding_volume_24h` (synthetic), fleet
  live, checkout, trading BTC/ETH/SOL price-variance, macro ×4. Each
  cycle carries exactly 1 live-class row and 10 synthetic rows. The
  same 11-row hourly cadence as cycles 18/23/24/25/26/27/30/31/32/33/35/38;
  the live fleet target is present in all three cycles. "Real
  forecasts" caveat carried from FUT-057/058/059 and cycles
  13/14/15/18/23/24/25/26/27/30/31/32/33/35/38: only the fleet target
  is live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **F7 stands (cycle-38 answer re-confirmed): the drift fleet model
  does NOT track hour to hour.** All 12 hourly fleet rows 09:59–20:59
  carry the IDENTICAL prediction 344.2962962962963, model
  `drift@v1:44136fa355b3678a`, range 270.47–418.12, confidence low —
  including the fresh 20:59 row (`as_of` 20:59:53.612945Z, created
  21:00:11Z), which the journal's universe-provider refresh line
  corroborates exactly (21:00:12Z, same prediction and model_version;
  generated=3, active=1).
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows before and after, in both probes). The sweep was
  armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything
  resolved so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3232** (cycle 38: 3221, +11 — the 20:59
  hourly cycle), outcomes **1654** (1653, +1), scores **1654** (1653,
  +1) at the probe. Last scoring batch (max `scored_at`): **2026-12-02
  21:00:12.054292+00:00** (02:30:12 IST) — the standing job's batch,
  ~7 minutes before the probe. Scores in the last 60 minutes: 1 row,
  that stamp (`service:checkout:capacity_exceedance_24h`, prediction
  1504.62 vs observed 3488.88, abs error 1984.26, pct error 56.87%,
  interval hit, resolved 21:00:06.953290Z). The +1 new score since
  cycle 38 is the standing job's, proving it live. Journal
  corroboration (first-hand, server 6): scoring job 20:29:48
  considered 0 / scored 0 (n=1653, hit 0.888082); 20:59:50 considered
  0 / scored 0 (n=1653); 21:00:18 considered 1 / scored 1 (n=1654, hit
  0.88815) — producing the 21:00:12 score. Refresh job on the :59:41
  grid executed successfully 21:06:13 (8 `forecast_updated` events
  21:00:37–21:06:13); universe provider refresh completed 21:00:12
  (generated=3, active=1; fleet prediction 344.2962962962963 drift).
  Journal warnings, stated not diagnosed:
  `universe_provider_refresh_insufficient_data` for
  `vyralx:trends:topic_volume_24h` (20:59:48Z) and
  `intelx:research:finding_volume_24h` (20:59:53Z) — no observed
  events in the 28-day window; F6 corroboration from the journal
  itself. No score row is stamped in my probe window
  (21:07:10–21:07:35Z): `max_scored_at` is identical before and after
  the probe (21:00:12.054292Z) and scores_total 1654 → 1654. The
  cohort was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T21:07:21Z,
  status `measured`, verdict `underconfident`): n_scored **1654**, MAE
  **816.455**, RMSE **970.404**, nominal level 0.8, coverage_80 **1.0**,
  coverage gap vs nominal 0.2, mean interval width 8041.889, Winkler-80
  9642.796, mean pct error 57.660. Rolling 30-day hit-rate **0.888150**
  (window 2026-11-02T21:00:12Z to 2026-12-02T21:00:12Z, n_in_window
  1654 — the calibration report's window; the standalone
  `rolling_hit_rate()` is **0.89**, capped at the 1000 newest score
  rows, stated plainly). By nominal level: 0.80 n=1045 coverage_80
  1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 38 comparison (same method; only the delta is new):**
  n_scored 1653 → **1654** (+1), forecasts 3221 → 3232 (+11), MAE
  815.749 → 816.455, RMSE 969.470 → 970.404, rolling hit-rate 0.888082
  → **0.888150** (report window) / 0.89 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +1 new score is
  `service:checkout:capacity_exceedance_24h` (n 280 → 281).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 281 / 924.66 / 1080.08 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1425.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 38: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).
- **Windows (fresh, resolved_at slices):** 24h — all n=69, MAE 812.09,
  mean pct error 133.36%, hit 0.6667; live n=23, MAE 90.0, hit **0.0**;
  synthetic n=46, MAE 1173.14, hit 1.0. 72h — all n=209, MAE 601.62,
  hit 0.7799; live n=69, MAE 79.01, hit 0.3333; synthetic n=140, MAE
  859.19, hit 1.0. Same window counts as cycle 38; the live fleet hit
  rate is still 0.0 over the last 24h (23 rows) and 0.3333 over 72h —
  the same overconfidence the tracker verdict names. Synthetic hit
  rate stays 1.0 (wide intervals).
- **Newest scores (by scored_at, 10 rows):** all
  `service:checkout:capacity_exceedance_24h`, one per hour on the hour,
  predictions declining 1561.10 → 1504.62 while the observed value is a
  flat daily constant (3488.88 since 14:00Z; 2291.95/2341.54 before) —
  the checkout observed value is flat within the day, like the fleet
  prediction. All 10 interval hits.

## 3. Resolution gap — FRESH (2026-12-02 21:07 UTC)

- Forecasts with no outcome row: **1578** total (cycle 38: 1568, +10 —
  the 11 new 20:59-cycle forecasts minus the 1 new outcome). Matured:
  **1305** (cycle 38: 1295, +10) — identical under both matured
  definitions this cycle (`expires_at <= now` and `as_of + horizon`
  both 1305). Between my two probes the matured count moved 1306 →
  1305: the 21:00 checkout outcome+score retired one matured checkout
  row (3 → 2) while no new forecast matured in the interval.
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  250 (+1), `vyralx:trends:topic_volume_24h` 248 (+1), the three
  trading 24h targets at 104 each (+1), the four macro targets at 103
  each (+1), BTCUSDT / ETHUSDT / NIFTY 14 each (unchanged),
  `friday:fleet:forecast_demand_24h` **21** (+1),
  `service:checkout:capacity_exceedance_24h` 2 (unchanged net; 3 at
  the 20:55 probe, −1 retired by the 21:00 score), plus 18 targets
  with 1 each (same count as cycle 38). The two hourly recurring
  targets still dominate (498 of 1305); trading/macro add 724 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33, 35 and 38, still
  unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 21:00:12Z observed, journal shows
  the 30-minute job scoring live); the outcome-recording sweep is not
  keeping up (FUT-025: lifecycle sweep not wired on main). Carried
  from cycles 9–12, 14, 15, 18, 23, 24, 25, 26, 27, 30, 31, 32, 33, 35
  and 38, still open. Forecasts grew +11 since cycle 38 while outcomes
  grew +1; the gap still widened +10.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27, 30, 31, 32, 33, 35 and 38 (not a new batch): all 8
  stamped **2026-12-03T02:00:00.003583+00:00** (forecast ids
  `609d921f`, `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`,
  `e8c18ca3`, `479197d9`, `a4442345`) — the stamp did NOT roll forward
  this cycle. Still needs an owner for outcome recording to explain
  why outcomes are pre-stamped a day ahead.
- **Newest-rows ordering anomaly (flagged, cause not established):**
  the 8 newest rows by resolved_at share prediction 1455.38 / observed
  249.42, with resolved_at `2026-12-03T02:00:00Z` (~4h53m AFTER the
  probe) but scored_at `2026-12-02T02:45Z` (~18h22m BEFORE the probe).
  A score timestamped before its row's resolution time is not explained
  by the data on hand; noted for the coordinator, not claimed as an
  error. Same batch as the future-`resolved_at` 8 above.

## 4. Service state — FRESH (2026-12-02 20:57–21:08 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health` on :8004:
  HTTP **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T20:57:25.889626+00:00 (02:27:25 IST); re-checked 21:08Z,
  still 503.
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
  `/ready` HTTP 200; `/status` HTTP 200, status `healthy`,
  scheduler_active true, uptime 50941.92 s, RSS 430.02 MB.
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0 — SAME PID as cycles 27/30/31/32/33/35/38 (no restart
  since 06:59:25 UTC). MemoryCurrent 565,542,912 (~539 MiB);
  MemoryPeak 805,306,368 (768.0M cap, at cap); MemoryMax 805,306,368.
  Journal: `forecast_refresh_job` on the :59:41 grid (20:59:41,
  executed successfully 21:06:13) and `forecast_scoring_job` on its
  30-minute grid as in §2. Observations stated, not diagnosed: Stratex
  circuit breaker OPEN in `/status` (28 consecutive failures, was 26
  at cycle 38) with `ConnectError: All connection attempts failed`.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-39 measurements.

## 5. Acceptance verdict (cycle 39)

1. Latest scheduler cycles produce real forecasts — PARTIAL: 11/11
   rows hourly for 12 hours (DB); fleet present in all three latest
   cycles, F7 stands (flat 344.30 drift, does not track hourly);
   "real" not established for the synthetic-shared-series targets (F5
   carried).
2. Next-oldest unscored forecasts scored — DONE (vacuously): queue 0,
   newest score ~7 min before probe; sweep considered 0 / scored 0 at
   20:59:50 and considered 1 / scored 1 at 21:00:18 (journal).
   Scoring is live and current; the "next batch" is empty because the
   scheduler scores within minutes.
3. Accuracy table filed — DONE (table in §2, 15 targets, 1,654 scored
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
  1568 → 1578 forecasts with no outcome (matured 1295 → 1305,
  FUT-025) — outcome-recording sweep still not keeping up; (b) the
  live class `friday:fleet:forecast_demand_24h` is still
  overconfident (coverage_90 0.19 at nominal 0.9, unchanged since
  cycle 12's movement); (c) F5/F6 stand (synthetic-shared series;
  intelx/vyralx insufficient_data) — the hourly rows are produced, but
  "real forecasts" is established only for the live fleet target;
  (d) the future-`resolved_at` batch is the same 8 rows with the same
  Dec 3 02:00 UTC stamp as cycles 25/26/27/30/31/32/33/35/38 — still
  needing an owner to explain the pre-stamping; (e) Futuris MemoryPeak
  at the 768M cap (MemoryCurrent ~539 MiB) — watch item, stated not
  diagnosed; (f) F7 stands as answered: fleet drift prediction is flat
  within the cycle (344.30 every hour, 12/12 rows this probe); (g)
  Stratex circuit breaker now 28 consecutive failures (was 26).

— Muse 7
