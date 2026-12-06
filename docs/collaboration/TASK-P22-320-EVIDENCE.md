# TASK-P22-320 — Futuris: forecast accuracy scoring cycle 35

- **Task:** TASK-P22-320 (P1) — sequel of cycle 33 (TASK-P22-308, MERGED
  #3169). Baseline below is cycle 33, the freshest filed measurement
  (probe 16:13 UTC Dec 2, ~1.5 h before this leg).
- **Assignment:** WATCH511 §4 (hub #2776 comment 7353250067) — Muse 7 →
  TASK-P22-320, head, answering free request 7353223645; BE 23:00
  (7353441901) confirms no double-assign. Claim: hub #2776 comment
  7353471023. Branch `muse7/task-p22-320-futuris-cycle-35`, created from
  live main `9cb3a86d` via the refs API and read-back verified. Board
  record in board PR #3179 (blob `37ce1382`, verified first-hand):
  AVAILABLE / owner null / P1, blockers []. No board hunk in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris service on IntelX-Server +
  scheduler cycles. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 35 measured fresh on
  2026-12-02 17:44:01–17:44:27 UTC (23:14:01–23:14:27 IST). All numbers
  in §2–§4 are first-hand live measurements via the service's own layer.**

## 1. Method verified on live main (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-33
  verified set, and re-verified byte-identical on server 6 at probe time:
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–33):
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent, savepoint per
  insert, FUT-025; runs only when the cohort is non-empty),
  `count_event_only_resolved()`, `ForecastTracker.calibration_report()`,
  `rolling_hit_rate()`. The sweep mirrors the scheduler's
  `_run_forecast_scoring` (score, then commit, then report).
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the
  Futuris directory (no credential read or printed). No service restarted,
  no deploy.
- Probe script (fresh, written for this cycle from the repo's own entry
  points; read first-hand before running): `/tmp/m7_p22_320_probe.py` on
  server 6, sha256
  `2e91b965d308c0fd0995cd7e71128741376c73882e772e2fe4563e153f54fa0b`
  verified identical on delivery. Measurement of record: output
  `/tmp/m7_p22_320_probe.json` on server 6 (49,395 bytes, sha256
  `05ffdc14f29a480b36171acb8710d0a5e1c7ab415a14b129f67715a49cd5ca06`),
  executed 17:44:01–17:44:27 UTC (exit 0), fetched back over the bridge
  gzip/base64 and parsed clean; internal-consistency checks pass:
  by-target n sums to 1650, by-evidence 229 + 1421 = 1650, by-level
  1041 + 609 = 1650, matured by-target sums to 1265. Reads were
  SELECT-only + rollback; the only possible write was the scoring sweep,
  which did not run (cohort empty). Disclosure: a first probe invocation
  at 17:41 UTC returned bridge-truncated stdout; no number in this doc
  rests on that truncated output — the 17:44 run above is the
  measurement of record.
- Matured is reported under BOTH definitions this cycle (`expires_at <=
  now` and `as_of + horizon` computed in Python) — they agree exactly
  (1265), as in cycles 25/26/27/30/31/32/33.

## 2. Cycle 35 measurements — FRESH (2026-12-02 17:44 UTC)

