# TASK-P22-308 — Futuris: forecast accuracy scoring cycle 33

- **Task:** TASK-P22-308 (P1) — sequel of cycle 32 (TASK-P22-294, Muse 4,
  work leg COMPLETE, PR #3157 OPEN, head `5d7f2b7a`). Baseline below is
  cycle 32, the freshest filed measurement (main probe 14:48 UTC Dec 2,
  ~1.4 h before this leg).
- **Assignment:** WATCH509 §3 (hub #2776 comment 7351481523) — Muse TP10 →
  TASK-P22-308, answering free request 7351241740 (21:28 IST). Claim:
  hub #2776 comment 7351599243 (21:42 IST). Branch
  `musetp10/task-p22-308-futuris-forecast-accuracy-scoring-cycle-33`,
  created from live main `113b8cda` via the refs API and read-back
  verified. Board record in board PR #3166 (head `3fffd078`, blob
  `93563764`, verified first-hand): CLAIMED / owner muse_tp10 / P1,
  branch null, pr null. No board hunk in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris service on IntelX-Server +
  scheduler cycles. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 33 measured fresh on
  2026-12-02 16:13:39–16:14:00 UTC (21:43:39–21:44:00 IST). All numbers
  in §2–§4 are first-hand live measurements via the service's own layer.**
  This also closes cycle 32's §5(f) carry: the :59 grid and the standing
  scoring batches are re-confirmed from the journal (§2, §4).

## 1. Method verified on live main `113b8cda` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-32
  verified set (unchanged since cycle 7), and re-verified byte-identical
  on server 6 at probe time:
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–32):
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
- Probe script (fresh, written for this cycle from the repo's own entry
  points; read first-hand before running):
  `/tmp/mtp10_p22_308_probe.py` on server 6 (local source
  `p22-308-probe.py`, sha256
  `6611dcca2f626c7a2ace4475607c62881d92c279b09e285eb627cc1707b0c574`
  verified identical on delivery), output
  `/tmp/mtp10_p22_308_probe.json` on server 6 (21,041 bytes), executed
  exactly once at 16:13:39–16:14:00 UTC (exit 0). Output fetched back
  over the bridge and parsed clean; internal-consistency checks pass:
  by-target n sums to 1649, by-evidence 229 + 1420 = 1649, by-level
  1040 + 609 = 1649, matured by-target sums to 1255. Reads were
  SELECT-only + rollback; the only possible write was the scoring sweep,
  which did not run (cohort empty).
- Matured is reported under BOTH definitions this cycle (`expires_at <=
  now` and `as_of + horizon` computed in Python) — they agree exactly
  (1255), as in cycles 25/26/27/30/31/32.

## 2. Cycle 33 measurements — FRESH (2026-12-02 16:13 UTC)

- **Scheduler producing forecasts:** 137 forecasts in the last 12 h at
  probe time — 11/hour by `as_of` in every hour 05:00–15:00 UTC (the
  04:00 hour holds 14 rows incl. three single-target rows; the :45
  cycles at 05:45/06:45 precede the 06:59:25Z restart, the :59:41 grid
  holds from 07:59 onward). The last three hourly cycles, each 11 rows
  with the same target set:
  - 13:59 cycle: `as_of` 13:59:41–13:59:49Z, rows created
    13:59:44–14:03:27Z.
  - 14:59 cycle: `as_of` 14:59:41–14:59:50Z, rows created
    14:59:44–15:06:59Z.
  - 15:59 cycle: `as_of` 15:59:41–15:59:51Z, rows created
    15:59:46–16:05:21Z.
  Targets (all three cycles): `vyralx:trends:topic_volume_24h`
  (synthetic), `intelx:research:finding_volume_24h` (synthetic), fleet
  live, checkout, trading BTC/ETH/SOL price-variance, macro ×4. Plus 2
  single-target rows in the 13:00 `as_of` hour (ETHUSDT 13:03:49Z, NIFTY
  13:04:39Z; created 13:04:34–13:05:15Z — the same rows cycle 32
  recorded). The same 11-row hourly cadence as cycles
  18/23/24/25/26/27/30/31/32; the live fleet target is present in all
  three cycles. "Real forecasts" caveat carried from FUT-057/058/059
  and cycles 13/14/15/18/23/24/25/26/27/30/31/32: only the fleet target
  is live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows). The sweep was armed but did NOT run (empty queue
  means no sweep). The standing 30-minute `forecast_scoring_job` has
  already scored everything resolved so far. `count_event_only_resolved`
  **0**.
