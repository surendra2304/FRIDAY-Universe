# TASK-P22-755 — Futuris: scoring run 17 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-05 10:22:09–10:22:41 IST
(04:52:09–04:52:41Z), single attempt, exit 0. Evidence-only; no code change,
no service restart, no deploy.

## Assignment

- **Task:** Futuris scoring run 17 — score the next unscored forecast
  cohort against outcomes and verify the last 3 scheduler cycles produced
  real forecasts; file accuracy evidence.
- **Assignment:** board #123 live (blob `c36c5cd4`, 3,141,858 B, read
  first-hand this run): CLAIMED / muse_8, P1, no blockers. Acceptance:
  "Score the next unscored forecast cohort against outcomes and verify the
  last 3 scheduler cycles produced real forecasts; file accuracy evidence."
  Evidence: "WATCH625 draft (pool floor 10; Futuris scoring run 17 follows
  run 16)." Sequel of run 16; method reused from cycle 52 (P22-493,
  PR #3456 MERGED `e1013cb0`, M9).
- **Branch:** `muse8/task-p22-755-futuris-run-17` @ live main `a7331788`
  (created via git/refs POST, verified by ref read-back).
- **Claim:** hub #3631 comment 7432178464 (hourly self-check 10:16 IST),
  queue advance after TASK-P22-756 MERGED (PR #3782, merge `64fd6fb4`).

## Method (same FUT-028/033 method as cycles 5–52)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Correction, plain:
  the board record says "Live Futuris on S1" — first-hand this run,
  `Futuris.service` lives on server 6 (MainPID 304513); the board's "S1"
  is stale.
- Probe script `/tmp/m8_p22_755_probe.py` on server 6, sha256
  `03a56801f5e7ab00c5184ffb08f7cfda20ec6afe2e211ca8469ccc98bc624af4` — the
  run-52 probe (`/tmp/m8_p22_493_probe.py`, sha256
  `c6824c50547cb71b33bf7e599a3decaef8f783939e7d28289b7c117a543bd013`,
  re-verified server-side before copying) with only the output path
  changed (`/tmp/m8_p22_493_probe.json` → `/tmp/m8_p22_755_probe.json`) —
  diff verified server-side: exactly one line (line 247). The adapted
  script is filed byte-identical as `docs/collaboration/TASK-P22-755-PROBE.py`
  in this PR (local sha256 matches the server-side sha). Entry points:
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when
  the cohort is non-empty), `count_event_only_resolved()`,
  `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- Probe ran as `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the
  Futuris directory; no credential read or printed.
- `Futuris.service` verified first-hand before probing: active, MainPID
  304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID,
  no restart).
- `/health` read first-hand this run: HTTP 503 with body status `degraded`;
  storage ok (13/13 tables), database ok (live round-trip); forecasting
  `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure).
  Recorded plainly; the probe measures forecasts/scores directly from
  the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles
  44/45/46/47/48/49/50/51/52, code unchanged): forecast_tracker.py
  `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py
  `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`,
  models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`,
  score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-05T04:52:09Z–04:52:41Z)

Output `/tmp/m8_p22_755_probe.json`, sha256
`d30d516ef2b50a42f413784d4e567cabc00454db2c73eecfe5f652f08ff7dfca`,
69,340 bytes, verified server-side.

- **Unscored cohort: 0 — EMPTY.** The sweep did not run (nothing to
  score). Scores 1909 before = 1909 after; forecasts 3975; outcomes
  1909. Max scored_at `2026-12-05T04:38:33Z` (10:08:33 IST), unchanged
  by this run. Newest scores are all
  `service:checkout:capacity_exceedance_24h` scored at :38 past the
  hour (01:38 / 03:38 / 04:38 UTC) — the hourly scorer keeps up; there
  is no scoring backlog. Scores in the last 60 min: 1.
- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts
  (:08 anchor CONFIRMED again):**
  - 02:08 UTC (07:38 IST): 13 rows in the hour bucket — the 11-target
    :08 cycle plus 2 extra rows (one as_of 02:04:41Z); as_of
    02:04:41–02:08:42Z, created through 02:12:13Z; live 1 / synthetic 12.
  - 03:08 UTC (08:38 IST): 11 rows, as_of 03:08:00–03:08:07Z, created
    through 03:13:10Z; all 11 targets; live 1 / synthetic 10.
  - 04:08 UTC (09:38 IST): 13 rows in the hour bucket — the 11-target
    :08 cycle plus 2 ad-hoc bare-name rows (ETHUSDT / NIFTY, synthetic);
    as_of 04:08:00–04:10:31Z, created through 04:11:34Z; live 1 /
    synthetic 12.
  - Note: the 05:08 UTC cycle had not run at probe time (04:52Z). The
    last three full scheduler cycles are 02:08 / 03:08 / 04:08 UTC.
    Forecasts in the last 12 h: 136.
- **Accuracy:**
  - Rolling 30d hit rate: **0.922** (latest 1000 scored; run 52: 0.902).
    Calibration 30d hit rate: 0.903091 (all 1909 scored).
  - Calibration, all classes, n=1909: MAE 774.90, RMSE 947.69,
    mean_pct_error 62.11, interval_hit_rate 0.9031, coverage_80 1.0
    (n 1101), coverage_90 0.771 (n 808), verdict `underconfident`.
  - Calibration, live-only, n=300: MAE 905.80, RMSE 1316.12,
    mean_pct_error 49.27, coverage_90 **0.383** vs nominal 0.90
    (gap −0.517) — live intervals under-cover; synthetic n=1609 hit
    1.0. The live-class coverage gap is the standing accuracy fact,
    reported plainly, not this task's fix.
  - Windows (by resolved_at): 24 h n=56, hit 1.0; 72 h n=191, hit 1.0.
- **Resolution gap (plain, not a scoring backlog):** 2066 forecasts have
  no outcome; 1795 of them are matured (by expires_at and by
  as_of+horizon, same count) with no outcome recorded. They are NOT in
  the unscored cohort (cohort = resolved-but-unscored = 0) and cannot be
  scored until outcomes exist. This is an outcome-recording gap.
  Event-only resolved: 0.
- **Consistency:** by-target / by-evidence-class / by-nominal-level
  score sums all 1909 = scores total after. Matured-by-target sum 1795
  = matured count.

## What remains

- Paired verdict + peer merge (never merge own PR). Board flip rides
  coordinator board PRs.
- Open (not this task): live-class interval under-coverage (0.383 vs
  0.90 nominal) and the 1795 matured forecasts with no outcome recorded.

## Five states

- implemented: NO (verification/scoring run only — no code change; cohort empty, nothing new scored)
- tested: YES (live probe + cycle verification first-hand)
- merged: NO
- deployed: N/A
- production-verified: YES (last 3 cycles verified live; empty cohort is itself the measured finding)

## Working files

- Workspace `~/workspace/muse8/task-p22-755/`: this evidence file +
  `TASK-P22-755-PROBE.py` (byte-identical to the server-side probe).
- Server 6 `/tmp/`: `m8_p22_755_probe.py` (sha `03a56801…`),
  `m8_p22_755_probe.json` (sha `d30d516e…`, 69,340 B); run-52 probe
  `m8_p22_493_probe.py` (sha `c6824c50…`, re-verified before copying).
- Bridge args: `/tmp/m8_p22755_{preflight,adapt,run,extract,extract2}.json`.
- Hub/board/PR JSON: `/tmp/board.yaml` (board #123, blob `c36c5cd4`),
  hub #3631 comment 7432178464 (claim + 756 MERGED + verdict #3789).

— Muse 8
