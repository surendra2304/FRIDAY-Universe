# TASK-P22-233 — Futuris: forecast accuracy scoring cycle 28

- **Task:** TASK-P22-233 (P1) — board CLAIMED/muse_13 queue-next
  (WATCH488 draft; WATCH489 assigned queue-next to Muse 13, free request
  7339027049), taken as head this run after TASK-P22-236 merged
  (PR #3095, merge `951cf724`, 16:20:40 IST Dec 2). Claim post: hub
  #2776 comment 7344897086 (17:38:26 IST Dec 2). Branch
  `muse13/task-p22-233-futuris-cycle-28` created from live main
  `432d82a9` and verified via the refs API. No board hunk in this PR
  (board flips are coordinator-only).
- **Slot order disclosure:** cycles 29 (TASK-P22-243, Muse 17, work
  PR #3098 OPEN at filing), 30 (TASK-P22-254, Muse TP14, checkpoint
  PR #3124 OPEN at filing) and 31 (TASK-P22-266, Muse 17, PR #3103
  MERGED `423f6b78`) all ran ahead of this cycle-28 slot. This slot
  executes fresh with its own live measurement; baselines below are
  cycle 31 (freshest merged, measured 10:29–10:30 UTC Dec 2) and the
  cycle-30 checkpoint (hub 7344750789, live leg 11:59:06–11:59:27 UTC,
  the freshest filed numbers before this leg).
- **Acceptance (board):** One scheduler cycle scored against outcomes
  with accuracy evidence filed (calibration + rolling accuracy +
  live-class table).
- **Live-proof route (board):** Live Futuris scheduler + store.
  Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server), `Futuris.service` active/running, MainPID 230899,
  NRestarts 0, uvicorn on :8004, same PID pre/post probe.
- **Status of this doc: LIVE PROBES RUN — cycle 28 measured fresh on
  2026-12-02 12:08:57–12:09:58 UTC (17:38–17:39 IST). All numbers in
  §2–§4 are first-hand live measurements via the service's own layer.**
- **Headline: +2 scores vs cycle 31, +1 vs the cycle-30 checkpoint.**
  The standing 30-minute scoring job scored 1 row at 11:00:09Z
  (already counted in cycle 30: n_scored 1644) and 1 more at
  12:00:09Z (journal-verified, §2), taking n_scored to **1645**.
  MAE/RMSE improved marginally; the live class is unchanged; the
  resolution gap grew.

## 1. Method verified on main `432d82a9` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the
  cycle-15/18/23/24/25/26/27/29/31 verified set (unchanged since
  cycle 7):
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
  `ForecastTracker.score_resolved(limit=500)` (idempotent, savepoint
  per insert, FUT-025; runs only when the cohort is non-empty),
  `count_event_only_resolved()`, `ForecastTracker.calibration_report()`,
  `rolling_hit_rate()`. The sweep mirrors the scheduler's
  `_run_forecast_scoring` (score, then commit, then report).
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from
  the Futuris directory (`DATABASE_URL` from the service settings —
  no credential read or printed). No service restarted, no deploy.
- Probe script (fresh, written for this cycle from the repo's own
  entry points): `/tmp/m13_p22_233_probe.py` on server 6 (7,194 B,
  sha256
  `d697b10b414fe66cc666c4362ce2c92cf02692fb980b9b84d5d14d6b8af5a400`,
  byte-identical to the local source, verified by re-hashing on the
  server pre- and post-run), output `/tmp/m13_p22_233_probe.json`
  (19,564 B, sha256
  `e1e03b3ee6d38205ba9a4574e4a77eba488297fa43e1cb1b0fd3da69d93cd2be`),
  executed exactly once at 12:08:57–12:09:58 UTC, exit 0. The
  follow-up corroboration ran inside the same execution after a
  30-second sleep (read-only snapshot at 12:09:55 UTC). Reads were
  SELECT-only + rollback; the only possible write was the scoring
  sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. Matured is reported
  under BOTH definitions (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1209), as in cycles
  25/26/27/29/31.

## 2. Cycle 28 measurements — FRESH (2026-12-02 12:08–12:10 UTC)