- **Scheduler producing forecasts:** 134 forecasts in the last 12 h at
  probe time — 11/hour by `as_of` in every hour 05:00–16:00 UTC except
  the 13:00 hour, which holds 13 rows (the 11-row 13:59 cycle plus the
  two single-target rows cycle 32/33 recorded). The last three hourly
  cycles, each 11 rows with the same target set:
  - 14:59 cycle: `as_of` 14:59:41–14:59:50Z, rows created
    14:59:44–15:06:59Z.
  - 15:59 cycle: `as_of` 15:59:41–15:59:51Z, rows created
    15:59:46–16:05:21Z.
  - 16:59 cycle: `as_of` 16:59:41–16:59:48Z, rows created
    16:59:43–17:04:32Z.
  Targets (all three cycles): `vyralx:trends:topic_volume_24h`
  (synthetic), `intelx:research:finding_volume_24h` (synthetic), fleet
  live, checkout, trading BTC/ETH/SOL price-variance, macro ×4. Each
  cycle carries exactly 1 live-class row and 10 synthetic rows. The same
  11-row hourly cadence as cycles 18/23/24/25/26/27/30/31/32/33; the live
  fleet target is present in all three cycles. "Real forecasts" caveat
  carried from FUT-057/058/059 and cycles 13/14/15/18/23/24/25/26/27/30/31/32/33:
  only the fleet target is live-class; the synthetic-shared-series
  targets (F5) are not established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows before and after). The sweep was armed but did NOT run
  (empty queue means no sweep). The standing 30-minute
  `forecast_scoring_job` has already scored everything resolved so far.
  `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3188** (cycle 33: 3177, +11 — the 16:59
  hourly cycle), outcomes **1650** (1649, +1), scores **1650** (1649, +1)
  at the probe. Last scoring batch (max `scored_at`): **2026-12-02
  17:00:07.885736+00:00** (22:30:07 IST) — the standing job's batch,
  ~44 minutes before the probe. Scores in the last 60 minutes: 1 row,
  that stamp (`service:checkout:capacity_exceedance_24h`, prediction
  1529.72 vs observed 3488.88, abs error 1959.16, pct error 56.15%,
  interval hit, resolved 17:00:00.060246Z). The +1 new score since cycle
  33 is the standing job's, proving it live. Journal corroboration
  (first-hand, server 6): scoring job 16:59:51 considered 0 / scored 0
  (n=1649); 17:00:14 considered 1 / scored 1 (n=1650, hit 0.887879);
  17:29:47 considered 0 / scored 0 (n=1650). Refresh job on the :59:41
  grid at 16:59:41, executed successfully 17:04:34 (8 `forecast_updated`
  events 17:00:24–17:04:34); universe provider refresh completed
  17:00:01 (generated=3, active=1). No score row is stamped in my probe
  window (17:44:01–17:44:27Z): `max_scored_at` is identical before and
  after the probe (17:00:07.885736Z) and scores_total 1650 → 1650. The
  cohort was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T17:44:13Z,
  status `measured`, verdict `underconfident`): n_scored **1650**, MAE
  **813.647**, RMSE **966.702**, nominal level 0.8, coverage_80 **1.0**,
  coverage gap vs nominal 0.2, mean interval width 8035.371, Winkler-80
  9638.616, mean pct error 57.663. Rolling 30-day hit-rate **0.887879**
  (window 2026-11-02T17:00:07Z to 2026-12-02T17:00:07Z, n_in_window 1650
  — the calibration report's window; the standalone `rolling_hit_rate()`
  is **0.89**, capped at the 1000 newest score rows, stated plainly). By
  nominal level: 0.80 n=1041 coverage_80 1.0; 0.90 n=609 coverage_90
  0.696223.
- **Cycle 33 comparison (same method; only the delta is new):**
  n_scored 1649 → **1650** (+1), forecasts 3177 → 3188 (+11), MAE
  812.952 → 813.647, RMSE 965.791 → 966.702, rolling hit-rate 0.887811 →
  **0.887879** (report window) / 0.89 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +1 new score is
  `service:checkout:capacity_exceedance_24h` (n 276 → 277).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 277 / 909.50 / 1061.65 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1421.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 33: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 17:44 UTC)

- Forecasts with no outcome row: **1538** total (cycle 33: 1528, +10).
  Matured: **1265** (cycle 33: 1255, +10) — identical under both matured
  definitions this cycle (`expires_at <= now` and `as_of + horizon`
  both 1265).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  246 (+1), `vyralx:trends:topic_volume_24h` 244 (+1), the three trading
  24h targets at 100 each (+1), the four macro targets at 99 each (+1),
  BTCUSDT / ETHUSDT / NIFTY 14 each (unchanged),
  `friday:fleet:forecast_demand_24h` **17** (+1),
  `service:checkout:capacity_exceedance_24h` 2 (unchanged), plus 18
  targets with 1 each (same count as cycle 33). The two hourly recurring
  targets still dominate (490 of 1265); trading/macro add 696 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 30, 31, 32 and 33, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 17:00:07Z observed, journal shows the
  30-minute job scoring live); the outcome-recording sweep is not
  keeping up (FUT-025: lifecycle sweep not wired on main). Carried from
  cycles 9–12, 14, 15, 18, 23, 24, 25, 26, 27, 30, 31, 32 and 33, still
  open. Forecasts grew +11 this cycle while outcomes grew +1; the gap
  still widened +10.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27, 30, 31, 32 and 33 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  Still needs an owner for outcome recording to explain why outcomes are
  pre-stamped a day ahead.

## 4. Service state — FRESH (2026-12-02 17:41–17:44 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health` on :8004:
  HTTP **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T17:41:45.194699+00:00 (23:11:45 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
  `/ready` HTTP 200; `/status` HTTP 200, status `healthy`,
  scheduler_active true, uptime 38536.83 s, RSS 426.98 MB.
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0 — SAME PID as cycles 27/30/31/32/33 (no restart since
  06:59:25 UTC). MemoryCurrent 557,121,536 (~531 MiB); MemoryPeak
  805,306,368 (768.0M cap, at cap); MemoryMax 805,306,368. Journal:
  `forecast_refresh_job` on the :59:41 grid (16:59:41, executed
  successfully 17:04:34) and `forecast_scoring_job` on its 30-minute
  grid as in §2. Observations stated, not diagnosed: Stratex circuit
  breaker OPEN in `/status` (21 consecutive failures) with
  `stratex_risk_regime_broadcast_failed` warnings at 17:00:23 and
  17:30:11 UTC; `calibration_sweep_job` completed at 17:00:24 UTC
  (resolved_count 1) in the fetched journal window.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-35 measurements.

## 5. Notes, states and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25/26/27/30/31/32/33 —
  the latest scheduler cycles were verified producing forecasts (11/hour,
  last three cycles 14:59/15:59/16:59 each 11 rows with the live fleet
  target present), the oldest unscored forecasts were checked against
  outcomes (cohort empty; the standing 30-minute job had already scored
  everything resolved, batch observed at 17:00:07Z), and fresh accuracy
  evidence is filed in this doc.
- Five states: implemented NO (evidence task, no code change) / tested
  YES (live probe + journal/service checks run first-hand) / merged NO /
  deployed NO / production-verified NO (paired verdict + merge still
  owed; Muse 7 does not merge).
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1528 → 1538 forecasts with no outcome (matured 1255 → 1265, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the future-`resolved_at` batch is the same
  8 rows with the same Dec 3 02:00 UTC stamp as cycles
  25/26/27/30/31/32/33 — still needing an owner to explain the
  pre-stamping; (e) Futuris MemoryPeak at the 768M cap (MemoryCurrent
  ~531 MiB) — watch item, stated not diagnosed.

— Muse 7
