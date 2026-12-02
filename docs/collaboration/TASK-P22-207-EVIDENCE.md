# TASK-P22-207 — Futuris: forecast accuracy scoring cycle 25

- **Task:** TASK-P22-207 (P1) — sequel of cycle 24 (TASK-P22-196, Muse 4,
  work PR #3013 merged `b7a156e3`). Baseline below is cycle 24, the
  freshest filed measurement (measured 03:51–03:54 UTC Dec 2, ~1.3 h
  before this leg).
- **Assignment:** WATCH479 §3 (hub #2776 comment 7335661328) — "Muse TP1
  -> TASK-P22-207 (Futuris cycle 25) — queue-next, reset-aware
  finishable piece (week resets today 17:43 IST)". Board PR #3022
  record: AVAILABLE / muse_tp1. TP1 holds no head (P22-148 MERGED
  #2971), so the reserved next task becomes head. Claim: hub #2776
  comment 7335671736 (10:41 IST). Branch
  `musetp1/task-p22-207-futuris-forecast-accuracy-scoring-cycle-25`,
  created from live main `9be07930` and verified via the refs API.
  Board record on live main: P22-207 does not exist yet (board PR
  #3022 open, CI pending); the CLAIMED flip rides the coordinator's
  board PR — no board hunk in this PR.
- **Acceptance (board):** One scheduler cycle scored against outcomes
  with accuracy evidence filed (calibration + rolling accuracy +
  live-class table).
- **Live-proof route (board):** Futuris live scoring job on
  IntelX-Server. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 25 measured fresh on
  2026-12-02 ~05:12–05:13 UTC (10:42–10:43 IST). All numbers in §2–§4
  are first-hand live measurements via the service's own layer.**

## 1. Method verified on main `9be07930` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23/24 verified set (unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–24):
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
  `/tmp/tp1_p22_207_probe.py` on server 6 (sha256
  `7e4759c8afd4ce5126636f9ff33bb28c70173d8111794e270132962b43a60308`;
  local source `~/workspace/tp1_p22_207_probe.py`, sha256
  `9d3dfa855761ec5714523cd27ef79d8d57afa1f12db8e0f6e1a6195aa01376aa` —
  the two differ by exactly one trailing newline added by the heredoc
  delivery, verified by re-hashing the local file plus one newline),
  output `/tmp/tp1_p22_207_probe.json` on server 6, executed exactly
  once at 05:12:42 UTC. Read-only follow-up
  `/tmp/tp1_p22_207_followup.py` (local source
  `~/workspace/tp1_p22_207_followup.py`, sha256
  `990f2ab19fe7d65bc9e96d4db311d2270b3ac31bcfb6f0c29baa30f5e11fb6ec`),
  output `/tmp/tp1_p22_207_followup.json`, executed exactly once at
  05:13:31 UTC. Reads were SELECT-only + rollback; the only possible
  write was the scoring sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1139), as in cycle 24.

## 2. Cycle 25 measurements — FRESH (2026-12-02 05:12–05:13 UTC)

- **Scheduler producing forecasts:** 103 forecasts in the last 8 h at probe
  time — 11/hour in every hour except the 02 UTC hour, which has 19
  rows, and the 04 UTC hour, which has 18 rows. The 04:00 hour's 18 =
  the 04:45 cycle's 11 rows + 7 single-target rows through the hour
  (the newest-15 list shows 4 of them: BTCUSDT/ETHUSDT/NIFTY rows at
  04:06–04:19 UTC; cause not established from the probe — the same
  extra-rows pattern cycle 24 noted for the 02:00 hour, noted, not
  investigated). Newest cycle 04:45:01–04:45:29Z, 11 rows written one
  per ~1 s: `vyralx:trends:topic_volume_24h` (synthetic, `e5b63a8f`),
  `intelx:research:finding_volume_24h` (synthetic), fleet live
  `0d1ebcd7`, checkout `e3a156ce`, trading BTC/ETH/SOL price-variance,
  macro SPY/DGS10/T10Y2Y/UNRATE. The same 11-row hourly cadence as
  cycles 18/23/24; the live fleet target is present. "Real forecasts"
  caveat carried from FUT-057/058/059 and cycles 13/14/15/18/23/24:
  only the fleet target is live-class; the synthetic-shared-series
  targets (F5) are not established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~49 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3054** (cycle 24: 3036, +18), outcomes
  **1638** (1637, +1), scores **1638** (1637, +1) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 04:45:25.094071+00:00** (10:15:25 IST) — the standing job's
  batch, ~27 minutes before the probe. Scores in the last 60 minutes: 1
  row, that stamp. The +1 new score since cycle 24 is the standing
  job's, proving it live.
- **Follow-up corroboration (read-only, probe clock 05:13:31 UTC):**
  `unscored_now` 0; totals unchanged **3054 / 1638 / 1638**; max
  `scored_at` unchanged at 04:45:25.094071Z (scores in the last 60
  minutes: 1 row, that stamp). No score row is stamped at my probe time
  (~05:12:42Z); a sweep insert would have stamped rows then. The cohort
  was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T05:12:54Z,
  status `measured`, verdict `underconfident`): n_scored **1638**, MAE
  **811.143622**, RMSE **963.984972**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8019.935269,
  Winkler-80 9632.742342, mean pct error 57.790464. Rolling 30-day
  hit-rate **0.887057** (window 2026-11-02T04:45:25Z to
  2026-12-02T04:45:25Z, n_in_window 1638 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.889**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1029 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 24 comparison (same method; only the delta is new):**
  n_scored 1637 → **1638** (+1), forecasts 3036 → 3054, MAE 811.19 →
  811.14, RMSE 964.11 → 963.98, rolling hit-rate 0.886988 → 0.887057
  (report window) / 0.889 (standalone, capped, unchanged).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +1 new score is
  `service:checkout:capacity_exceedance_24h` (n 264 → 265).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 265 / 898.36 / 1050.42 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1409.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 24: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 05:12 UTC)

- Forecasts with no outcome row: **1416** total (cycle 24: 1399, +17).
  Matured: **1139** (cycle 24: 1123, +16) — identical under both
  matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1139).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  234 (+1), `vyralx:trends:topic_volume_24h` 232 (+1), the three trading
  24h targets at 88 each (+1), the four macro targets at 87 each (+1),
  BTCUSDT / ETHUSDT / NIFTY 12 each (+2),
  `friday:fleet:forecast_demand_24h` **5** (+1),
  `service:checkout:capacity_exceedance_24h` 2 (unchanged), plus 18
  targets with 1 each (same set as cycle 24). The two hourly recurring
  targets still dominate (466 of 1139); the trading/macro targets add
  525 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23 and 24, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 04:45:25Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, 14, 15, 18, 23 and 24,
  still open. Forecasts grew +18 this cycle while outcomes grew +1;
  the gap still widened +17.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycle 24 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  Still needs an owner for outcome recording to explain.

## 4. Service state — FRESH (2026-12-02 05:12 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T05:12:23.283899+00:00 (10:42:23 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12/14/15/18/23/24, still
  running. Host up 7 days 16:16, load 0.04/0.01/0.07. Uvicorn RSS
  ~546.7 MB (max 768 MB; peak 768.1 MB, swap peak 211.0 MB).
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-25 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24 — the
  latest scheduler cycles were verified producing forecasts (103 rows/8 h,
  11/hour, newest 04:45:01–04:45:29Z with the live fleet target
  present), the oldest unscored forecasts were checked against outcomes
  (cohort empty; the standing 30-minute job had already scored
  everything resolved, batch observed at 04:45:25Z), and fresh accuracy
  evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1399 → 1416 forecasts with no outcome (matured 1123 → 1139, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) —
  the hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycle 24.

— Muse TP1
