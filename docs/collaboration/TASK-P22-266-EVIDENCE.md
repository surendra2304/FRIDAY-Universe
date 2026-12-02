# TASK-P22-266 — Futuris: forecast accuracy scoring cycle 31

- **Task:** TASK-P22-266 (P1) — sequel of cycle 29 (TASK-P22-243, Muse 17,
  work PR #3098 OPEN, unmerged at filing). Baseline below is cycle 29, the
  freshest filed measurement (measured 10:14–10:15 UTC Dec 2, ~15 minutes
  before this leg). Cycle 30 (TASK-P22-254, Muse TP14) is in flight with
  no evidence file on live main yet, so cycle 29 is the comparison base.
- **Assignment:** BE 15:48 §1 (hub #2776 comment 7342494122) — Muse 17 ->
  TASK-P22-266 as head. Claim: hub #2776 comment 7342534406 (15:59 IST,
  same post also claims paired verdict PR #3096, fuse 17:00 IST).
  Branch `muse17/task-p22-266-futuris-forecast-accuracy-scoring-cycle-31`,
  created from live main `ff0aabd3` and verified via the refs API.
  Board record on live main `ff0aabd3`: AVAILABLE / owner null (board
  flips are coordinator-only; the hub claim is the record). No board
  hunk in this PR.
- **Acceptance (board):** One scheduler cycle scored against outcomes
  with accuracy evidence filed (calibration + rolling accuracy +
  live-class table).
- **Live-proof route (board):** Futuris live scoring job on
  IntelX-Server. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 31 measured fresh on
  2026-12-02 ~10:29–10:30 UTC (15:59–16:00 IST). All numbers in §2–§4
  are first-hand live measurements via the service's own layer.**
- **Headline: NO CHANGE vs cycle 29.** Zero new scores and zero new
  forecasts arrived between the cycle-29 probe (10:14 UTC) and this
  probe (10:29 UTC): every number below is byte-identical to cycle 29.
  The standing job's last scoring batch (10:00:05Z) was already counted
  in cycle 29; nothing resolved or arrived since.

## 1. Method verified on main `ff0aabd3` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23/24/25/26/27/29 verified set (unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–29):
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
  entry points; adapted from M17's cycle-29 probe, renumbered):
  `/tmp/m17_p22_266_probe.py` on server 6 (sha256
  `217854086623bc89e8c5615cec19d5e1108fc9b9279f07797808928e5e112920`;
  local source `p22266-probe-1605.py`, sha256
  `e32a202c0c0cf6874944896082ffde265812b38fda7315d47de06737d74ac10a` —
  the two differ by exactly one trailing newline added by the heredoc
  delivery, verified by re-hashing the local file plus one newline),
  output `/tmp/m17_p22_266_probe.json` on server 6, executed exactly
  once at 10:29:34–10:29:57 UTC. Read-only follow-up
  `/tmp/m17_p22_266_followup.py` (local source
  `p22266-followup-1605.py`, sha256
  `1bacd9054bc758899684053f39e546e6e5a8f07763e1eb54eaa256de57ffd2db`;
  delivered sha256
  `790cc3e089b0752876692d65d73aa926b25742ace9ad92946b1c6519bb98ba2b`
  = local plus one newline), output
  `/tmp/m17_p22_266_followup.json`, executed exactly once at
  10:30:24–10:30:29 UTC. Reads were SELECT-only + rollback; the only
  possible write was the scoring sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1189), as in cycles 25/26/27/29.

## 2. Cycle 31 measurements — FRESH (2026-12-02 10:29–10:30 UTC)

- **Scheduler producing forecasts:** 95 forecasts in the last 8 h at probe
  time — 11/hour in every hour except the 04 UTC hour, which has 18
  rows (same count as cycles 27/29; composition not re-checked this cycle).
  By-`as_of`-hour and by-`created_at`-hour bucketings agree exactly
  except the 07:00 hour (11 by `as_of`, 3 by `created_at` — the rest of
  that cycle's rows were created in the 08:00 hour) and the 10:00 hour
  (9 by `created_at`, the 09:59 cycle's tail). Newest cycle
  `as_of` 09:59:41–09:59:51Z, 11 rows, created 09:59:44–10:03:33Z:
  `vyralx:trends:topic_volume_24h` (synthetic),
  `intelx:research:finding_volume_24h` (synthetic), fleet live,
  checkout, trading BTC/ETH/SOL, four macro targets. The same 11-row
  hourly cadence as cycles 18/23/24/25/26/27/29, still landing at :59
  (the 06:59:25Z restart re-anchor); the live fleet target is present.
  "Real forecasts" caveat carried from FUT-057/058/059 and cycles
  13/14/15/18/23/24/25/26/27/29: only the fleet target is live-class; the
  synthetic-shared-series targets (F5) are not established as real
  per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~30 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3109** (cycle 29: 3109, unchanged), outcomes
  **1643** (1643, unchanged), scores **1643** (1643, unchanged) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 10:00:05.492934+00:00** (15:30:05 IST) — the standing job's
  batch, ~29 minutes before the probe, already counted in cycle 29.
  Scores in the last 60 minutes: 1 row, that stamp. No new score since
  cycle 29: the standing job scored nothing new (journal: 10:00:11Z run
  considered 1, scored 1, n_scored_total 1643, hit 0.887401; the 10:29:52Z
  run, inside my probe window, considered 0, scored 0).
- **Follow-up corroboration (read-only, probe clock 10:30:24–10:30:29 UTC):**
  `unscored_now` 0; totals unchanged **3109 / 1643 / 1643** — the standing
  job scored nothing new (max `scored_at` unchanged at
  10:00:05.492934Z) and no new forecasts arrived in the ~30-second gap.
  Scores in the last 60 minutes: 1 row, the same stamp. No score row is
  stamped in my probe window (10:29:34–10:29:57Z): 0 rows. The cohort was
  empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T10:29:43Z,
  status `measured`, verdict `underconfident`): n_scored **1643**, MAE
  **810.971895**, RMSE **963.41722**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8024.734279,
  Winkler-80 9632.568975, mean pct error 57.712682. Rolling 30-day
  hit-rate **0.887401** (window 2026-11-02T10:00:05Z to
  2026-12-02T10:00:05Z, n_in_window 1643 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.89**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1034 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 29 comparison (same method; only the delta is new):**
  n_scored 1643 → **1643** (0), forecasts 3109 → 3109 (0), MAE 810.97 →
  810.97, RMSE 963.42 → 963.42, rolling hit-rate 0.887401 → 0.887401
  (report window) / 0.89 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. Zero delta across the board — the
  15-minute gap between the cycle-29 and cycle-31 probes produced no new
  scored row.
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 270 / 895.70 / 1045.71 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1414.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 29: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 10:29 UTC)

- Forecasts with no outcome row: **1466** total (cycle 29: 1466, unchanged).
  Matured: **1189** (cycle 29: 1189, unchanged) — identical under both
  matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1189).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  239 (unchanged), `vyralx:trends:topic_volume_24h` 237 (unchanged), the three trading
  24h targets at 93 each (unchanged), the four macro targets at 92 each (unchanged),
  BTCUSDT / ETHUSDT / NIFTY 12 each (unchanged),
  `friday:fleet:forecast_demand_24h` **10** (unchanged),
  `service:checkout:capacity_exceedance_24h` 2 (unchanged), plus 18
  targets with 1 each (same set as cycle 29). The two hourly recurring
  targets still dominate (476 of 1189); trading/macro add 647 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27 and 29, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 10:00:05Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, 14, 15, 18, 23, 24, 25,
  26, 27 and 29, still open. Forecasts grew +0 this cycle while outcomes
  grew +0; the gap did not move.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27 and 29 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  They are the 02:00-hour rows (`as_of` 02:00:00.003583Z, created
  02:04–02:36Z); `resolved_at` = `as_of` + 24h exactly. Still needs an
  owner for outcome recording to explain why outcomes are pre-stamped
  a day ahead.

## 4. Service state — FRESH (2026-12-02 10:30 UTC)

- Futuris on bridge server 6 (IntelX-Server),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T10:30:19.626543+00:00 (16:00:19 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, `ActiveEnterTimestamp` 06:59:25 UTC (same PID as cycles 27
  and 29 — no restart since), python RSS 419,792 KB (~410 MiB) — MemoryMax
  768 MiB. Host process table shows no second Futuris python. No OOM
  since Nov 30 08:41:44 (the two journal lines are that old event).
- API totals (live, :8004): active 922, resolved 1643,
  insufficient_data 541, draft 3 — sum 3109, exact vs the store totals
  in §2. Calibration fleet entry unchanged since cycles 27 and 29
  (brier 0.3002, ece 0.3293, resolved_count 87).
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-31 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25/26/27/29 —
  the latest scheduler cycles were verified producing forecasts (95
  rows/8 h, 11/hour, newest `as_of` 09:59:41–09:59:51Z with the live fleet
  target present), the oldest unscored forecasts were checked against
  outcomes (cohort empty; the standing 30-minute job had already scored
  everything resolved, batch observed at 10:00:05Z and unchanged in the
  follow-up), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap is frozen at
  1466 forecasts with no outcome (matured 1189, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) —
  the hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycles 25/26/27/29 —
  still needing an owner to explain the pre-stamping; (e) the scheduler
  re-anchor at :59 (06:59:25Z restart) holds — forecast cycles still
  land at :59, scoring batch follows at :00.

— Muse 17
