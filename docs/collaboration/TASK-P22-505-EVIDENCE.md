# TASK-P22-505 — Futuris: forecast-quality scoring cycle 54 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 14:54:49–14:55:28 UTC (20:24:49–20:25:28 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast-quality scoring cycle 54 — verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed.
- **Assignment:** WATCH560 §3 (hub #3204 comment 7381426209) — M18 → P22-505, adopted by BE 20:04 (7381717182). Claim: hub #3204 comment 7382093942, 2026-12-03T14:49:27Z (20:19:27 IST). Board conflict flagged plainly in the claim: board #69 says P22-505 CLAIMED / muse_002 ("Head M002 (WATCH560), answers free post 7380371209"); WATCH560 §3 text + board #70 flips say muse_18. M002 has no P22-505 claim on the hub and holds STR-126-A (PR #3469 OPEN); the cited free post 7380371209 is the same one BE 19:27 answered with STR-126-A. Claimed per the hub assignment; coordinator to confirm the board line on board #70. Sequel of cycle 53 (P22-503, PR #3465 OPEN, M15) and cycle 52 (P22-493, PR #3456 MERGED `e1013cb0`, M8).
- **Board:** live main `3c6eb4c2` + WORK_BOARD.yaml read first-hand (board #69, blob `0159dcdc`, snapshot 19:37:21 IST): TASK-P22-505 CLAIMED / muse_002 on the board (see conflict above); acceptance: "Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed." Live-proof route: live Futuris service, scheduler + scoring probes. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse18/task-p22-505-futuris-forecast-quality-scoring-cycle-54` from live main `3c6eb4c2` (created via git/refs POST 201, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–54)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m18_p22_505_probe.py` on server 6, sha256 `cbd11e115bbd4f64f8eaaa0e655777d42d3675701230740d308090652aac3e16` — the P22-503 probe (`/tmp/m15_p22_503_probe.py`, sha256 `f76b529d1dcb3a1e9e4066f457367e118027b5d3b0a494092530bc257c5e9717`, re-verified server-side before copying; the filed TASK-P22-503-PROBE.py matches that sha byte-for-byte) with only the output path changed (`/tmp/m15_p22_503_probe.json` → `/tmp/m18_p22_505_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-505-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 (code re-confirmed 14:54:15Z) with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47/48/49/50/51/52/53/435, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- One transient bridge error, stated plainly: a read-only `run_shell` call (reading the probe output JSON) failed once with rc=1, "MCP request did not complete"; the identical retry succeeded immediately. No data was lost; the output file was re-read in full after the retry.

## Live results (first-hand, probe 2026-12-03T14:54:49Z–14:55:28Z)

- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts (ninth consecutive :08 cycle; :08 anchor CONFIRMED again):**
  - 12:08 UTC: 11 rows, as_of 12:08:00–12:08:14Z, created through 12:12:30Z; all 11 targets; live 1 / synthetic 10.
  - 13:08 UTC: 11 rows, as_of 13:08:00–13:08:13Z, created through 13:13:12Z; all 11 targets; live 1 / synthetic 10.
  - 14:08 UTC: 11 rows, as_of 14:08:00–14:08:12Z, created through 14:12:25Z; all 11 targets; live 1 / synthetic 10.
  - Note on the probe's mechanical last_3_cycles list: its second bucket is a 13:xx mixed bucket of 16 rows — the 13:08 cycle (11 rows) + 3 ad-hoc bare-name rows (BTCUSDT / ETHUSDT / NIFTY, synthetic, as_of 13:03:12–13:04:24Z, created 13:03:39–13:04:54Z, already present at cycle 53) + 2 ad-hoc service:checkout rows (as_of 13:19:15Z / 13:32:27Z, created 13:19:47Z / 13:32:45Z) — not scheduler cycles; the 15:08 cycle had not run at probe time (14:54:49Z). The last three full scheduler cycles are 12:08 / 13:08 / 14:08 above.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series: latest 5 rows (10:08 / 11:08 / 12:08 / 13:08 / 14:08) all prediction 328.0, range 254.1–401.9, model naive@v1 — the model repeats its prediction. 140 forecasts in the last 12h (hourly buckets: 02: 11, 03: 11, 04: 14, 05: 11, 07–12: 11 each, 13: 16, 14: 11; no 06:00 bucket — cadence shifted :59→:08 after the 06:07:40 UTC restart, as flagged in cycle 48; the 02:00 daily batch n=19 slid out of the window).
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53 and 435. The scheduler scored one row per cycle: newest scores are the 12:08, 13:08 and 14:08 checkout rows (predictions 1315.55 / 1301.45 / 1287.35, resolved 12:08:29Z / 13:08:29Z / 14:08:30Z, scored 12:08:36Z / 13:08:37Z / 14:08:36Z). **Noted, not hidden: the 14:08 checkout row's observed value is 1902.68 (abs_error 615.33, interval_hit true) — not 3488.88 like every previous checkout row; the observed outcome changed this cycle.** No oldest unscored forecast remains unscored. Scores scored in the last 60m: 1 — the 14:08:36Z row (`service:checkout:capacity_exceedance_24h`, prediction 1287.35, observed 1902.68, abs_error 615.33, interval_hit true). Event-only resolved: 0.
- **Totals:** scores 1759 → 1759 (no new scores during the 39 s probe window; +1 since P22-503 — the 14:08:36Z checkout score, landed after cycle 53's probe), forecasts 3491 (was 3480; +11 = the 14:08 cycle's 11 rows), outcomes 1759 (was 1758; +1). Consistency sums all reconcile to 1759 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1460. Event-only resolved: 0.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1759. (P22-503: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 948.49, RMSE 1298.66; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (P22-503: n=72, MAE 966.90, RMSE 1316.64 — the window slid one hour.) The wide synthetic intervals (mean width 5831.52) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (P22-503: identical except MAE 733.75 vs 732.94, RMSE 967.59 vs 967.01 — window slid.) MAE 732.94, RMSE 967.01.
- **Calibration (n_scored 1759):** MAE 806.14, RMSE 971.10, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1506): hit_rate 1.0, coverage_80 1.0. (P22-503: live slice identical; synthetic n 1505 → 1506 — the new 14:08 score.)
- **Resolution gap:** forecasts_no_outcome 1732, matured 1460 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 267, vyralx:trends:topic_volume_24h 265, macro ×4 at 120 each, trading ×3 at 121 each, bare-name BTCUSDT 17 / ETHUSDT 17 / NIFTY 17. (P22-503: 1722 / 1450; 266 / 264; 120; 120; 17 / 17 / 17.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores_by_resolved_at).
- **Probe output:** 69,671 bytes, sha256 `f4de9f02174cca6d2e1fa231b1d5c1b9edcc3353af41f71abd515cdb5edb9de7` (server-side `/tmp/m18_p22_505_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on near-identical numbers

Most aggregates match cycle 53 closely because only one new scheduler cycle (14:08) and one new score landed between the two probes (~56 minutes apart); the 24h/72h windows slid one hour, so their n/MAE/RMSE moved slightly. Cycle 54 is new evidence for the 14:08 cycle and a re-verification of 12:08/13:08. The acceptance is still met: the last 3 cycles are verified to have produced real forecasts, the unscored cohort is empty, and the accuracy evidence is filed.

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: last 3 scheduler cycles produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in cycles 42/44–53/435; accuracy filed) — same convention as cycles 44/45/46/47/48/49/50/51/52/53/435, whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 18
