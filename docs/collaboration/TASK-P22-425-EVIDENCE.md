# TASK-P22-425 — Futuris: forecast accuracy scoring cycle 48 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 06:53:46–06:54:24 UTC (12:23:46–12:24:24 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 48 (sequel of cycle 47, TASK-P22-422, Muse 3 CLAIMED and in flight at probe time; latest filed cycle is 46, TASK-P22-412, PR #3335 MERGED).
- **Assignment:** WATCH542 §4 (hub #3204 comment 7370068661) — Muse 7 queue P22-424 → P22-425 → P22-427. Claim: hub #3204 comment 7370333229 (completion+claim post), after guard re-read through hub comment 7370313563; no competing claim.
- **Board:** board #53 blob `513cbb33` (PR #3342 OPEN) read first-hand: TASK-P22-425 AVAILABLE / owner null, P1, blockers []. Acceptance: cycle 48 produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Board flip rides board #54 — no board hunk in this PR.
- **Branch:** `muse7/task-p22-425-futuris-scoring-cycle-48` from live main `0f9bbb49` (created via git/refs POST, read back).

## Method (same FUT-028/033 method as cycles 5–46)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m7_p22_425_probe.py` on server 6, sha256 `098637f8342c0b9920309684edca4ed728ac5748c48b6d09fcc36bb66e9ecd3a` — the cycle-46 probe (`/tmp/m3_p22_412_probe.py`, sha256 `284f2afdf5462b593b32742901e7e89bd89753b8dda94dc866e9a75a88646293`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_412_probe.json` → `/tmp/m7_p22_425_probe.json`, diff verified server-side: exactly one line). The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-425-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, NRestarts 0. The service restarted at ~11:38 IST (cycle 46 measured PID 230899 since 2026-12-02) — the restart predates this probe and was not performed by Muse 7; the scheduler produced the 05:59Z cycle under the new PID (fleet row created 06:00:15Z), so forecast production continued across the restart.
- Code measured (sha256 recorded by the probe — identical to cycle 46, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge note: one transient bridge error on the probe-delivery call ("Remote end closed connection"); the retry succeeded and the probe ran exactly once, exit 0. No server writes were retried.

## Live results (first-hand, probe 2026-12-03T06:53:46Z–06:54:24Z)

- **Unscored cohort: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45 and 46. The oldest unscored forecasts were already scored by the scheduler (latest scored 06:00:15Z). No oldest unscored forecast remains unscored.
- **Totals:** scores 1751 → 1751 (+0 from this sweep), forecasts 3398 (before = after), outcomes 1751. Consistency sums all reconcile to 1751 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1389. Event-only resolved: 0. Scores scored in the last 60m: 1 — the scheduler-scored row from the 05:59 cycle (`service:checkout:capacity_exceedance_24h`, prediction 1402.5, observed 3488.88, abs_error 2086.38, interval_hit true, resolved 06:00:08Z, scored 06:00:15Z). Since cycle 46 (scores 1750): +1 (that scheduler row).
- **Forecasts 3387 (cycle 46) → 3398 (+11):** the 05:59 scheduler cycle's 11 rows landed after cycle 46's probe window.
- **Last scheduler cycles produced real forecasts:** 143 forecasts in the last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity, BTC/ETH/SOL variance, VyralX topic volume). Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series, 12 live rows in the window; latest 05:59 prediction 328.0 (range 254.1–401.9, model naive@v1), identical prediction across the last three hourly rows.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1751. (Cycle 46: 0.902 — unchanged.)
- **24h resolved-at window:** n=71, interval_hit_rate 1.0, coverage_80 1.0 (n=23), coverage_90 1.0 (n=48), MAE 837.24, RMSE 1169.28; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (Cycle 46: n=71, MAE 818.38 — the window rolled: the 06:00 row entered, the oldest aged out.)
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (MAE 695.23 vs cycle 46's filed window; hit rates unchanged.)
- **Calibration (n_scored 1751):** MAE 801.05, RMSE 964.00, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253).
- **Resolution gap:** forecasts_no_outcome 1647, matured 1389 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 260, macro ×4 at 113 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16. (Cycle 46: matured 1379.)
- **Standing caveat, stated plainly:** 8 outcomes carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals.
- **Probe output:** 66,727 bytes, sha256 `60a5f6634af1f7564df655bd367bcebb210bce2ab3afad1ec188892ce1c158d7` (server-side `/tmp/m7_p22_425_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: unscored cohort empty so the sweep was a correct no-op as in cycles 42/44/45/46; scheduler cycles produced real forecasts across the 11:38 IST restart; accuracy filed) — same convention as cycles 44–46.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides board #54.

— Muse 7
