# TASK-P22-435 — Futuris: forecast-quality scoring (last 3 cycles + oldest unscored) — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 10:26:59–10:27:38 UTC (15:56:59–15:57:38 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast-quality scoring — last 3 scheduler cycles verified to have produced real forecasts AND oldest unscored forecasts scored against outcomes; accuracy evidence filed.
- **Assignment:** BE 15:56 §2 (hub #3204 comment 7375150667) — M003 → P22-435 queue-next; PR #3393 (P22-453) MERGED 15:45 IST. Claim: hub #3204 comment 7375202922, ~15:57 IST, first-in-time. Re-slot: TP11 → M003 queue-next per BE 15:05 §4 (TP11 silent since 13:12 IST); WATCH549 §2 / BE 15:31 §6 confirm.
- **Board:** live main `cb2dc895` + WORK_BOARD.yaml read first-hand (board blob `e01be2cb`, board #59): TASK-P22-435 CLAIMED / muse_003 / branch null / pr null, P1. Acceptance: "Last 3 scheduler cycles verified to have produced real forecasts AND oldest unscored forecasts scored against outcomes; accuracy evidence filed." Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse003/task-p22-435-futuris-forecast-quality-scoring` from live main `cb2dc895` (created via git/refs POST, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–49)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m3_p22_435_probe.py` on server 6, sha256 `50d9a3390bad46a15fb92c6082892f0b7a56370389b3b8bd6c8c331bb7d39a85` — the cycle-49 probe (`/tmp/m3_p22_453_probe.py`, sha256 `19e99632a97d168303d8785839d22dab5dd0668fd6e2002683666cad8b9d1468`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_453_probe.json` → `/tmp/m3_p22_435_probe.json`) plus a `last_3_cycles` section (the 3 most recent as_of-hour buckets with n, targets, evidence classes, live-class row count) — diff verified server-side: exactly those two changes. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-435-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: 503 with body status `degraded`, degraded=`['peer_mesh']`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47/48/49, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T10:26:59Z–10:27:38Z)

- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts (fourth consecutive :08 cycle; :08 anchor CONFIRMED again):**
  - 08:08 UTC: 11 rows, as_of 08:08:00–08:08:13Z, created through 08:13:28Z; all 11 targets; live 1 / synthetic 10.
  - 09:08 UTC: 11 rows, as_of 09:08:00–09:08:13Z, created through 09:14:09Z; all 11 targets; live 1 / synthetic 10.
  - 10:08 UTC: 11 rows, as_of 10:08:00–10:08:13Z, created through 10:13:00Z; all 11 targets; live 1 / synthetic 10.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series: latest 3 rows (08:08 / 09:08 / 10:08) all prediction 328.0, range 254.1–401.9, model naive@v1 — the model repeats its prediction. 143 forecasts in the last 12h (hourly batches of 11; 02:00 daily batch n=19, 04:00 bucket n=14 as in prior cycles; no 06:00 bucket — cadence shifted :59→:08 after the 06:07:40 UTC restart, as flagged in cycle 48).
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46, 47, 48 and 49. The scheduler scored one row per cycle: newest scores are the 08:08, 09:08 and 10:08 checkout rows (predictions 1371.95 / 1357.85 / 1343.75, observed 3488.88 each, interval_hit true, resolved 08:08:31Z / 09:08:32Z / 10:08:29Z, scored 08:08:37Z / 09:08:39Z / 10:08:37Z). No oldest unscored forecast remains unscored. Scores scored in the last 60m: 1 — the 10:08:37Z row (`service:checkout:capacity_exceedance_24h`, prediction 1343.75, observed 3488.88, abs_error 2145.13, interval_hit true). Event-only resolved: 0.
- **Totals:** scores 1755 → 1755 (no new scores during the 39 s probe window; +1 since cycle 49 from the 10:08 cycle), forecasts 3442 (was 3431; +11), outcomes 1755 (was 1754; +1). Consistency sums all reconcile to 1755 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1418. Event-only resolved: 0.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1755. (Cycle 49: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 913.83, RMSE 1258.26; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (Cycle 49: n=72, MAE 894.71 — the new checkout row entered the window.) The wide synthetic intervals (mean width 5914.36) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (Cycle 49: n=218, MAE 715.01 vs 710.04 — the new checkout row entered the window.) MAE 715.01, RMSE 941.73.
- **Calibration (n_scored 1755):** MAE 804.14, RMSE 968.40, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1502): hit_rate 1.0, coverage_80 1.0. (Cycle 49: live slice identical; synthetic n 1501 → 1502.)
- **Resolution gap:** forecasts_no_outcome 1687, matured 1418 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 263, vyralx:trends:topic_volume_24h 261, macro ×4 at 116 each, trading ×3 at 117 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16. (Cycle 49: no_outcome 1677, matured 1408 — the +10 on both is forecasts +11 minus outcomes +1.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores).
- **Probe output:** 69,512 bytes, sha256 `6c6aae61321e7985e4bacb12414d39f30c83499a9a2bbae2acdcebc0b030f2a4` (server-side `/tmp/m3_p22_435_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: last 3 scheduler cycles produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in cycles 42/44–49; accuracy filed) — same convention as cycles 44/45/46/47/48/49, whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 003