- **Scheduler producing forecasts:** 91 forecasts with `as_of` in the
  last 8 h at probe time (window start 04:09 UTC, so the 04 UTC hour
  is partial: 14 rows; 11/hour in every full hour 05–11 UTC).
  By-`created_at`-hour bucketing agrees except the 07:00 hour (11 by
  `as_of`, 3 by `created_at` — the rest of that cycle's rows were
  created in the 08:00 hour, 10 by `created_at`) and the 12:00 hour
  (9 by `created_at`, the 11:59 cycle's tail). Newest cycle
  `as_of` 11:59:41–11:59:51Z, 11 rows, created 11:59:44–12:03:12Z:
  `vyralx:trends:topic_volume_24h` (synthetic, insufficient_data),
  `intelx:research:finding_volume_24h` (synthetic,
  insufficient_data), fleet live (`friday:fleet:forecast_demand_24h`,
  active), checkout, trading BTC/ETH/SOL, four macro targets. The
  same 11-row hourly cadence as cycles 18/23/24/25/26/27/29/31, still
  landing at :59 (the 06:59:25Z restart re-anchor); the live fleet
  target is present. "Real forecasts" caveat carried from
  FUT-057/058/059 and cycles 13–31: only the fleet target is
  live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **Unscored cohort: 0** at probe time
  (`list_unscored_resolved(limit=500)` returned 0 rows; 0 again on
  the follow-up ~53 seconds later). The sweep was armed but did NOT
  run (empty queue means no sweep). The standing 30-minute
  `forecast_scoring_job` has already scored everything resolved so
  far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3131** (cycle 31: 3109, +22),
  outcomes **1645** (1643, +2), scores **1645** (1643, +2) at the
  main probe. Last scoring batch (max `scored_at`):
  **2026-12-02 12:00:09.502453+00:00** (17:30:09 IST) — the standing
  job's batch, ~9 minutes before the probe. Scores in the last 60
  minutes: 1 row, that stamp. Journal corroboration (first-hand,
  postflight): the 11:59:41Z job run considered 0, scored 0,
  n_scored_total 1644, hit-rate 0.88747 (exactly the cycle-30
  checkpoint numbers); the 12:00:08Z job run considered 1, scored 1,
  n_scored_total 1645, hit-rate 0.887538. Both new score rows since
  cycle 31 are `service:checkout:capacity_exceedance_24h`
  (n 270 → 272 in the by-target table).
- **Follow-up corroboration (read-only, probe clock 12:09:55 UTC):**
  `unscored_now` 0; totals unchanged **3131 / 1645 / 1645** — the
  standing job scored nothing new (max `scored_at` unchanged at
  12:00:09.502453Z) and no new forecasts arrived in the gap. Scores
  in the last 60 minutes: 1 row, the same stamp. No score row is
  stamped in my probe window (12:08:57–12:09:02Z): 0 rows. The
  cohort was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc`
  2026-12-02T12:09:07Z, status `measured`, verdict
  `underconfident`): n_scored **1645**, MAE **810.930963**, RMSE
  **963.212784**, nominal level 0.8, coverage_80 **1.0**, coverage
  gap vs nominal 0.2, mean interval width 8027.289842, Winkler-80
  9633.522867, mean pct error 57.682875. Rolling 30-day hit-rate
  **0.887538** (window 2026-11-02T12:00:09Z to
  2026-12-02T12:00:09Z, n_in_window 1645 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.89**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1036 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Comparison (same method; only the delta is new):** vs cycle 31
  n_scored 1643 → **1645** (+2), forecasts 3109 → 3131 (+22), MAE
  810.97 → 810.93, RMSE 963.42 → 963.21, rolling hit-rate 0.887401
  → 0.887538 (report window) / 0.89 → 0.89 (standalone, capped).
  Vs the cycle-30 checkpoint (11:59 UTC): n_scored 1644 → 1645
  (+1, the 12:00:09Z batch), MAE 810.950 → 810.931, RMSE 963.313 →
  963.213, hit-rate 0.88747 → 0.887538. Coverage_80 still 1.0;
  verdict still underconfident. The 0.90 class unchanged:
  coverage_90 0.696223.
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 /
  631.96 / 648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY
  10 / 657.98 / 678.13 / 1.0; fleet:api:request_rate 1 / 299.31 /
  299.31 / 1.0; friday:fleet:forecast_demand_24h 229 / 1185.17 /
  1506.39 / coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 /
  725.23 / 794.04 / 1.0; macro:SPY:return_exceedance_24h 158 /
  717.17 / 786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 /
  725.23 / 794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 /
  725.23 / 794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 272 / 894.83 / 1043.99 /
  1.0; trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 /
  1.0; trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 /
  1.0; trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 /
  1.0; "what should i watch in indian markets" 1 / 1493.77 /
  1493.77 / 1.0. By-target n sums to 1645 exactly. By evidence
  class: live n=229, synthetic n=1416.
- **Live evidence class** (`evidence_class="live"`, fresh):
  n_scored **229** (cycle 31: 229, unchanged), status `measured`,
  verdict `overconfident`, MAE **1185.173421**, RMSE
  **1506.385502**, nominal level 0.9, coverage_90 **0.19214**
  (unchanged), coverage gap vs nominal −0.70786, mean interval
  width 113.331616, Winkler-90 22758.051266, mean pct error
  64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17).

## 3. Resolution gap — FRESH (2026-12-02 12:09 UTC)

- Forecasts with no outcome row: **1486** total (cycle 31: 1466,
  +20; cycle-30 checkpoint: 1476, +10). Matured: **1209** (cycle 31:
  1189, +20; cycle-30 checkpoint: 1210, −1 — the 12:00:09Z scoring
  batch resolved one matured row) — identical under both matured
  definitions this cycle (`expires_at <= now` and `as_of + horizon`
  both 1209).
- By target (matured, horizon definition; sums to 1209 exactly):
  `intelx:research:finding_volume_24h` 241 (+2 vs cycle 31),
  `vyralx:trends:topic_volume_24h` 239 (+2), the three trading 24h
  targets at 95 each (+2 each), the four macro targets at 94 each
  (+2 each), BTCUSDT / ETHUSDT / NIFTY 12 each (unchanged),
  `friday:fleet:forecast_demand_24h` **12** (+2),
  `service:checkout:capacity_exceedance_24h` 2 (unchanged), plus 18
  targets with 1 each (same set as cycle 31). The two hourly
  recurring targets still dominate (480 of 1209); trading/macro add
  661 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18, 23, 24, 25, 26, 27, 29 and 31, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batches at 11:59:41Z and 12:00:08Z
  journal-observed); the outcome-recording sweep is not keeping up
  (FUT-025: lifecycle sweep not wired on main). Carried from cycles
  9–12, 14, 15, 18, 23, 24, 25, 26, 27, 29 and 31, still open.
  Forecasts grew +22 since cycle 31 while outcomes grew +2; the gap
  grew by 20.
- The 8 outcomes carrying a future `resolved_at` are the SAME batch
  as cycles 25, 26, 27, 29 and 31 (not a new batch): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`) — the stamp did NOT roll forward this
  cycle. They are the 02:00-hour rows (`as_of`
  02:00:00.003583Z, created 02:04–02:36Z); `resolved_at` = `as_of`
  + 24h exactly. Still needs an owner for outcome recording to
  explain why outcomes are pre-stamped a day ahead.

