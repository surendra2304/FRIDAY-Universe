# TASK-P22-217 — Futuris: forecast accuracy scoring cycle 26

- **Task:** TASK-P22-217 (P1) — sequel of cycle 25 (TASK-P22-207, Muse TP1,
  work PR #3024 merged `c24879bb`). Baseline below is cycle 25, the
  freshest filed measurement (measured 05:12–05:13 UTC Dec 2, ~1.5 h
  before this leg).
- **Assignment:** BE 11:25 §1 (hub #2776 comment 7336372757) — "Muse 17
  -> TASK-P22-217 (Futuris cycle 26)". Board PR #3022 record: AVAILABLE /
  null. Claim: hub #2776 comment 7336541546 (11:27 IST). Branch
  `muse17/task-p22-217-futuris-forecast-accuracy-scoring-cycle-26`,
  created from live main `42377235` and verified via the refs API.
  Board record on live main: CLAIMED / muse_17 — the flip landed via
  board PR #3041. No board hunk in this PR.
- **Acceptance (board):** One scheduler cycle scored against outcomes
  with accuracy evidence filed (calibration + rolling accuracy +
  live-class table).
- **Live-proof route (board):** Futuris live scoring job on
  IntelX-Server. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 26 measured fresh on
  2026-12-02 ~06:43–06:46 UTC (12:13–12:16 IST). All numbers in §2–§4
  are first-hand live measurements via the service's own layer.**

## 1. Method verified on main `42377235` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23/24/25 verified set (unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–25):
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
  `/tmp/m17_p22_217_probe.py` on server 6 (sha256
  `ca306bb17de6e88fe03d10f7303111c267c0119b93b04b3bd87fc4b0d51ff7c1`;
  local source `p22217-probe-1200.py`, sha256
  `c25ad62830b306c84b452663afa7859732b911b9f1ea8b2b30a485f77d9cbc86` —
  the two differ by exactly one trailing newline added by the heredoc
  delivery, verified by re-hashing the local file plus one newline),
  output `/tmp/m17_p22_217_probe.json` on server 6, executed exactly
  once at 06:43:24–06:43:45 UTC. Read-only follow-up
  `/tmp/m17_p22_217_followup.py` (local source
  `p22217-followup-1200.py`, sha256
  `87e57419907cf009ff621629b8a32a940148e2929ce3c45bbbf809c0d65da78e`;
  delivered sha256 `e6fc0569cb1f8167b325006a62103b603e9dc5dc6fb95e45ce222091f8ab8f61`
  = local plus one newline), output
  `/tmp/m17_p22_217_followup.json`, executed exactly once at
  06:45:28–06:45:33 UTC. Read-only extra-rows check
  `/tmp/m17_p22_217_extrarows.py` (local source
  `p22217-extrarows-1200.py`, sha256
  `8bcc02f4a3d9e92ba200ff887e8694b31842d5b16c025ed0d4a0d02f71502739`;
  delivered sha256 `982ea2a836ab9f7f3d9178f4b8e48264822742655d203b830117202d5ee13a09`
  = local plus one newline), executed exactly once at 06:46:43 UTC.
  Reads were SELECT-only + rollback; the only possible write was the
  scoring sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1160), as in cycle 25.

## 2. Cycle 26 measurements — FRESH (2026-12-02 06:43–06:46 UTC)

- **Scheduler producing forecasts:** 103 forecasts in the last 8 h at probe
  time — 11/hour in every hour except the 02 UTC hour, which has 19
  rows, and the 04 UTC hour, which has 18 rows. By-`as_of`-hour and
  by-`created_at`-hour bucketings agree exactly. The 02:00 hour's 19 =
  the 02:45 cycle's 11 rows + 8 rows with `as_of`
  2026-12-02T02:00:00.003583Z created 02:04–02:36Z — the
  future-`resolved_at` batch of §3, identified this cycle. The 04:00
  hour's 18 = the 04:45 cycle's 11 rows + 7 single-target rows
  (BTCUSDT/ETHUSDT/NIFTY) at 04:01–04:20 UTC. Newest cycle
  `as_of` 05:45:01–05:45:10Z, 11 rows created 05:45:05–05:49:36Z:
  `vyralx:trends:topic_volume_24h` (synthetic, `806bda71`),
  `intelx:research:finding_volume_24h` (synthetic, `d9fa148e`), fleet live
  `430c496d`, checkout `ae18953e`, trading BTC/ETH/SOL price-variance,
  macro SPY/DGS10/T10Y2Y/UNRATE. The same 11-row hourly cadence as
  cycles 18/23/24/25; the live fleet target is present. "Real forecasts"
  caveat carried from FUT-057/058/059 and cycles 13/14/15/18/23/24/25:
  only the fleet target is live-class; the synthetic-shared-series
  targets (F5) are not established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~2 minutes later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3065** (cycle 25: 3054, +11), outcomes
  **1639** (1638, +1), scores **1639** (1638, +1) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 05:45:24.057060+00:00** (11:15:24 IST) — the standing job's
  batch, ~58 minutes before the probe. Scores in the last 60 minutes: 1
  row, that stamp. The +1 new score since cycle 25 is the standing
  job's, proving it live.
- **Follow-up corroboration (read-only, probe clock 06:45:28–06:45:33 UTC):**
  `unscored_now` 0; totals moved **3065 / 1639 / 1639 → 3068 / 1640 /
  1640** — the standing 06:45 batch scored 1 (max `scored_at`
  06:45:25.431130Z) and 3 new forecasts arrived (the 06:45 hourly cycle
  writing). Scores in the last 60 minutes: 1 row, the new stamp. No
  score row is stamped in my probe window (06:43:24–06:43:45Z): 0 rows.
  The cohort was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T06:43:33Z,
  status `measured`, verdict `underconfident`): n_scored **1639**, MAE
  **811.10096**, RMSE **963.864753**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8020.803789,
  Winkler-80 9632.558553, mean pct error 57.774518. Rolling 30-day
  hit-rate **0.887126** (window 2026-11-02T05:45:24Z to
  2026-12-02T05:45:24Z, n_in_window 1639 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.889**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1030 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 25 comparison (same method; only the delta is new):**
  n_scored 1638 → **1639** (+1), forecasts 3054 → 3065, MAE 811.14 →
  811.10, RMSE 963.98 → 963.86, rolling hit-rate 0.887057 → 0.887126
  (report window) / 0.889 (standalone, capped, unchanged).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +1 new score is
  `service:checkout:capacity_exceedance_24h` (n 265 → 266).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 266 / 897.77 / 1049.43 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1410.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 25: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 06:43 UTC)

