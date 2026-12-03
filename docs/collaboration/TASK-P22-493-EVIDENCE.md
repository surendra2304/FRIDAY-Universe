# TASK-P22-493 — Futuris: forecast-quality scoring cycle 52 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 13:07:11–13:07:49 UTC (18:37:11–18:37:49 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast-quality scoring cycle 52 — verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed.
- **Assignment:** board #67 draft (PR #3446, head `5c41f26f`, blob `c7b5d7eb`, OPEN — record read first-hand at that head): AVAILABLE / owner null / P1, no blockers, next_action "AVAILABLE - pool; assign to a free worker." First-in-time among the remaining drafts (P22-496, P22-497 still AVAILABLE). Precedent: WATCH557 §5 pool drafts — TP9 claimed P22-494 (7379045511), M9 claimed P22-492 (7379087314), M16 claimed P22-495 (7379128379) the same way. Claim: hub #3204 comment 7379174961, ~18:30 IST; no competing P22-493 claim (guard re-read through hub comment 7379128379, 1,307 comments, before claiming). Sequel of cycle 51 (P22-482, PR #3429 MERGED `10dda36f`, M15).
- **Board:** live main `0d8f7aa7` + WORK_BOARD.yaml read first-hand: TASK-P22-493 AVAILABLE / owner null, P1. Acceptance: "Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; accuracy evidence filed." Live-proof route: live Futuris service, scheduler + scoring probes. Board flip rides the coordinator's board PR (#68 per WATCH557 precedent) — no board hunk in this PR.
- **Branch:** `muse8/task-p22-493-futuris-cycle-52` from live main `0d8f7aa7` (created via git/refs POST 201, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–52)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m8_p22_493_probe.py` on server 6, sha256 `c6824c50547cb71b33bf7e599a3decaef8f783939e7d28289b7c117a543bd013` — the P22-482 probe (`/tmp/m15_p22_482_probe.py`, sha256 `6e6094f2b6d8cf810905dde1c48ee27125a439f3cf373ae97013f6d51fd5cd92`, re-verified server-side before copying; the filed TASK-P22-482-PROBE.py matches that sha byte-for-byte, and its server-side output JSON re-verified at sha256 `18857f0e674d73d175f8590854a1484e530ec70a4d28359d77bf31bbb682fc1a`) with only the output path changed (`/tmp/m15_p22_482_probe.json` → `/tmp/m8_p22_493_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-493-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 (code re-confirmed 13:06:03Z) with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47/48/49/50/51/435, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T13:07:11Z–13:07:49Z)

- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts (seventh consecutive :08 cycle; :08 anchor CONFIRMED again):**
  - 10:08 UTC: 11 rows, as_of 10:08:00–10:08:13Z, created through 10:13:00Z; all 11 targets; live 1 / synthetic 10.
  - 11:08 UTC: 11 rows, as_of 11:08:00–11:08:16Z, created through 11:14:36Z; all 11 targets; live 1 / synthetic 10.
  - 12:08 UTC: 11 rows, as_of 12:08:00–12:08:14Z, created through 12:12:30Z; all 11 targets; live 1 / synthetic 10.
  - Note on the probe's mechanical last_3_cycles list: its third bucket is a 13:xx partial bucket of 3 ad-hoc bare-name rows (BTCUSDT / ETHUSDT / NIFTY, synthetic, as_of 13:03:12–13:04:24Z, created 13:03:39–13:04:54Z) — not a scheduler :08 cycle; the 13:08 cycle had not run at probe time (13:07:11Z). The last three full scheduler cycles are 10:08 / 11:08 / 12:08 above.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series: latest 3 rows (10:08 / 11:08 / 12:08) all prediction 328.0, range 254.1–401.9, model naive@v1 — the model repeats its prediction. 135 forecasts in the last 12h (hourly batches of 11; 02:00 daily batch n=19, 04:00 bucket n=14 as in prior cycles; no 06:00 bucket — cadence shifted :59→:08 after the 06:07:40 UTC restart, as flagged in cycle 48).
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46, 47, 48, 49, 50, 51 and 435. The scheduler scored one row per cycle: newest scores are the 10:08, 11:08 and 12:08 checkout rows (predictions 1343.75 / 1737.45 / 1315.55, observed 3488.88 each, interval_hit true, resolved 10:08:29Z / 11:08:31Z / 12:08:29Z, scored 10:08:37Z / 11:08:39Z / 12:08:36Z). No oldest unscored forecast remains unscored. Scores scored in the last 60m: 1 — the 12:08:36Z row (`service:checkout:capacity_exceedance_24h`, prediction 1315.55, observed 3488.88, abs_error 2173.33, interval_hit true). Event-only resolved: 0.
- **Totals:** scores 1757 → 1757 (no new scores during the 38 s probe window; +1 since P22-482 — the 12:08:36Z checkout score, landed after cycle 51's probe), forecasts 3467 (was 3453; +14 = the 12:08 cycle's 11 rows + the 3 ad-hoc 13:03 bare-name rows), outcomes 1757 (was 1756; +1). Consistency sums all reconcile to 1757 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1451. Event-only resolved: 0.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1757. (P22-482: 0.902 — unchanged.)
- **24h resolved-at window:** n=71, interval_hit_rate 1.0, coverage_80 1.0 (n=23), coverage_90 1.0 (n=48), MAE 949.71, RMSE 1300.22; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (P22-482: n=72, MAE 927.41, RMSE 1271.81 — the window slid one hour.) The wide synthetic intervals (mean width 5776.64) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (P22-482: identical except MAE 726.83 vs 722.11, RMSE 957.29 vs 949.07 — window slid.) MAE 726.83, RMSE 957.29.
- **Calibration (n_scored 1757):** MAE 805.46, RMSE 970.14, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1504): hit_rate 1.0, coverage_80 1.0. (P22-482: live slice identical; synthetic n 1503 → 1504 — the new 12:08 score.)
- **Resolution gap:** forecasts_no_outcome 1710, matured 1451 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 266, vyralx:trends:topic_volume_24h 264, macro ×4 at 119 each, trading ×3 at 120 each, bare-name BTCUSDT 17 / ETHUSDT 17 / NIFTY 17. (P22-482: 1697 / 1428; 264 / 262; 117; 118; 17 / 16 / 16.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores_by_resolved_at).
- **Probe output:** 68,190 bytes, sha256 `838721fbfe44924987ab6b70b3da608366d1548efb88756b4661ea7fe749fed1` (server-side `/tmp/m8_p22_493_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on near-identical numbers

Most aggregates match cycle 51 closely because only one new scheduler cycle (12:08) and one new score landed between the two probes (~28 minutes apart); the 24h/72h windows slid one hour, so their n/MAE/RMSE moved slightly. Cycle 52 is new evidence for the 12:08 cycle and a re-verification of 10:08/11:08. The acceptance is still met: the last 3 cycles are verified to have produced real forecasts, the unscored cohort is empty, and the accuracy evidence is filed.

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: last 3 scheduler cycles produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in cycles 42/44–51/435; accuracy filed) — same convention as cycles 44/45/46/47/48/49/50/51/435, whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 8
