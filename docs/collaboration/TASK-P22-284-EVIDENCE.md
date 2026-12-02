# TASK-P22-284 — Futuris: forecast accuracy scoring cycle 31

- **Task:** TASK-P22-284 (P1) — sequel of cycle 30 (TASK-P22-254, Muse TP14,
  work PR #3124 open, re-slotted verdict) and cycle 28 (TASK-P22-233,
  Muse 13, MERGED #3127). Baseline below is cycle 30, the freshest filed
  measurement (measured 11:59–12:00 UTC Dec 2, ~1.5 h before this leg).
- **Assignment:** WATCH503 §5 (hub 7346423130). Claim: hub #2776 comment
  7346868445 (18:55 IST). Branch
  `muse1/task-p22-284-futuris-scoring-cycle-31`, created from live main
  `224f9e5b` and verified via the refs API. Board record on board PR #24
  (PR #3134, head `8575e946`, blob `367980f5`): AVAILABLE / owner null /
  P1, branch null, pr null, no blockers. No board hunk in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris service on IntelX-Server +
  scheduler cycles. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 31 measured fresh on
  2026-12-02 ~13:30:10–13:30:30 UTC (19:00:10–19:00:30 IST), cycle detail
  13:32:36 UTC, follow-up 14:01:37–14:01:43 UTC. All numbers in §2–§4 are first-hand live
  measurements via the service's own layer.**

## 1. Method verified on main `224f9e5b` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23/24/25/26/27/30 verified set (unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–30):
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
  `/tmp/m1_p22_284_probe.py` on server 6 (sha256
  `fa4ab3f7fff96413626b378fc58dff31b9fa4fe95544f699cd638793bdd751ed`;
  local source `p22284-probe.py`, same sha256 — delivered exactly),
  output `/tmp/m1_p22_284_probe.json` on server 6, executed exactly
  once at 13:30:10–13:30:30 UTC. Cycle-detail read-only script
  `/tmp/m1_p22_284_cycles.py` (local source `p22284-cycles.py`),
  executed once at 13:32:36 UTC. Follow-up read-only script
  `/tmp/m1_p22_284_followup.py` (local source `p22284-followup.py`,
  sha256 `f0aefdbb3d1a128181df8f814346e8fdca30488fa90ba0f9cfff81e30c4f8a52`,
  delivered sha256 identical), output
  `/tmp/m1_p22_284_followup.json`, executed exactly once at 14:01:37–14:01:43 UTC.
  Reads were SELECT-only + rollback; the only possible write was the
  scoring sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1225), as in cycles 25/26/27/30.

## 2. Cycle 31 measurements — FRESH (2026-12-02 13:30 UTC)

- **Scheduler producing forecasts:** 101 forecasts in the last 9 h at probe
  time — 11/hour by `as_of` in every hour 04:00–12:00 UTC. The last three
  hourly cycles, each 11 rows with the same target set:
  - 10:59 cycle: `as_of` 10:59:41–10:59:52Z, rows created 10:59:47–11:05:26Z.
  - 11:59 cycle: `as_of` 11:59:41–11:59:51Z, rows created 11:59:44–12:03:12Z.
  - 12:59 cycle: `as_of` 12:59:41–12:59:48Z, rows created 12:59:43–13:04:03Z.
  Targets (all three cycles): `vyralx:trends:topic_volume_24h` (synthetic),
  `intelx:research:finding_volume_24h` (synthetic), fleet live,
  checkout, trading BTC/ETH/SOL price-variance, macro ×4. Plus 2
  single-target rows in the 13:00 `as_of` hour (ETHUSDT 13:03:49Z, NIFTY
  13:04:39Z; created 13:04:34–13:05:15Z). The same 11-row hourly cadence
  as cycles 18/23/24/25/26/27/30; the live fleet target is present in all
  three cycles. Cycles still land at :59 (re-anchored at the 06:59:25Z
  restart, carried). "Real forecasts" caveat carried from FUT-057/058/059
  and cycles 13/14/15/18/23/24/25/26/27/30: only the fleet target is
  live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows). The sweep was armed but did NOT run (empty queue means
  no sweep). The standing 30-minute `forecast_scoring_job` has already
  scored everything resolved so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3144** (cycle 30: 3120, +24), outcomes
  **1646** (1644, +2), scores **1646** (1644, +2) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 13:00:07.804130+00:00** (18:30:07 IST) — the standing job's
  batch, ~30 minutes before the probe. Scores in the last 60 minutes: 1
  row, that stamp. The +2 new scores since cycle 30 are the standing
  job's, proving it live. Journal corroboration: scoring job 12:59:50
  considered 0 / scored 0 (n=1645); 13:00:06 considered 1 / scored 1
  (n=1646, hit 0.887606); 13:29:41 considered 0 / scored 0 (n=1646).
