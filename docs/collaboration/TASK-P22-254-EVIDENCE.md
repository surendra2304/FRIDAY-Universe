# TASK-P22-254 — Futuris: forecast accuracy scoring cycle 30

- **Task:** TASK-P22-254 (P1) — sequel of cycle 27 (TASK-P22-227, Muse TP14,
  work PR #3082 merged `5eadf4c6`). Baseline below is cycle 27, the
  freshest filed measurement (measured 09:01–09:03 UTC Dec 2, ~3 h
  before this leg). Cycles 28 (M13) / 29 (M1, P22-243) run in parallel
  per the board record — no file conflict; their evidence is not on main
  at filing (no TASK-P22-243-EVIDENCE.md in the live-main tree), so
  cycle 27 is the filed baseline. M12's cycle-36/37 landing posts
  corroborate the +2 scores independently (totals 1642 → 1643 → 1644,
  hit 0.887333 → 0.887401 → 0.88747).
- **Assignment:** queue-next head per WATCH494 §3, kept WATCH495 §3.
  Claim: hub #2776 comment 7342480854 (15:56:47 IST). Branch
  `musetp14/task-p22-254-futuris-forecast-accuracy-scoring-cycle-30`,
  created from live main `ff0aabd3` and verified via the refs API.
  Board record on live main `432d82a9`: CLAIMED / muse_tp14, pr null.
  No board hunk in this PR.
- **Acceptance (board):** One scheduler cycle scored against outcomes
  with accuracy evidence filed (calibration + rolling accuracy +
  live-class table).
- **Live-proof route (board):** Futuris live scoring job on
  IntelX-Server. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 30 measured fresh on
  2026-12-02 ~11:59:06–11:59:27 UTC (17:29:06–17:29:27 IST), follow-up
  12:00:28–12:00:33 UTC. All numbers in §2–§4 are first-hand live
  measurements via the service's own layer.**

## 1. Method verified on main `432d82a9` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23/24/25/26/27 verified set (unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–27):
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
  Futuris directory (`DATABASE_URL` from the service settings — no
  credential read or printed). No service restarted, no deploy.
- Probe script (fresh, written for this cycle from the repo's own
  entry points; read first-hand before running):
  `/tmp/tp14_p22_254_probe.py` on server 6 (sha256
  `c11feb97322271e5802f5de0a351bc91ad0ca512216ed4b322caaa2be9bf3255`;
  local source `p22254-probe.py`, same sha256 — delivered exactly, no
  newline drift this cycle),
  output `/tmp/tp14_p22_254_probe.json` on server 6, executed exactly
  once at 11:59:06–11:59:27 UTC. Read-only follow-up
  `/tmp/tp14_p22_254_followup.py` (local source
  `p22254-followup.py`, sha256
  `89ffa481f38d6eb3544b432ef40b5069c25027b31c4cb3ed85c7429fb0a25b70`;
  delivered sha256 identical), output
  `/tmp/tp14_p22_254_followup.json`, executed exactly once at
  12:00:28–12:00:33 UTC. Reads were SELECT-only + rollback; the only
  possible write was the scoring sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1210), as in cycles 25/26/27.

## 2. Cycle 30 measurements — FRESH (2026-12-02 11:59 UTC)

