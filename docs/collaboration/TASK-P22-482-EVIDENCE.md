# TASK-P22-482 — Futuris: forecast-quality scoring cycle 51 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 11:39:05–11:39:43 UTC (17:09:05–17:09:43 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast-quality scoring cycle 51 — verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed.
- **Assignment:** WATCH553 §4 (hub #3204 comment 7376740710) — M15 → P22-482, free after P22-479 COMPLETE (PR #3420 OPEN). Claim: hub #3204 comment 7376958304, ~17:07 IST, first-in-time; no competing P22-482 claim. Sequel of cycle 50 (P22-471, PR #3425 OPEN, M003) and P22-435 (MERGED #3404, merge `6c8554b62`).
- **Board:** live main `6d7f4df3` + WORK_BOARD.yaml read first-hand: TASK-P22-482 AVAILABLE / owner null, P1. Acceptance: "Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed." Live-proof route: live Futuris scheduler + forecast store. Board flip rides the coordinator's board PR (#64 per WATCH553 §4) — no board hunk in this PR.
- **Branch:** `muse15/task-p22-482-futuris-forecast-quality-scoring-cycle-51` from live main `6d7f4df3` (created via git/refs POST 201, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–51)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m15_p22_482_probe.py` on server 6, sha256 `6e6094f2b6d8cf810905dde1c48ee27125a439f3cf373ae97013f6d51fd5cd92` — the P22-471 probe (`/tmp/m3_p22_471_probe.py`, sha256 `bf60e4e58aaa8a52773cc8927aebc0b9e8a0e83c55393ba481aaf658c577d448`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_471_probe.json` → `/tmp/m15_p22_482_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-482-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 (code re-confirmed 11:41:05Z) with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47/48/49/50/435, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T11:39:05Z–11:39:43Z)

- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts (sixth consecutive :08 cycle; :08 anchor CONFIRMED again):**
  - 09:08 UTC: 11 rows, as_of 09:08:00–09:08:13Z, created through 09:14:09Z; all 11 targets; live 1 / synthetic 10.
  - 10:08 UTC: 11 rows, as_of 10:08:00–10:08:13Z, created through 10:13:00Z; all 11 targets; live 1 / synthetic 10.
  - 11:08 UTC: 11 rows, as_of 11:08:00–11:08:16Z, created through 11:14:36Z; all 11 targets; live 1 / synthetic 10.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series: latest 3 rows (09:08 / 10:08 / 11:08) all prediction 328.0, range 254.1–401.9, model naive@v1 — the model repeats its prediction. 143 forecasts in the last 12h (hourly batches of 11; 02:00 daily batch n=19, 04:00 bucket n=14 as in prior cycles; no 06:00 bucket — cadence shifted :59→:08 after the 06:07:40 UTC restart, as flagged in cycle 48).
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46, 47, 48, 49, 50 and 435. The scheduler scored one row per cycle: newest scores are the 09:08, 10:08 and 11:08 checkout rows (predictions 1357.85 / 1343.75 / 1737.45, observed 3488.88 each, interval_hit true, resolved 09:08:32Z / 10:08:29Z / 11:08:31Z, scored 09:08:39Z / 10:08:37Z / 11:08:39Z). No oldest unscored forecast remains unscored. Scores scored in the last 60m: 1 — the 11:08:39Z row (`service:checkout:capacity_exceedance_24h`, prediction 1737.45, observed 3488.88, abs_error 1751.43, interval_hit true). Event-only resolved: 0.
- **Totals:** scores 1756 → 1756 (no new scores during the 38 s probe window; +0 since P22-471 — no new cycle ran between the two probes), forecasts 3453 (was 3453; +0), outcomes 1756 (was 1756; +0). Consistency sums all reconcile to 1756 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1428. Event-only resolved: 0.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1756. (P22-471: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 927.41, RMSE 1271.81; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (P22-471: identical.) The wide synthetic intervals (mean width 5846.20) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (P22-471: identical.) MAE 722.11, RMSE 949.07.
- **Calibration (n_scored 1756):** MAE 804.68, RMSE 969.03, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1503): hit_rate 1.0, coverage_80 1.0. (P22-471: live slice identical; synthetic n 1503 — unchanged.)
- **Resolution gap:** forecasts_no_outcome 1697, matured 1428 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 264, vyralx:trends:topic_volume_24h 262, macro ×4 at 117 each, trading ×3 at 118 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16. (P22-471: identical.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores).
- **Probe output:** 69,531 bytes, sha256 `18857f0e674d73d175f8590854a1484e530ec70a4d28359d77bf31bbb682fc1a` (server-side `/tmp/m15_p22_482_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on identical numbers

Every aggregate above is identical to cycle 50 (P22-471, probed 11:30:17–11:30:56Z) because no new scheduler cycle ran in the ~9 minutes between the two probes — the next cycle is 12:08 UTC. Cycle 51 is therefore a re-verification of the same 09:08 / 10:08 / 11:08 cycles, not new cycle evidence. The acceptance is still met: the last 3 cycles are verified to have produced real forecasts, the unscored cohort is empty, and the accuracy evidence is filed.

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: last 3 scheduler cycles produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in cycles 42/44–50/435; accuracy filed) — same convention as cycles 44/45/46/47/48/49/50/435, whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 15