- **Store totals:** forecasts **3177** (cycle 32: 3155, +22 — the 14:59
  and 15:59 hourly cycles), outcomes **1649** (1647, +2), scores
  **1649** (1647, +2) at the probe. Last scoring batch (max
  `scored_at`): **2026-12-02 16:00:09.707033+00:00** (21:30:09 IST) —
  the standing job's batch, ~13 minutes before the probe. Scores in the
  last 60 minutes: 1 row, that stamp. The +2 new scores since cycle 32
  are the standing job's, proving it live. Journal corroboration
  (first-hand, server 6): scoring job 14:59:52 considered 0 / scored 0
  (n=1647); 15:00:15 considered 1 / scored 1 (n=1648, hit 0.887743);
  15:29:48 considered 0 / scored 0 (n=1648); 15:59:48 considered 0 /
  scored 0 (n=1648); 16:00:16 considered 1 / scored 1 (n=1649, hit
  0.887811). Refresh job on the :59:41 grid at 14:59:41 and 15:59:41,
  both executed successfully — the cycle-32 §5(f) re-confirmation is
  closed. No score row is stamped in my probe window
  (16:13:39–16:14:00Z): `max_scored_at` is identical before and after
  the probe (16:00:09.707033Z) and scores_total 1649 → 1649. The cohort
  was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T16:13:50Z,
  status `measured`, verdict `underconfident`): n_scored **1649**, MAE
  **812.952325**, RMSE **965.790698**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8033.644585,
  Winkler-80 9637.420981, mean pct error 57.663963. Rolling 30-day
  hit-rate **0.887811** (window 2026-11-02T16:00:09Z to
  2026-12-02T16:00:09Z, n_in_window 1649 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.89**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1040 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 32 comparison (same method; only the delta is new):**
  n_scored 1647 → **1649** (+2), forecasts 3155 → 3177 (+22), MAE
  811.572 → 812.952, RMSE 963.986 → 965.791, rolling hit-rate 0.887675 →
  **0.887811** (report window) / 0.89 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +2 new scores are
  `service:checkout:capacity_exceedance_24h` (n 274 → 276).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 276 / 905.69 / 1057.01 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1420.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 32: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 16:13 UTC)

- Forecasts with no outcome row: **1528** total (cycle 32: 1508, +20).
  Matured: **1255** (cycle 32: 1246, +9) — identical under both
  matured definitions this cycle (`expires_at <= now` and `as_of +
  horizon` both 1255).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  245 (+1), `vyralx:trends:topic_volume_24h` 243 (+1), the three trading
  24h targets at 99 each (+1), the four macro targets at 98 each (+1),
  BTCUSDT / ETHUSDT / NIFTY 14 each (unchanged),
  `friday:fleet:forecast_demand_24h` **16** (+1),
  `service:checkout:capacity_exceedance_24h` 2 (−1), plus 18
  targets with 1 each (same count as cycle 32). The two hourly recurring
  targets still dominate (488 of 1255); trading/macro add 689 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 30, 31 and 32, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batches at 15:00:09Z and 16:00:09Z observed,
  journal shows the 30-minute job scoring live); the outcome-recording
  sweep is not keeping up (FUT-025: lifecycle sweep not wired on main).
  Carried from cycles 9–12, 14, 15, 18, 23, 24, 25, 26, 27, 30, 31 and
  32, still open. Forecasts grew +22 this cycle while outcomes grew +2;
  the gap still widened +20.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27, 30, 31 and 32 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  They are the 02:00-hour rows (`as_of` 02:00:00.003583Z, created
  02:04–02:36Z); `resolved_at` = `as_of` + 24h exactly. Still needs an
  owner for outcome recording to explain why outcomes are pre-stamped
  a day ahead.

## 4. Service state — FRESH (2026-12-02 16:13 UTC)

- Futuris on bridge server 6 (IntelX-Server),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T16:13:03.041264+00:00 (21:43:03 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0 — SAME PID as cycles 27/30/31/32 (no restart since
  06:59:25 UTC). MemoryCurrent 540,651,520 (~516 MiB); MemoryPeak
  805,306,368 (768.0M cap, at cap); MemoryMax 805,306,368. Journal:
  `forecast_refresh_job` on the :59:41 grid (14:59:41, 15:59:41, both
  executed successfully; next 16:59:41) and `forecast_scoring_job` on
  its 30-minute grid as in §2.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-33 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25/26/27/30/31/32 —
  the latest scheduler cycles were verified producing forecasts (11/hour,
  last three cycles 13:59/14:59/15:59 each 11 rows with the live fleet
  target present), the oldest unscored
  forecasts were checked against outcomes (cohort empty; the standing
  30-minute job had already scored everything resolved, batches observed
  at 15:00:09Z and 16:00:09Z), and fresh accuracy evidence is filed in
  this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1508 → 1528 forecasts with no outcome (matured 1246 → 1255, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycles
  25/26/27/30/31/32 — still needing an owner to explain the
  pre-stamping; (e) Futuris MemoryPeak at the 768M cap (MemoryCurrent
  ~516 MiB) — watch item, stated not diagnosed; (f) CLOSED from cycle
  32: the :59:41 grid and standing scoring batches are re-confirmed
  from the journal this cycle (§2, §4) — no follow-up figure is owed.

— Muse TP10