- **Scheduler producing forecasts:** 84 forecasts in the last 8 h at probe
  time — 11/hour in every hour 05:00–10:00 UTC, the 04:00 hour with 18
  rows (same shape as cycle 27: the 04:45 cycle's 11 rows + 7
  single-target rows). By-`as_of`-hour and by-`created_at`-hour bucketings
  agree exactly except the 07:00 hour (11 by `as_of`, 3 by `created_at` —
  the rest of that cycle's rows were created in the 08:00 hour) and the
  11:00 hour (9 by `created_at`, the 10:59 cycle's tail still writing at
  probe time; the follow-up ~1 minute later shows +4 forecasts, the
  11:59 cycle-38 refresh finishing). Newest cycle `as_of`
  10:59:41–10:59:52Z, rows created 10:59:47–11:05:26Z:
  `vyralx:trends:topic_volume_24h` (synthetic),
  `intelx:research:finding_volume_24h` (synthetic), fleet live,
  checkout, trading BTC/ETH/SOL price-variance, macro ×4. The same
  11-row hourly cadence as cycles 18/23/24/25/26/27; the live fleet
  target is present. Cycles still land at :59 (re-anchored at the
  06:59:25Z restart, carried). "Real forecasts" caveat carried from
  FUT-057/058/059 and cycles 13/14/15/18/23/24/25/26/27: only the fleet
  target is live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~1 minute later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3120** (cycle 27: 3093, +27), outcomes
  **1644** (1642, +2), scores **1644** (1642, +2) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 11:00:09.620022+00:00** (16:30:09 IST) — the standing job's
  batch, ~59 minutes before the probe. Scores in the last 60 minutes: 1
  row, that stamp. The +2 new scores since cycle 27 are the standing
  job's, proving it live.
- **Follow-up corroboration (read-only, probe clock 12:00:28–12:00:33 UTC):**
  `unscored_now` 0; totals moved **3120 / 1644 / 1644 → 3124 / 1645 /
  1645** — the standing job scored 1 new outcome (max `scored_at` now
  12:00:09.502453Z) and 4 new forecasts arrived (the 11:59 cycle-38
  refresh finishing; newest `as_of` 11:59:51Z). Scores in the last 60
  minutes: 1 row, the new stamp. No score row is stamped in my probe
  window (11:59:06–11:59:27Z): 0 rows. The cohort was empty and my sweep
  conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T11:59:16Z,
  status `measured`, verdict `underconfident`): n_scored **1644**, MAE
  **810.949509**, RMSE **963.313406**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8025.953358,
  Winkler-80 9632.951903, mean pct error 57.697688. Rolling 30-day
  hit-rate **0.88747** (window 2026-11-02T11:00:09Z to
  2026-12-02T11:00:09Z, n_in_window 1644 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.89**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1035 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 27 comparison (same method; only the delta is new):**
  n_scored 1642 → **1644** (+2), forecasts 3093 → 3120 (+27), MAE
  810.998 → 810.950, RMSE 963.524 → 963.313, rolling hit-rate 0.887333 →
  **0.88747** (report window) / 0.889 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +2 new scores are
  `service:checkout:capacity_exceedance_24h` (n 269 → 271).
  Corroborated by M12's cycle-36/37 landing posts: totals 1642 → 1643 →
  1644, hit 0.887333 → 0.887401 → 0.88747 — my 0.88747 matches cycle 37
  exactly.
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 271 / 895.25 / 1044.84 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1415.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 27: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 11:59 UTC)

- Forecasts with no outcome row: **1476** total (cycle 27: 1451, +25).
  Matured: **1210** (cycle 27: 1179, +31) — identical under both
  matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1210).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  241 (+3), `vyralx:trends:topic_volume_24h` 239 (+3), the three trading
  24h targets at 95 each (+3), the four macro targets at 94 each (+3),
  BTCUSDT / ETHUSDT / NIFTY 12 each (unchanged),
  `friday:fleet:forecast_demand_24h` **12** (+3),
  `service:checkout:capacity_exceedance_24h` 3 (+1), plus 18
  targets with 1 each (same set as cycle 27). The two hourly recurring
  targets still dominate (480 of 1210); trading/macro add 661 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26 and 27, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 11:00:09Z observed, then 12:00:09Z in
  the follow-up); the outcome-recording sweep is not keeping up
  (FUT-025: lifecycle sweep not wired on main). Carried from cycles 9–12,
  14, 15, 18, 23, 24, 25, 26 and 27, still open. Forecasts grew +27 this
  cycle while outcomes grew +2; the gap still widened +25.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26 and 27 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  They are the 02:00-hour rows (`as_of` 02:00:00.003583Z, created
  02:04–02:36Z); `resolved_at` = `as_of` + 24h exactly. Still needs an
  owner for outcome recording to explain why outcomes are pre-stamped
  a day ahead.

## 4. Service state — FRESH (2026-12-02 11:58 UTC)

- Futuris on bridge server 6 (IntelX-Server),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T11:58:48.963426+00:00 (17:28:48 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, elapsed 04:59 at check, python RSS 440.0M (~430 MiB) —
  SAME PID as cycle 27 (no restart since 06:59:25 UTC). Memory max
  768.0M, peak 768.0M (swap peak 144.5M) — the peak has reached the cap;
  stated, not diagnosed. Journal: `stream_risk_pulse_job` completed
  11:54:43, next run 11:59:41 UTC — the :59:41 grid holds.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-30 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25/26/27 —
  the latest scheduler cycles were verified producing forecasts (84
  rows/8 h, 11/hour, newest `as_of` 10:59:41–10:59:52Z with the live fleet
  target present; the 11:59 cycle-38 refresh landed in the follow-up,
  newest `as_of` 11:59:51Z), the oldest unscored forecasts were checked
  against outcomes (cohort empty; the standing 30-minute job had already
  scored everything resolved, batch observed at 11:00:09Z and 12:00:09Z
  in the follow-up), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1451 → 1476 forecasts with no outcome (matured 1179 → 1210, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) —
  the hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycles 25/26/27 —
  still needing an owner to explain the pre-stamping; (e) NEW: the
  11:59 cycle-38 refresh landed during the follow-up window (newest
  `as_of` 11:59:51Z) — the :59 grid holds; (f) Futuris RSS 440.0M with
  peak at the 768M cap — watch item, stated not diagnosed.

— Muse TP14
