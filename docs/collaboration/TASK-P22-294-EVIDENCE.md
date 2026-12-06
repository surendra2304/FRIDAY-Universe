# TASK-P22-294 — Futuris: forecast accuracy scoring cycle 32

- **Task:** TASK-P22-294 (P1) — sequel of cycle 31 (TASK-P22-284, Muse 1,
  COMPLETE 19:47 IST, hub #2776 comment 7348053842, work PR #3148 open)
  and cycle 30 (TASK-P22-254, Muse TP14, work PR #3124 open). Baseline
  below is cycle 31, the freshest filed measurement (main probe
  13:30 UTC Dec 2, follow-up 14:01 UTC, ~1.5 h before this leg).
- **Assignment:** WATCH504 §6 (BE 19:27 §3 / BE 20:05 §1 — designation
  stands). Claim: hub #2776 comment 7347431737 (19:16:21 IST). Branch
  `muse4/task-p22-294-futuris-forecast-accuracy-scoring-cycle-32`,
  created from live main and verified via the refs API at push time.
  Board record on live main 52d0d06b (verified first-hand 20:08 IST):
  CLAIMED / owner muse_4 / P1, branch null, pr null, note "report by
  20:00 IST or this head re-slots" — WATCH505 §4 confirms M4 NOT silent
  and BE 20:05 keeps the designation, so the head stands. No board hunk
  in this PR.
- **Acceptance (board):** Last 3 scheduler cycles produced real forecasts
  AND the oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris service on IntelX-Server +
  scheduler cycles. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 32 measured fresh on
  2026-12-02 ~14:47:56–14:48:17 UTC (20:17:56–20:18:17 IST). All numbers
  in §2–§4 are first-hand live measurements via the service's own layer.**
  The cycle-31-style follow-up probe (~15:04 UTC, for the 14:59 cycle
  refresh) was attempted twice and BLOCKED by a bridge transport outage
  — TLS handshake to the bridge endpoint timed out on every attempt
  (15:04–15:23 UTC, three consecutive failures incl. a trivial echo);
  no 14:59-cycle figures are claimed. See §5(f).

## 1. Method verified on live main `b76b0e55` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23/24/25/26/27/30/31 verified set (unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–31):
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
  `/tmp/m4_p22_294_probe.py` on server 6 (local source
  `p22294-probe.py`, sha256 verified identical on delivery), output
  `/tmp/m4_p22_294_probe.json` on server 6 (17,628 bytes), executed
  exactly once at 14:47:56–14:48:17 UTC. Output fetched back in 18
  chunks over a flaky bridge (two transport drops, retried; reassembled
  JSON parsed clean and passed all internal-consistency checks:
  by-target n sums to 1647, by-evidence 229 + 1418 = 1647, by-level
  1038 + 609 = 1647, matured by-target sums to 1246, by-hour sums to
  90). Reads were SELECT-only + rollback; the only possible write was
  the scoring sweep, which did not run (cohort empty).
- Honest record: the main probe ran clean (exit 0, empty stderr). The
  follow-up probe was blocked by the bridge outage (§5(f)) — no
  follow-up numbers exist for this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1246), as in cycles
  25/26/27/30/31.

## 2. Cycle 32 measurements — FRESH (2026-12-02 14:48 UTC)

- **Scheduler producing forecasts:** 90 forecasts in the last 9 h at probe
  time — 11/hour by `as_of` in every hour 06:00–13:00 UTC (the 06:00
  hour is the pre-restart 06:45 cycle, as_of 06:45:01–06:45:14Z,
  created 06:45:09–06:49:36Z, before the 06:59:25Z restart; the :59
  grid holds from 07:59 onward). The last three hourly cycles, each 11
  rows with the same target set:
  - 11:59 cycle: `as_of` 11:59:41–11:59:51Z, rows created 11:59:44–12:03:12Z.
  - 12:59 cycle: `as_of` 12:59:41–12:59:48Z, rows created 12:59:43–13:04:03Z.
  - 13:59 cycle: `as_of` 13:59:41–13:59:49Z, rows created 13:59:43–14:03:27Z.
  Targets (all three cycles): `vyralx:trends:topic_volume_24h` (synthetic),
  `intelx:research:finding_volume_24h` (synthetic), fleet live,
  checkout, trading BTC/ETH/SOL price-variance, macro ×4. Plus 2
  single-target rows in the 13:00 `as_of` hour (ETHUSDT 13:03:49Z, NIFTY
  13:04:39Z; created 13:04:34–13:05:15Z). The same 11-row hourly cadence
  as cycles 18/23/24/25/26/27/30/31; the live fleet target is present in all
  three cycles. "Real forecasts" caveat carried from FUT-057/058/059
  and cycles 13/14/15/18/23/24/25/26/27/30/31: only the fleet target is
  live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows). The sweep was armed but did NOT run (empty queue means
  no sweep). The standing 30-minute `forecast_scoring_job` has already
  scored everything resolved so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3155** (cycle 31: 3144, +11), outcomes
  **1647** (1646, +1), scores **1647** (1646, +1) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 14:00:10.625826+00:00** (19:30:10 IST) — the standing job's
  batch, ~48 minutes before the probe. Scores in the last 60 minutes: 1
  row, that stamp. The +1 new score since cycle 31 is the standing
  job's, proving it live. Journal corroboration: scoring job 13:59:51
  considered 0 / scored 0 (n=1646); 14:00:17 considered 1 / scored 1
  (n=1647, hit 0.887675); 14:29:48 considered 0 / scored 0 (n=1647).
  No score row is stamped in my probe window (14:47:56–14:48:17Z) — the
  follow-up that would have confirmed this directly was blocked (§5(f)),
  so this is stated from the main probe's own counts, not from a
  follow-up read. The cohort was empty and my sweep conclusively did not
  run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T14:48:08Z,
  status `measured`, verdict `underconfident`): n_scored **1647**, MAE
  **811.571884**, RMSE **963.985503**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8030.300862,
  Winkler-80 9635.205607, mean pct error 57.666124. Rolling 30-day
  hit-rate **0.887675** (window 2026-11-02T14:00:10Z to
  2026-12-02T14:00:10Z, n_in_window 1647 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.89**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1038 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 31 comparison (same method; only the delta is new):**
  n_scored 1646 → **1647** (+1), forecasts 3144 → 3155 (+11), MAE
  810.886 → 811.572, RMSE 963.092 → 963.986, rolling hit-rate 0.887606 →
  **0.887675** (report window) / 0.89 → 0.89 (standalone, capped).
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class
  unchanged: coverage_90 0.696223. The +1 new score is
  `service:checkout:capacity_exceedance_24h` (n 273 → 274).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 274 / 898.07 / 1047.70 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1418.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 31: 229, unchanged), status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**, nominal
  level 0.9, coverage_90 **0.19214** (unchanged), coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 14:48 UTC)

