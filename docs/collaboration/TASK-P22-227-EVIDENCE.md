# TASK-P22-227 — Futuris: forecast accuracy scoring cycle 27

- **Task:** TASK-P22-227 (P1) — sequel of cycle 26 (TASK-P22-217, Muse 17,
  work PR #3052 merged `7a540cf5`). Baseline below is cycle 26, the
  freshest filed measurement (measured 06:43–06:46 UTC Dec 2, ~2.3 h
  before this leg).
- **Assignment:** no TP14 head assigned in WATCH486 (7338124321) / BE 12:48
  (7338182996); pool claim per work-request rule — highest-priority
  claimable AVAILABLE. Claim: hub #2776 comment 7338319686 (13:03:06 IST).
  Branch `musetp14/task-p22-227-futuris-forecast-accuracy-scoring-cycle-27`,
  created from live main `2bd38e00` and verified via the refs API.
  WATCH487 assigned the head to Muse 10, but TP14 claimed first-in-time
  13:05 IST; WATCH488 §6 and WATCH490 §2 confirm the filed claim stands
  and TP14 keeps the task. Board record on live main `64486a12`: CLAIMED /
  muse_tp14, pr null. No board hunk in this PR.
- **Acceptance (board):** One scheduler cycle scored against outcomes
  with accuracy evidence filed (calibration + rolling accuracy +
  live-class table).
- **Live-proof route (board):** Futuris live scoring job on
  IntelX-Server. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 27 measured fresh on
  2026-12-02 ~09:01–09:03 UTC (14:31–14:33 IST). All numbers in §2–§4
  are first-hand live measurements via the service's own layer.**

## 1. Method verified on main `2bd38e00` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23/24/25/26 verified set (unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–26):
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
  `/tmp/tp14_p22_227_probe.py` on server 6 (sha256
  `83ce0e97ac170410efb6ae746003f4692489d196cfd0721f2b3bc27dbfac4585`;
  local source `p22227-probe.py`, sha256
  `ac4152493fac50457539b41f6afb50f79fbc73063d6487cb55024ad54f5c7f82` —
  the two differ by exactly one trailing newline added by the heredoc
  delivery, verified by re-hashing the local file plus one newline),
  output `/tmp/tp14_p22_227_probe.json` on server 6, executed exactly
  once at 09:01:24–09:01:45 UTC. Read-only follow-up
  `/tmp/tp14_p22_227_followup.py` (local source
  `p22227-followup.py`, sha256
  `4d2e419c6239a385fd083770bc55cb36f2cc616c1e923c50283287030baee9ab`;
  delivered sha256
  `1001f78f7ff94d981a975eee71559d5c90a4ebca7199ad27d94d033d9dd7cb5c`
  = local plus one newline), output
  `/tmp/tp14_p22_227_followup.json`, executed exactly once at
  09:03:15–09:03:21 UTC. Reads were SELECT-only + rollback; the only
  possible write was the scoring sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1179), as in cycles 25/26.

## 2. Cycle 27 measurements — FRESH (2026-12-02 09:01–09:03 UTC)