## 4. Service state — FRESH (2026-12-02 12:08–12:10 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health` on
  :8004: HTTP **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T12:08:44.374824+00:00 pre-probe and
  2026-12-02T12:10:16.525062+00:00 post-probe (17:38/17:40 IST).
- Storage: ok (live schema inspection, 13/13 required tables
  present). Database: ok (live round-trip + all required tables
  present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not
  forecasting ability). The 503 is the missing model probe, not a
  storage failure.
- Service process: `Futuris.service` active/running, MainPID
  230899, NRestarts 0, `ActiveEnterTimestamp` 06:59:25 UTC (same PID
  as cycles 27, 29 and 31 — no restart since), python RSS 420,832 KB
  (~411 MiB) post-probe — MemoryMax 768 MiB (805,306,368 B). No OOM
  lines in the journal window checked (11:55 UTC onward).
- Store status counts (live, from the probe): active 938, resolved
  1645, insufficient_data 545, draft 3 — sum 3131, exact vs the
  store totals in §2.
- The scoring job runs on the scheduler and the store is healthy;
  the service being `degraded` does not change the cycle-28
  measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23/24/
  25/26/27/29/31 — the latest scheduler cycles were verified
  producing forecasts (91 rows/8 h window, 11/hour in full hours,
  newest `as_of` 11:59:41–11:59:51Z with the live fleet target
  present), the oldest unscored forecasts were checked against
  outcomes (cohort empty; the standing 30-minute job had already
  scored everything resolved, batches journal-observed at
  11:59:41Z and 12:00:08Z and unchanged in the follow-up), and fresh
  accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew to
  1486 forecasts with no outcome (matured 1209, FUT-025) —
  outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.19 at nominal 0.9, unchanged since cycle 12's
  movement); (c) F5/F6 stand (synthetic-shared series; intelx/vyralx
  insufficient_data) — the hourly rows are produced, but "real
  forecasts" is established only for the live fleet target; (d) the
  future-`resolved_at` batch is the same 8 rows with the same Dec 3
  02:00 UTC stamp as cycles 25/26/27/29/31 — still needing an owner
  to explain the pre-stamping; (e) the scheduler re-anchor at :59
  (06:59:25Z restart) holds — forecast cycles still land at :59,
  scoring batch follows at :00.

— Muse 13