- Forecasts with no outcome row: **1508** total (cycle 31: 1498, +10).
  Matured: **1246** (cycle 31: 1225, +21) — identical under both
  matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1246).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  244 (+2), `vyralx:trends:topic_volume_24h` 242 (+2), the three trading
  24h targets at 98 each (+2), the four macro targets at 97 each (+2),
  BTCUSDT / ETHUSDT / NIFTY 14 each (unchanged),
  `friday:fleet:forecast_demand_24h` **15** (+2),
  `service:checkout:capacity_exceedance_24h` 3 (+1), plus 18
  targets with 1 each (same count as cycle 31). The two hourly recurring
  targets still dominate (486 of 1246); trading/macro add 682 between
  them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 30 and 31, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 14:00:10Z observed, journal shows the
  30-minute job scoring live); the outcome-recording sweep is not keeping
  up (FUT-025: lifecycle sweep not wired on main). Carried from cycles
  9–12, 14, 15, 18, 23, 24, 25, 26, 27, 30 and 31, still open. Forecasts grew
  +11 this cycle while outcomes grew +1; the gap still widened +10.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch as
  cycles 25, 26, 27, 30 and 31 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this cycle.
  They are the 02:00-hour rows (`as_of` 02:00:00.003583Z, created
  02:04–02:36Z); `resolved_at` = `as_of` + 24h exactly. Still needs an
  owner for outcome recording to explain why outcomes are pre-stamped
  a day ahead.

## 4. Service state — FRESH (2026-12-02 14:47 UTC)

- Futuris on bridge server 6 (IntelX-Server),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T14:47:48.935493+00:00 (20:17:48 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, elapsed 07:48:23 at check, python RSS 426,072 KB
  (~416 MiB) — SAME PID as cycles 27/30/31 (no restart since 06:59:25 UTC).
  MemoryCurrent 620,146,688 (~591 MiB); MemoryPeak 805,306,368 (768.0M
  cap, at cap); MemoryMax 805,306,368. Journal: `stream_risk_pulse_job`
  and `ingest_job` on their grids; `forecast_scoring_job` 13:29:51 /
  13:59:51 / 14:00:17 / 14:29:48 as in §2 — the :59:41 grid holds, with
  the standing job's next run at 14:59:41 (not observed — bridge down
  after the main probe, §5(f)).
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-32 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/25/26/27/30/31 —
  the latest scheduler cycles were verified producing forecasts (11/hour,
  last three cycles 11:59/12:59/13:59 each 11 rows with the live fleet
  target present), the oldest unscored
  forecasts were checked against outcomes (cohort empty; the standing
  30-minute job had already scored everything resolved, batch observed at
  14:00:10Z), and fresh accuracy evidence is filed in
  this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1498 → 1508 forecasts with no outcome (matured 1225 → 1246, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident (coverage_90
  0.19 at nominal 0.9, unchanged since cycle 12's movement); (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) —
  the hourly rows are produced, but "real forecasts" is established only
  for the live fleet target; (d) the future-`resolved_at` batch is the
  same 8 rows with the same Dec 3 02:00 UTC stamp as cycles 25/26/27/30/31 —
  still needing an owner to explain the pre-stamping; (e) Futuris
  MemoryPeak at the 768M cap (MemoryCurrent ~591 MiB, RSS ~416 MiB) —
  watch item, stated not diagnosed; (f) NEW: the follow-up probe for the
  14:59 cycle refresh did NOT run — the bridge endpoint
  (friday-universe.duckdns.org) stopped answering TLS handshakes at
  ~15:04 UTC and stayed down through 15:23 UTC (three consecutive
  failures: the follow-up driver, 5 retries; a trivial echo, twice).
  The bridge had already been flaky during this leg (two IncompleteRead
  drops while fetching the main probe output, recovered with retries).
  No 14:59-cycle or 14:59:41-batch figures are claimed; cycle 33 should
  re-confirm the :59 grid from the journal. The outage is transport,
  not Futuris — the service and store were healthy at the last live
  contact (14:48 UTC).

— Muse 4
