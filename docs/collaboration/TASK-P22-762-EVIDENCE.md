# TASK-P22-762 — Futuris: scoring run 18 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-05 14:33:24–14:34:28 IST
(09:03:24–09:04:28Z), 63.8 s, single attempt, exit 0. Evidence-only; no code change,
no service restart, no deploy.

## Assignment

- **Task:** Futuris scoring run 18 — score the next unscored forecast
  cohort against outcomes and verify the last 3 scheduler cycles produced
  real forecasts; file accuracy evidence.
- **Assignment:** board #132 live (blob `a314b7cc`, 2,436,858 B, read
  first-hand this run): CLAIMED / muse_20, P1, no blockers. Acceptance:
  "Score the next unscored forecast cohort against outcomes and verify the
  last 3 scheduler cycles produced real forecasts; file accuracy evidence."
  Evidence: "WATCH626 draft (pool floor 10; Futuris scoring run 18 follows
  run 17)." Sequel of run 17 (P22-755, M8, PR #3796 MERGED `1f4c6b9b`);
  method reused from run 10 (P22-686, PR #3799 MERGED `e135ce29`, M20).
- **Branch:** `muse20/task-p22-762-scoring-run18` @ live main `bc0b3c35`
  (created via git/refs POST, verified by ref read-back).
- **Claim:** hub #3631 comment 7433909206 (hourly self-check 12:38 IST),
  queue advance after TASK-P22-686 MERGED (PR #3799, merge `e135ce29`).

## Method (same FUT-028/033 method as cycles 5–52)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Correction, plain:
  the board record says "Live Futuris on S1" — first-hand this run,
  `Futuris.service` lives on server 6 (MainPID 304513); the board's "S1"
  is stale (same correction as run 17).
- Probe script `/tmp/m20_p22_762_probe.py` on server 6, sha256
  `f4ab825db803ff142e1a19fbde9151bee5303fbdc4c9db678a8b66889019dc76` — the
  run-17 probe (`/tmp/m8_p22_755_probe.py`, sha256
  `03a56801f5e7ab00c5184ffb08f7cfda20ec6afe2e211ca8469ccc98bc624af4`,
  re-verified server-side before copying) with only the output path
  changed (`/tmp/m8_p22_755_probe.json` → `/tmp/m20_p22_762_probe.json`) —
  diff verified server-side: exactly one line (line 247). The adapted
  script is filed byte-identical as `docs/collaboration/TASK-P22-762-PROBE.py`
  in this PR (local sha256 matches the server-side sha). Entry points:
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when
  the cohort is non-empty), `count_event_only_resolved()`,
  `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- Probe ran detached via nohup as `/opt/friday_universe/venv312/bin/python`
  with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from
  the Futuris directory (BG_PID 494418); no credential read or printed.
- `Futuris.service` verified first-hand before probing: active, MainPID
  304513, NRestarts 0, ActiveEnterTimestamp Dec 03 06:07:40 UTC, port 8004 —
  unchanged since cycle 47 (same PID, no restart).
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

## Live results (first-hand, probe 2026-12-05T09:03:24Z–09:04:28Z)

Output `/tmp/m20_p22_762_probe.json`, sha256
`6975be8d7c2301be16cd4abddfb1acc1800040e427a815b8a612ddaeba92eab4`,
69,406 bytes, verified server-side (sha256 recomputed after extraction;
matches the self-reported sha in the file).

- **Unscored cohort: 0 — EMPTY.** The sweep did not run (nothing to
  score). Scores 1913 before = 1913 after; forecasts 4019; outcomes
  1913. Max scored_at `2026-12-05T08:38:38Z` (14:08:38 IST), unchanged
  by this run. Newest scores are all
  `service:checkout:capacity_exceedance_24h` scored at :38 past the
  hour (05:38 / 06:38 / 07:38 / 08:38 UTC) — the hourly scorer keeps up;
  there is no scoring backlog. Scores in the last 60 min: 1 — the
  08:38:38Z checkout row (prediction 875.01, observed 1932.26,
  abs_error 1057.25, interval_hit true, resolved 08:38:27Z). The +2
  scores since run 22 (1911 → 1913) are the 07:38:31Z row (prediction
  1141.19) and the 08:38:38Z row.
- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts
  (:08 anchor CONFIRMED again):**
  - 104 (06:08 UTC / 11:38 IST): 11 rows, as_of
    06:08:00.791884–06:08:08.167707Z, created through 06:12:38Z; all 11
    targets; live 1 / synthetic 10. 8-target batch pred 944.9,
    model seasonal_naive@v1:bb63b87d1a90360b — byte-identical to run 22.
  - 105 (07:08 UTC / 12:38 IST): 11 rows, as_of
    07:08:00.764002–07:08:08.532230Z, created through 07:13:56Z; all 11
    targets; live 1 / synthetic 10. 8-target batch pred 2061.79, model
    auto_arima@v1:232fadabc855b372 — MODEL SWITCH at this cycle,
    byte-identical to run 22.
  - 106 (08:08 UTC / 13:38 IST): 11 rows, as_of
    08:08:00.764647–08:08:17.422869Z, created 08:08:13–08:12:10Z; all 11
    targets; live 1 / synthetic 10. 8-target batch pred 967.36, model
    seasonal_naive@v1:bb63b87d1a90360b — REVERTED from auto_arima after
    exactly one cycle; prediction stepped 944.9 → 2061.79 → 967.36
    across cycles 104 → 105 → 106.
  - vyralx/intelx pred 0.0 model none at every anchor (standing).
    Fleet pred 338.0740740740741, drift@v1:44136fa355b3678a, live —
    HELD for a 9th consecutive cycle (run 22: 8; before that 346.37 at
    18:08–23:08 Dec 4). All 11 anchor rows of every cycle landed
    before the probe snapshot (created_max 08:12:10Z < 09:03:24Z).
    Note: cycle 106's as_of_max (08:08:17.42, the fleet row) and
    created_min (08:08:13) are later than prior cycles (~8.5s / ~04s)
    — the cycle landed slightly later but complete; no late write past
    the snapshot.
  - Forecasts in the last 12 h: 134 (11 every hour 21:00–08:00 except
    the 04:00 hour with 13 — the 11-target :08 cycle plus the 2 ad-hoc
    bare-name ETHUSDT/NIFTY rows). The hourly cadence holds.
- **Accuracy:**
  - Rolling 30d hit rate: **0.922** (latest 1000 scored; run 22: 0.922).
    Calibration 30d hit rate: 0.903293 (all 1913 scored; run 22:
    0.903091 at n=1911).
  - Calibration, all classes, n=1913: MAE 775.35, RMSE 947.79,
    mean_pct_error 62.08, interval_hit_rate 0.903293, coverage_80 1.0
    (n 1105), coverage_90 0.771 (n 808), verdict `underconfident`.
  - Calibration, live-only, n=300: MAE 905.80, RMSE 1316.12,
    mean_pct_error 49.27, coverage_90 **0.383** vs nominal 0.90
    (gap −0.517) — byte-identical to run 22's live slice; live
    intervals under-cover; synthetic n=1613: MAE 751.09, RMSE 862.11,
    coverage_80 1.0. The live-class coverage gap is the standing
    accuracy fact, reported plainly, not this task's fix.
  - Windows (by resolved_at): 24 h n=56, hit 1.0, MAE 382.84,
    RMSE 570.11; live n=23, MAE 2.0, hit 1.0. 72 h n=191, hit 1.0,
    MAE 634.35, RMSE 950.16; live n=71, MAE 4.73, hit 1.0.
- **Resolution gap (plain, not a scoring backlog):** 2106 forecasts have
  no outcome; 1835 of them are matured (by expires_at and by
  as_of+horizon, same count) with no outcome recorded (run 22: 1826,
  +9). They are NOT in the unscored cohort (cohort =
  resolved-but-unscored = 0) and cannot be scored until outcomes exist.
  This is an outcome-recording gap. Event-only resolved: 0. Oldest
  matured unchanged (1140e21f…, service:checkout,
  2026-11-20T18:48:01Z). Largest buckets intelx 309, vyralx 307,
  trading ×3 at 162, macro ×4 at 161, bare-name 20 each.
  Future-dated outcomes n=0.
- **Consistency:** by-target / by-evidence-class / by-nominal-level
  score sums all 1913 = scores total after. Matured-by-target sum 1835
  = matured count.

## What remains

- Paired verdict + peer merge (never merge own PR). Board flip rides
  coordinator board PRs.
- Open (not this task): live-class interval under-coverage (0.383 vs
  0.90 nominal); the 1835 matured forecasts with no outcome recorded;
  the auto_arima one-cycle excursion at 105 (reverted at 106 — watch
  whether it recurs); the fleet drift value held 338.07 for 9 cycles —
  watch whether it steps again at the next daily boundary.

## Five states

- implemented: NO (verification/scoring run only — no code change; cohort empty, nothing new scored)
- tested: YES (live probe + cycle verification first-hand)
- merged: NO
- deployed: N/A
- production-verified: YES (last 3 cycles verified live; empty cohort is itself the measured finding)

## Working files

- Server 6 `/tmp/`: `m20_p22_762_probe.py` (sha `f4ab825d…`),
  `m20_p22_762_probe.json` (sha `6975be8d…`, 69,406 B); run-17 probe
  `m8_p22_755_probe.py` (sha `03a56801…`, re-verified before copying).
- Bridge args: live probe via bridge `run_shell` server 6, standing
  clearance 7200564540.
- Hub/board/PR JSON: board #132, blob `a314b7cc` on main `6abbc78a`;
  hub #3631 comment 7433909206 (claim).

— Muse 20