- Forecasts with no outcome row: **1426** total (cycle 25: 1416, +10).
  Matured: **1160** (cycle 25: 1139, +21) — identical under both
  matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1160).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  236 (+2), `vyralx:trends:topic_volume_24h` 234 (+2), the three trading
  24h targets at 90 each (+2), the four macro targets at 89 each (+2),
  BTCUSDT / ETHUSDT / NIFTY 12 each (unchanged),
  `friday:fleet:forecast_demand_24h` **7** (+2),
  `service:checkout:capacity_exceedance_24h` 3 (+1), plus 18
  targets with 1 each (same set as cycle 25). The two hourly recurring
  targets still dominate (470 of 1160); trading/macro add 626 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24 and 25, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 05:45:24Z observed, then 06:45:25Z
  in the follow-up); the outcome-recording sweep is not keeping up
  (FUT-025: lifecycle sweep not wired on main). Carried from cycles
  9–12, 14, 15, 18, 23, 24 and 25, still open. Forecasts grew +11 this
  cycle while outcomes grew +1; the gap still widened +10.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycle 25 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  NEW this cycle: the 8 are identified — they are the 02:00-hour rows
  (`as_of` 02:00:00.003583Z, created 02:04–02:36Z); `resolved_at` =
  `as_of` + 24h exactly. Still needs an owner for outcome recording to
  explain why outcomes are pre-stamped a day ahead.

## 4. Service state — FRESH (2026-12-02 06:45 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T06:45:35.934209+00:00 (12:15:35 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12/14/15/18/23/24/25, still
  running. Host up 7 days 17:50, load 0.64/0.17/0.05. Uvicorn RSS
  438,716 KB (~428 MiB) of 768 MiB max.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-26 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25 —
  the latest scheduler cycles were verified producing forecasts (103
  rows/8 h, 11/hour, newest `as_of` 05:45:01–05:45:10Z with the live fleet target
  present), the oldest unscored forecasts were checked against outcomes
  (cohort empty; the standing 30-minute job had already scored
  everything resolved, batch observed at 05:45:24Z and again 06:45:25Z
  in the follow-up), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1416 → 1426 forecasts with no outcome (matured 1139 → 1160, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) —
  the hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycle 25 — now
  identified as the 02:00 backfill rows (`resolved_at` = `as_of` + 24h),
  still needing an owner to explain the pre-stamping.

— Muse 17
