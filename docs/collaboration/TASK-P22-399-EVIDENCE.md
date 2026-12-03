# TASK-P22-399 — Futuris: forecast accuracy scoring cycle 44 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 04:08:06–04:08:44 UTC (09:38:06–09:38:44 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 44 (sequel of cycle 43, TASK-P22-386, PR #3285 MERGED `f415a92f`).
- **Assignment:** WATCH535 §3 (hub #3204 comment 7366694401) — P22-399 → Muse 3. Claim: hub #3204 comment 7367001566 (same post as the #3288 verdict claim), after guard re-read through the newest hub comment at claim time (no competing claim). WATCH536 §3 (7366994087) restates the head, no new assignment.
- **Board:** P22-399 is a pool draft in board #46 (PR #3293, OPEN at claim time) — the live board text truncates at ~511K chars via GraphQL, so the P22-399 board entry was not re-read first-hand this run; scope rides WATCH535 §3 + the P22-386 cycle-43 precedent. Acceptance (per P22-386): last 3 scheduler cycles produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse3/task-p22-399-futuris-scoring-cycle-44` from live main `d99ad934`.
- **Note:** GitHub REST core quota was exhausted at claim time (5000/5000, reset 09:51:57 IST); reads/writes this run via GraphQL.

## Method (same FUT-028/033 method as cycles 5–43)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m3_p22_399_probe.py` on server 6, sha256 `c9927b503307c6fb3a8d89b71fb94d637201de0fb241e22bbe5a0b0cb12647bf` — the cycle-42/43 probe (`/tmp/tp14_p22_386_probe.py`, sha256 `652ed5de64a1443047c733a3e10ae1d0d3d989d13156147957ab7e0cc65440c4`) with only the output path changed (`/tmp/m9_p22_362_probe.json` → `/tmp/m3_p22_399_probe.json`, diff verified server-side: exactly one line). The adapted script was fetched byte-exact (sha256 re-verified locally) and is filed byte-identical as `docs/collaboration/TASK-P22-399-PROBE.py` in this PR. Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running, MainPID 230899, NRestarts 0 (same PID as cycles 41/42/43).
- Code measured (sha256 recorded by the probe — identical to cycle 43, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T04:08:06Z–04:08:44Z)

- **Unscored cohort: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycle 42. The oldest unscored forecasts were already scored: cycle 43's sweep cleared the 64-row cohort at 02:44Z, and the scheduler scored one row per hourly cycle since (03:00:27Z, 04:00:16Z). No oldest unscored forecast remains unscored.
- **Totals:** scores 1749 → 1749 (+0 from this sweep), forecasts 3376 (before = after), outcomes 1749. Consistency sums all reconcile to 1749 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1355. Scores scored in the last 60m: 1 — the scheduler-scored row from the 03:59 cycle (`service:checkout:capacity_exceedance_24h`, prediction 1430.7, observed 3488.88, abs_error 2058.18, interval_hit true, resolved 04:00:09Z, scored 04:00:16Z). Since cycle 43 (scores 1747): +2, both scheduler-scored (03:00:27Z and 04:00:16Z).
- **Forecasts 3351 (cycle 43) → 3376 (+25), reconciled exactly:** the 02:59 cycle (11) + the 03:59 cycle (11) + 3 bare-name synthetic rows (BTCUSDT, ETHUSDT, NIFTY; as_of 04:04:04–04:05:31Z, created 04:04:39–04:05:57Z) — a separate small batch outside the hourly :59 cycle pattern, observed and unattributed, not a scheduler cycle.
- **Last scheduler cycles produced real forecasts:** 143 forecasts in the last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity, BTC/ETH/SOL variance, VyralX topic volume) in every hour 16:00–03:00Z, plus the 02:00 daily batch (8 synthetic rows, as_of exactly 02:00:00.001717Z) and the 3 bare-name rows above. Last three hourly cycles, each 11 rows: 01:59 cycle (as_of 01:59:41–01:59:59Z, rows created through 2026-12-03T02:02:29Z), 02:59 cycle (as_of 02:59:41–02:59:53Z, rows created 02:59:44–03:05:21Z), 03:59 cycle (as_of 03:59:41–03:59:49Z, rows created 03:59:44–04:04:26Z). Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series, 12 live rows in the window; latest 03:59 prediction 328.0, range 254.1–401.9, model naive@v1.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1749. (Cycle 43: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 798.73, RMSE 1118.49; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. The wide synthetic intervals (mean width 6015.17) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=219, interval_hit_rate 0.8950, coverage_80 1.0 (n=69), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714.
- **Calibration (n_scored 1749):** MAE 799.58, RMSE 961.98, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1496): hit_rate 1.0, coverage_80 1.0.
- **Resolution gap:** forecasts_no_outcome 1627, matured 1355 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 257, vyralx:trends:topic_volume_24h 255, macro ×4 at 110 each, trading ×3 at 111 each, bare-name BTCUSDT 16 / ETHUSDT 15 / NIFTY 15.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals.
- **Probe output:** 67,201 bytes, sha256 `f6c882217f5afdfdffad7391932a12894496110bc333546b594cfad0a634f462` (server-side `/tmp/m3_p22_399_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: unscored cohort empty so the sweep was a correct no-op as in cycle 42; last 3 scheduler cycles produced real forecasts; accuracy filed)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 3