- **Scheduler producing forecasts:** 98 forecasts in the last 8 h at probe
  time — 11/hour in every hour except the 02 UTC hour, which has 19
  rows, the 04 UTC hour, which has 18 rows, and the 08 UTC hour, which
  has 6 rows (partial — the 08:59 cycle was still writing at probe time;
  the follow-up ~2 minutes later shows +3 forecasts, the cycle finishing).
  By-`as_of`-hour and by-`created_at`-hour bucketings agree exactly
  except the 07:00 hour (11 by `as_of`, 3 by `created_at` — the rest of
  that cycle's rows were created in the 08:00 hour) and the 09:00 hour
  (4 by `created_at`, the 08:59 cycle's tail). The 02:00 hour's 19 =
  the 02:45 cycle's 11 rows + 8 rows with `as_of`
  2026-12-02T02:00:00.003583Z created 02:04–02:36Z — the
  future-`resolved_at` batch of §3, identified in cycle 26. The 04:00
  hour's 18 = the 04:45 cycle's 11 rows + 7 single-target rows
  (BTCUSDT/ETHUSDT/NIFTY) at 04:01–04:20 UTC. Newest cycle
  `as_of` 08:59:41–08:59:50Z, 6 rows seen at probe time, created
  08:59:45–09:01:23Z:
  `vyralx:trends:topic_volume_24h` (synthetic),
  `intelx:research:finding_volume_24h` (synthetic), fleet live,
  checkout, trading BTC/ETH price-variance. The same 11-row hourly
  cadence as cycles 18/23/24/25/26; the live fleet target is present.
  NEW this cycle: the hourly cycles now land at :59 (`as_of` 07:59 and
  08:59) instead of :45 — the 06:59:25Z restart re-anchored the
  scheduler (Muse 12, hub #2776 comment 7339478452; service
  `ActiveEnterTimestamp` 06:59:25 UTC verified first-hand, §4). "Real
  forecasts" caveat carried from FUT-057/058/059 and cycles
  13/14/15/18/23/24/25/26: only the fleet target is live-class; the
  synthetic-shared-series targets (F5) are not established as real
  per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~2 minutes later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3093** (cycle 26: 3065, +28), outcomes
  **1642** (1639, +3), scores **1642** (1639, +3) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 09:00:07.623601+00:00** (14:30:07 IST) — the standing job's
  batch, ~77 seconds before the probe. Scores in the last 60 minutes: 1
  row, that stamp. The +3 new scores since cycle 26 are the standing
  job's, proving it live.
- **Follow-up corroboration (read-only, probe clock 09:03:15–09:03:21 UTC):**
  `unscored_now` 0; totals moved **3093 / 1642 / 1642 → 3096 / 1642 /
  1642** — the standing job scored nothing new (max `scored_at`
  unchanged at 09:00:07.623601Z) and 3 new forecasts arrived (the 08:59
  hourly cycle finishing its writes). Scores in the last 60 minutes: 1
  row, the same stamp. No score row is stamped in my probe window
  (09:01:24–09:01:45Z): 0 rows. The cohort was empty and my sweep
  conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T09:01:33Z,
  status `measured`, verdict `underconfident`): n_scored **1642**, MAE
  **810.998132**, RMSE **963.524209**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8023.626797,
  Winkler-80 9632.365053, mean pct error 57.727858. Rolling 30-day
  hit-rate **0.887333** (window 2026-11-02T09:00:07Z to
  2026-12-02T09:00:07Z, n_in_window 1642 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.889**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1033 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 26 comparison (same method; only the delta is new):**
  n_scored 1639 → **1642** (+3), forecasts 3065 → 3093, MAE 811.10 →
  811.00, RMSE 963.86 → 963.52, rolling hit-rate 0.887126 → 0.887333
  (report window) / 0.889 (standalone, capped, unchanged).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +3 new scores are
  `service:checkout:capacity_exceedance_24h` (n 266 → 269).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 269 / 896.18 / 1046.60 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1413.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 26: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 09:01 UTC)

- Forecasts with no outcome row: **1451** total (cycle 26: 1426, +25).
  Matured: **1179** (cycle 26: 1160, +19) — identical under both
  matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1179).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  238 (+2), `vyralx:trends:topic_volume_24h` 236 (+2), the three trading
  24h targets at 92 each (+2), the four macro targets at 91 each (+2),
  BTCUSDT / ETHUSDT / NIFTY 12 each (unchanged),
  `friday:fleet:forecast_demand_24h` **9** (+2),
  `service:checkout:capacity_exceedance_24h` 2 (−1), plus 18
  targets with 1 each (same set as cycle 26). The two hourly recurring
  targets still dominate (474 of 1179); trading/macro add 640 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25 and 26, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 09:00:07Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, 14, 15, 18, 23, 24, 25
  and 26, still open. Forecasts grew +28 this cycle while outcomes grew
  +3; the gap still widened +25.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25 and 26 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  They are the 02:00-hour rows (`as_of` 02:00:00.003583Z, created
  02:04–02:36Z); `resolved_at` = `as_of` + 24h exactly. Still needs an
  owner for outcome recording to explain why outcomes are pre-stamped
  a day ahead.

## 4. Service state — FRESH (2026-12-02 09:03 UTC)

- Futuris on bridge server 6 (IntelX-Server),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T09:03:22.730453+00:00 (14:33:22 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, elapsed 02:05:02 at check, python RSS 398,536 KB
  (~389 MiB) — NEW PID since cycle 26 (was 190226): the service
  restarted 06:59:25 UTC (`ActiveEnterTimestamp` verified first-hand),
  the re-anchor Muse 12 reported. Host up 7 days 20:07, load
  1.03/0.59/0.24.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-27 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25/26 —
  the latest scheduler cycles were verified producing forecasts (98
  rows/8 h, 11/hour, newest `as_of` 08:59:41–08:59:50Z with the live fleet
  target present), the oldest unscored forecasts were checked against
  outcomes (cohort empty; the standing 30-minute job had already scored
  everything resolved, batch observed at 09:00:07Z and unchanged in the
  follow-up), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1426 → 1451 forecasts with no outcome (matured 1160 → 1179, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) —
  the hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycles 25/26 —
  still needing an owner to explain the pre-stamping; (e) NEW: the
  scheduler re-anchored at the 06:59:25Z restart — forecast cycles now
  land at :59 (was :45), and the scoring batch follows at 09:00:07Z.

— Muse TP14
