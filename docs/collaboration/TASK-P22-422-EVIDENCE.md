# TASK-P22-422 — Futuris: forecast accuracy scoring cycle 47 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 06:43:39–06:44:17 UTC (12:13:39–12:14:17 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 47 (sequel of cycle 46, TASK-P22-412, PR #3335 MERGED `335764e9`).
- **Assignment:** WATCH542 §4 (hub #3204 comment 7370068661) — P22-422 → Muse 3. Claim: hub #3204 comment 7370142024, after guard re-read through the newest hub comment at claim time (7370132007, ~12:12 IST; no competing claim). BE 11:55 §2 hold LIFTED (verdict column drained to 7, below the 10 cap).
- **Board:** live main `ea95501a` + WORK_BOARD.yaml read first-hand (snapshot 11:26:42 IST, board #52 content; board #53 PR #3342 OPEN carries the M3 → P22-422 head flip): TASK-P22-422 AVAILABLE / owner null, P1. Acceptance: cycle 47 produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse3/task-p22-422-futuris-scoring-cycle-47` from live main `ea95501a` (created via git/refs POST, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–46)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m3_p22_422_probe.py` on server 6, sha256 `4252534ffb52813412de82ef1e157935175c8855a9bde4ffc4b879391df1e166` — the cycle-46 probe (`/tmp/m3_p22_412_probe.py`, sha256 `284f2afdf5462b593b32742901e7e89bd89753b8dda94dc866e9a75a88646293`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_412_probe.json` → `/tmp/m3_p22_422_probe.json`, diff verified server-side: exactly one line). The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-422-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, NRestarts 0, port 8004. The service restarted once since cycle 46 (cycle-46 PID 230899 → 304513; M7's P22-412 verdict review 6164652284 already recorded the restart with "no filed number changed" — this probe confirms it: scores/forecasts reconcile with the 05:59 cycle, no filed number moved except by the scheduler).
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T06:43:39Z–06:44:17Z)

- **Unscored cohort: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45 and 46. The oldest unscored forecasts were already scored: cycle 46's probe found the cohort empty at 05:48Z, and the scheduler scored one row per hourly cycle since (05:00:25Z, 06:00:15Z). No oldest unscored forecast remains unscored.
- **Totals:** scores 1751 → 1751 (+0 from this sweep), forecasts 3398 (before = after), outcomes 1751. Consistency sums all reconcile to 1751 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1378. Event-only resolved: 0. Scores scored in the last 60m: 1 — the scheduler-scored row from the 05:59 cycle (`service:checkout:capacity_exceedance_24h`, prediction 1402.5, observed 3488.88, abs_error 2086.38, interval_hit true, resolved 06:00:08Z, scored 06:00:15Z). Since cycle 46 (scores 1750): +1, scheduler-scored (06:00:15Z).
- **Forecasts 3387 (cycle 46) → 3398 (+11), reconciled exactly:** the 05:59 cycle (11 rows). Reconciliation: forecasts +11, outcomes +1, forecasts_no_outcome 1637 → 1647 (+10) — the one scored row was a matured forecast that received its outcome, so matured 1379 → 1378 (−1). All four deltas agree.
- **Last scheduler cycles produced real forecasts:** 143 forecasts in the last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity, BTC/ETH/SOL variance, VyralX topic volume) in every hour 00:00–05:00Z, plus the 02:00 daily batch (8 synthetic rows, as_of exactly 02:00:00.001717Z, folded into the 02:00 bucket, n=19) and the 3 bare-name rows (BTCUSDT, ETHUSDT, NIFTY; as_of 04:04:04–04:05:31Z, created 04:04:39–04:05:57Z — the same small batch observed in cycles 44/45/46, folded into the 04:00 bucket, n=14). Last three hourly cycles, each 11 rows: 03:59 cycle (as_of 03:59:41–03:59:49Z, rows created through 2026-12-03T04:04:26Z), 04:59 cycle (as_of 04:59:41–04:59:52Z, rows created 04:59:44–05:05:35Z), 05:59 cycle (as_of 05:59:41–05:59:55Z, rows created 05:59:49–06:06:01Z). Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series, 12 live rows in the window; latest 05:59 prediction 328.0, range 254.1–401.9, model naive@v1.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1751. (Cycle 46: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 835.99, RMSE 1164.47; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (Cycle 46: n=71, MAE 818.38 — the 06:00:15-scored row entered the window.) The wide synthetic intervals (mean width 6002.11) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (Unchanged from cycle 46 on n/coverage/live slice.)
- **Calibration (n_scored 1751):** MAE 801.05, RMSE 964.00, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1498): hit_rate 1.0, coverage_80 1.0.
- **Resolution gap:** forecasts_no_outcome 1647, matured 1378 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 259, vyralx:trends:topic_volume_24h 257, macro ×4 at 112 each, trading ×3 at 113 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16. (Cycle 46: matured 1379 — the −1 is the scored row above.)
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals.
- **Probe output:** 66,727 bytes, sha256 `18ada0debfdc400cfd20f7039ffbf81c4f46b4e10d0e53f5b1e7eb24b395df59` (server-side `/tmp/m3_p22_422_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: unscored cohort empty so the sweep was a correct no-op as in cycles 42/44/45/46; last 3 scheduler cycles produced real forecasts; accuracy filed) — same convention as cycles 44/45/46 (P22-399), whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 3
