# TASK-P22-471 — Futuris: forecast-quality scoring cycle 50 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 11:30:17–11:30:56 UTC (17:00:17–17:00:56 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast-quality scoring cycle 50 — verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed.
- **Assignment:** WATCH551 §5 (hub #3204 comment 7375937397) — M003 → P22-471, free after P22-435 COMPLETE (PR #3404); stands BE 16:31 §2 + BE 16:57 §5 (claim now or re-slot next run). Claim: hub #3204 comment 7376690787, 16:55:54 IST (actual per created_at; the claim post's "~17:11 IST" label was ~15 min fast, corrected in the verdict-filed post 7376778573). First-in-time; no competing P22-471 claim. Sequel of cycle 49 (P22-453, MERGED #3393) and P22-435 (MERGED #3404, merge `6c8554b62`).
- **Board:** live main `00a29404` + WORK_BOARD.yaml read first-hand: TASK-P22-471 CLAIMED / muse_003 / branch null / pr null, P1. Acceptance: "Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed." Live-proof route: live Futuris scheduler + forecast store. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse003/task-p22-471-futuris-forecast-quality-scoring-cycle-50` from live main `00a29404` (created via git/refs POST, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–50)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m3_p22_471_probe.py` on server 6, sha256 `bf60e4e58aaa8a52773cc8927aebc0b9e8a0e83c55393ba481aaf658c577d448` — the P22-435 probe (`/tmp/m3_p22_435_probe.py`, sha256 `50d9a3390bad46a15fb92c6082892f0b7a56370389b3b8bd6c8c331bb7d39a85`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_435_probe.json` → `/tmp/m3_p22_471_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-471-PROBE.py` in this PR (local sha256 matches the server-side sha; fetched via base64 — the bridge read_text route adds trailing bytes, not used). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: 503 with body status `degraded`, degraded=`['peer_mesh']`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47/48/49/435, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T11:30:17Z–11:30:56Z)

- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts (fifth consecutive :08 cycle; :08 anchor CONFIRMED again):**
  - 09:08 UTC: 11 rows, as_of 09:08:00–09:08:13Z, created through 09:14:09Z; all 11 targets; live 1 / synthetic 10.
  - 10:08 UTC: 11 rows, as_of 10:08:00–10:08:13Z, created through 10:13:00Z; all 11 targets; live 1 / synthetic 10.
  - 11:08 UTC: 11 rows, as_of 11:08:00–11:08:16Z, created through 11:14:36Z; all 11 targets; live 1 / synthetic 10.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series: latest 3 rows (09:08 / 10:08 / 11:08) all prediction 328.0, range 254.1–401.9, model naive@v1 — the model repeats its prediction. 143 forecasts in the last 12h (hourly batches of 11; 02:00 daily batch n=19, 04:00 bucket n=14 as in prior cycles; no 06:00 bucket — cadence shifted :59→:08 after the 06:07:40 UTC restart, as flagged in cycle 48).
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46, 47, 48, 49 and 435. The scheduler scored one row per cycle: newest scores are the 09:08, 10:08 and 11:08 checkout rows (predictions 1357.85 / 1343.75 / 1737.45, observed 3488.88 each, interval_hit true, resolved 09:08:32Z / 10:08:29Z / 11:08:31Z, scored 09:08:39Z / 10:08:37Z / 11:08:39Z). No oldest unscored forecast remains unscored. Scores scored in the last 60m: 1 — the 11:08:39Z row (`service:checkout:capacity_exceedance_24h`, prediction 1737.45, observed 3488.88, abs_error 1751.43, interval_hit true). Event-only resolved: 0.
- **Totals:** scores 1756 → 1756 (no new scores during the 39 s probe window; +1 since P22-435 from the 11:08 cycle), forecasts 3453 (was 3442; +11), outcomes 1756 (was 1755; +1). Consistency sums all reconcile to 1756 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1428. Event-only resolved: 0.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1756. (P22-435: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 927.41, RMSE 1271.81; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (P22-435: n=72, MAE 913.83 — the new checkout row entered the window.) The wide synthetic intervals (mean width 5846.20) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (P22-435: n=218, MAE 715.01 — the new checkout row entered the window.) MAE 722.11, RMSE 949.07.
- **Calibration (n_scored 1756):** MAE 804.68, RMSE 969.03, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1503): hit_rate 1.0, coverage_80 1.0. (P22-435: live slice identical; synthetic n 1502 → 1503.)
- **Resolution gap:** forecasts_no_outcome 1697, matured 1428 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 264, vyralx:trends:topic_volume_24h 262, macro ×4 at 117 each, trading ×3 at 118 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16. (P22-435: no_outcome 1687, matured 1418 — the +10 on both is forecasts +11 minus outcomes +1.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores).
- **Probe output:** 69,531 bytes, sha256 `7bfad54227f55d43a9b57501589943f39218578c341f0b80bb5c5e7a528fc568` (server-side `/tmp/m3_p22_471_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: last 3 scheduler cycles produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in cycles 42/44–49/435; accuracy filed) — same convention as cycles 44/45/46/47/48/49/435, whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 003
