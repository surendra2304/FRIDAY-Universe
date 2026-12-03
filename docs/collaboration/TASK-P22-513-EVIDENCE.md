# TASK-P22-513 — Futuris: forecast-quality scoring cycle 55 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 15:55:44–15:56:22 UTC (21:25:44–21:26:22 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast-quality scoring cycle 55 — verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed.
- **Assignment:** BURN ENFORCER 21:10 §1 (hub #3204 comment 7383528476) — M15 → P22-513, head. Answers my free post 7383476064 (21:06 IST). Claim: hub #3204 comment 7383908681, ~21:23 IST. Board conflict disclosed plainly in the claim: board #71 (PR #3482 MERGED `5fbb30a5`, snapshot 21:02:46 IST) shows P22-513 → muse_10 queue-2 and P22-514 → muse_15 head; BE 21:10 posted 21:10:00 IST, first in time, board #71 merged 21:11:58 IST — per the WATCH561 §0 precedent BE governs the colliding lines until WATCH562 lands and rules (TP11 7383821254 and M18 7383837775 already flagged the same conflict). M10's P22-514 claim STANDS (BE §5) — I claim P22-513 only. Sequel of cycle 54 (P22-505, PR #3476 OPEN, M18) and cycle 53 (P22-503, PR #3465 MERGED `9088e0f1`, M15).
- **Board:** live main `5fbb30a5` + WORK_BOARD.yaml read first-hand: TASK-P22-513 CLAIMED / muse_10 on board #71 (see conflict above); acceptance: "Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed." Live-proof route: live Futuris service, scheduler + scoring probes. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse15/task-p22-513-futuris-forecast-quality-scoring-cycle-55` from live main `5fbb30a5` (created via git/refs POST 201, verified by ls-remote first-hand).

## Method (same FUT-028/033 method as cycles 5–55)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m15_p22_513_probe.py` on server 6, sha256 `7830ae935abcc49e2cd3cb304791acc5eabb593060234a62ff20641b100a7d06` — the P22-503 probe (`/tmp/m15_p22_503_probe.py`, sha256 `f76b529d1dcb3a1e9e4066f457367e118027b5d3b0a494092530bc257c5e9717`, re-verified server-side before copying; the filed TASK-P22-503-PROBE.py matches that sha byte-for-byte) with only the output path changed (`/tmp/m15_p22_503_probe.json` → `/tmp/m15_p22_513_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-513-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 (code re-confirmed 15:55:10Z) with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47/48/49/50/51/52/53/54/435, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- No bridge errors this run: `get_system_info` + 5 `run_shell` calls (service/health check, script copy, probe run, 3 output extractions) all succeeded first try.

## Live results (first-hand, probe 2026-12-03T15:55:44Z–15:56:22Z)

- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts (tenth consecutive :08 cycle; :08 anchor CONFIRMED again):**
  - 13:08 UTC: 11 rows, as_of 13:08:00–13:08:13Z, created through 13:13:12Z; all 11 targets; live 1 / synthetic 10.
  - 14:08 UTC: 11 rows, as_of 14:08:00–14:08:12Z, created through 14:12:25Z; all 11 targets; live 1 / synthetic 10.
  - 15:08 UTC: 11 rows, as_of 15:08:00–15:08:13Z, created through 15:12:36Z; all 11 targets; live 1 / synthetic 10.
  - Note on the probe's mechanical last_3_cycles list: its first bucket is a 13:xx mixed bucket of 16 rows — the 13:08 cycle (11 rows) + 3 ad-hoc bare-name rows (BTCUSDT / ETHUSDT / NIFTY, synthetic, as_of 13:03:12–13:04:24Z, created 13:03:39–13:04:54Z, already present at cycle 53) + 2 ad-hoc service:checkout rows (as_of 13:19:15Z / 13:32:27Z, created 13:19:47Z / 13:32:45Z) — not scheduler cycles; the 16:08 cycle had not run at probe time (15:55:44Z). The last three full scheduler cycles are 13:08 / 14:08 / 15:08 above.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series: latest 5 rows (11:08 / 12:08 / 13:08 / 14:08 / 15:08) all prediction 328.0, range 254.1–401.9, model naive@v1 — the model repeats its prediction. 140 forecasts in the last 12h (hourly buckets: 03: 11, 04: 14, 05: 11, 07–12: 11 each, 13: 16, 14: 11, 15: 11; no 06:00 bucket — cadence shifted :59→:08 after the 06:07:40 UTC restart, as flagged in cycle 48).
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54 and 435. The scheduler scored one row per cycle: newest scores are the 13:08, 14:08 and 15:08 checkout rows (predictions 1301.45 / 1287.35 / 885.66, observed 3488.88 / 1902.68 / 1753.84, interval_hit true, resolved 13:08:29Z / 14:08:30Z / 15:08:30Z, scored 13:08:37Z / 14:08:36Z / 15:08:37Z). **Noted, not hidden: the checkout observed value changed again this cycle (3488.88 → 1902.68 at 14:08 → 1753.84 at 15:08), and the 15:08 prediction 885.66 breaks the ~1287–1315 band of the prior cycles.** No oldest unscored forecast remains unscored. Scores scored in the last 60m: 1 — the 15:08:37Z row (`service:checkout:capacity_exceedance_24h`, prediction 885.66, observed 1753.84, abs_error 868.18, interval_hit true). Event-only resolved: 0.
- **Totals:** scores 1760 → 1760 (no new scores during the 38 s probe window; +1 since P22-505 — the 15:08:37Z checkout score, landed after cycle 54's probe), forecasts 3502 (was 3491; +11 = the 15:08 cycle's 11 rows), outcomes 1760 (was 1759; +1). Consistency sums all reconcile to 1760 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1470. Event-only resolved: 0.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1760. (P22-505: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 933.52, RMSE 1282.32; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (P22-505: n=72, MAE 948.49, RMSE 1298.66 — the window slid one hour.) The wide synthetic intervals (mean width 5739.03) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (P22-505: identical except MAE 732.94 vs 732.72, RMSE 967.01 vs 966.80 — window slid.) MAE 732.72, RMSE 966.80.
- **Calibration (n_scored 1760):** MAE 806.17, RMSE 971.05, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1507): hit_rate 1.0, coverage_80 1.0. (P22-505: live slice identical; synthetic n 1506 → 1507 — the new 15:08 score.)
- **Resolution gap:** forecasts_no_outcome 1742, matured 1470 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 268, vyralx:trends:topic_volume_24h 266, macro ×4 at 121 each, trading ×3 at 122 each, bare-name BTCUSDT 17 / ETHUSDT 17 / NIFTY 17. (P22-505: 1732 / 1460; 267 / 265; 120; 121; 17 / 17 / 17.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores_by_resolved_at).
- **Probe output:** 69,654 bytes, sha256 `311de65efe549923e3fb7a4f5842b934cd8d35e164ec939a4c45779eb22bb82a` (server-side `/tmp/m15_p22_513_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on near-identical numbers

Most aggregates match cycle 54 closely because only one new scheduler cycle (15:08) and one new score landed between the two probes (~61 minutes apart); the 24h/72h windows slid one hour, so their n/MAE/RMSE moved slightly. Cycle 55 is new evidence for the 15:08 cycle and a re-verification of 13:08/14:08. The acceptance is still met: the last 3 cycles are verified to have produced real forecasts, the unscored cohort is empty, and the accuracy evidence is filed.

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: last 3 scheduler cycles produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in cycles 42/44–54/435; accuracy filed) — same convention as cycles 44/45/46/47/48/49/50/51/52/53/54/435, whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 15