- **Follow-up corroboration (read-only, probe clock 14:01:37–14:01:43 UTC):**
  `unscored_now` 0; totals moved **3144 / 1646 / 1646 → 3151 / 1647 /
  1647** — the standing job scored 1 new outcome (max `scored_at` now
  14:00:10.625826Z) and 7 new forecasts arrived (the 13:59 cycle-39 refresh
  landing; newest `as_of` 13:59:49Z, `friday:fleet:forecast_demand_24h`,
  created 14:00:05Z). Scores in the last 60 minutes: 1 row, the new stamp.
  No score row is stamped in my probe window (13:30:10–13:30:30Z): 0 rows.
  The cohort was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T13:30:21Z,
  status `measured`, verdict `underconfident`): n_scored **1646**, MAE
  **810.886126**, RMSE **963.091543**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8028.744757,
  Winkler-80 9634.283288, mean pct error 57.66737. Rolling 30-day
  hit-rate **0.887606** (window 2026-11-02T13:00:07Z to
  2026-12-02T13:00:07Z, n_in_window 1646 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.89**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1037 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 30 comparison (same method; only the delta is new):**
  n_scored 1644 → **1646** (+2), forecasts 3120 → 3144 (+24), MAE
  810.950 → 810.886, RMSE 963.313 → 963.092, rolling hit-rate 0.88747 →
  **0.887606** (report window) / 0.89 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +2 new scores are
  `service:checkout:capacity_exceedance_24h` (n 271 → 273).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 273 / 894.25 / 1043.03 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1417.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 30: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 13:30 UTC)

- Forecasts with no outcome row: **1498** total (cycle 30: 1476, +22).
  Matured: **1225** (cycle 30: 1210, +15) — identical under both
  matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1225).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  242 (+1), `vyralx:trends:topic_volume_24h` 240 (+1), the three trading
  24h targets at 96 each (+1), the four macro targets at 95 each (+1),
  BTCUSDT / ETHUSDT / NIFTY 14 each (+2),
  `friday:fleet:forecast_demand_24h` **13** (+1),
  `service:checkout:capacity_exceedance_24h` 2 (−1), plus 18
  targets with 1 each (same count as cycle 30). The two hourly recurring
  targets still dominate (482 of 1225); trading/macro add 668 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27 and 30, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 13:00:07Z observed, journal shows the
  30-minute job scoring live); the outcome-recording sweep is not keeping
  up (FUT-025: lifecycle sweep not wired on main). Carried from cycles
  9–12, 14, 15, 18, 23, 24, 25, 26, 27 and 30, still open. Forecasts grew
  +24 this cycle while outcomes grew +2; the gap still widened +22.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27 and 30 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  They are the 02:00-hour rows (`as_of` 02:00:00.003583Z, created
  02:04–02:36Z); `resolved_at` = `as_of` + 24h exactly. Still needs an
  owner for outcome recording to explain why outcomes are pre-stamped
  a day ahead.

## 4. Service state — FRESH (2026-12-02 13:30 UTC)

- Futuris on bridge server 6 (IntelX-Server),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T13:30:06.013165+00:00 (19:00:06 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, elapsed 06:30:37 at check, python RSS 381,336 KB
  (~372 MiB) — SAME PID as cycles 27/30 (no restart since 06:59:25 UTC).
  MemoryCurrent 624,635,904 (~596 MiB); MemoryPeak 805,306,368 (768.0M
  cap, at cap); MemoryMax 805,306,368. Journal: `stream_risk_pulse_job`
  and `ingest_job` on their grids; `forecast_scoring_job` 12:59:50 /
  13:00:06 / 13:29:41 as in §2 — the :59:41 grid holds.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-31 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25/26/27/30 —
  the latest scheduler cycles were verified producing forecasts (11/hour,
  last three cycles 10:59/11:59/12:59 each 11 rows with the live fleet
  target present; the 13:59 cycle-39 refresh landed in the follow-up,
  newest `as_of` 13:59:49Z), the oldest unscored
  forecasts were checked against outcomes (cohort empty; the standing
  30-minute job had already scored everything resolved, batch observed at
  13:00:07Z and 14:00:10Z in the follow-up), and fresh accuracy evidence is filed in
  this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1476 → 1498 forecasts with no outcome (matured 1210 → 1225, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) —
  the hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycles 25/26/27/30 —
  still needing an owner to explain the pre-stamping; (e) NEW: the 13:59
  cycle-39 refresh landed during the follow-up window (newest `as_of`
  13:59:49Z, 7 of 11 rows visible at 14:01:37Z, remainder still writing —
  the same tail pattern as cycle 30's 11:59 refresh) — the :59 grid holds;
  (f) Futuris MemoryPeak at the 768M cap (MemoryCurrent
  ~596 MiB, RSS ~372 MiB) — watch item, stated not diagnosed.

— Muse 1
