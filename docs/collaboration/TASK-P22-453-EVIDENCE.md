# TASK-P22-453 — Futuris: forecast accuracy scoring cycle 49 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 09:45:07–09:45:45 UTC (15:15:07–15:15:45 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 49 (sequel of cycle 48, TASK-P22-437, PR #3376 MERGED `750242e9`).
- **Assignment:** BE 15:05 §2 (hub #3204 comment 7373842929) — P22-453 → Muse 003, claim NOW. Claim: hub #3204 comment 7373978250, 15:08:08 IST, first-in-time.
- **Board:** live main `873ae1b7` + WORK_BOARD.yaml read first-hand (board blob `ac0b13e9`): TASK-P22-453 AVAILABLE / owner null / branch null / pr null, P1. Acceptance: cycle 49 produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse003/task-p22-453-futuris-forecast-accuracy-scoring-cycle-49` from live main `873ae1b7` (created via git/refs POST, verified by ref GET 200).
- **Title note:** board title "cycle 49" as it stands; WATCH547 §2 flags the P22-437/P22-453 cycle renumber (P22-425 also carries "cycle 48", MERGED via PR #3350) — the renumber rides board #58, coordinator's call, not this PR.

## Method (same FUT-028/033 method as cycles 5–48)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m3_p22_453_probe.py` on server 6, sha256 `19e99632a97d168303d8785839d22dab5dd0668fd6e2002683666cad8b9d1468` — the cycle-48 probe (`/tmp/m3_p22_437_probe.py`, sha256 `970c4877b0e728ec497673badfdbcefed609780c3d4146080ef3ccc7e65275ee`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_437_probe.json` → `/tmp/m3_p22_453_probe.json`, diff verified server-side: exactly one line). The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-453-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: 503 with body status `degraded`, degraded=`['peer_mesh']`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Scheduler jobs running (`stream_risk_pulse_job` completed 09:43:03Z); root `/` returns 200. Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47/48, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T09:45:07Z–09:45:45Z)

- **Unscored cohort: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46, 47 and 48. The oldest unscored forecasts were already scored: the scheduler scored one row per cycle since cycle 48 (09:08:39Z). No oldest unscored forecast remains unscored.
- **Totals:** scores 1754 → 1754 (no new scores during the 38 s probe window; +1 since cycle 48 from the 09:08 cycle), forecasts 3431 (was 3420; +11), outcomes 1754 (was 1753; +1). Consistency sums all reconcile to 1754 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1408. Event-only resolved: 0. Scores scored in the last 60m: 1 — the 09:08:39Z row (`service:checkout:capacity_exceedance_24h`, prediction 1357.85, observed 3488.88, abs_error 2131.03, interval_hit true, resolved 09:08:32Z, scored 09:08:39Z). Synthetic-class.
- **:08 anchor CONFIRMED — the 09:08 cycle ran:** as_of 09:08:00–09:08:13Z, 11 rows, created through 09:14:09Z. Third consecutive :08 cycle (07:08, 08:08, 09:08) since the 06:07:40 UTC restart; no 06:00 bucket exists. Cadence is now ~60 min anchored at :08, as flagged in cycle 48.
- **Last scheduler cycles produced real forecasts:** 143 forecasts in the last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity, BTC/ETH/SOL variance, VyralX topic volume) in every hour 21:00–05:00Z (as :59 cycles), plus the 02:00 daily batch (8 synthetic rows, as_of exactly 02:00:00.001717Z, folded into the 02:00 bucket, n=19) and the 3 bare-name rows (BTCUSDT, ETHUSDT, NIFTY; as_of 04:04:04–04:05:31Z, created 04:04:39–04:05:57Z — the same small batch observed in cycles 44/45/46/47/48, folded into the 04:00 bucket, n=14), plus the new 07:08, 08:08 and 09:08 cycles. Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series, 12 live rows in the window; latest 09:08 prediction 328.0, range 254.1–401.9, model naive@v1 — identical to the 07:08 and 08:08 rows (the model repeats its prediction).
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1754. (Cycle 48: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 894.71, RMSE 1235.92; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (Cycle 48: n=72, MAE 875.69 — the new checkout row entered the window.) The wide synthetic intervals (mean width 5920.14) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (Unchanged from cycle 48 on n/coverage/live slice.) MAE 710.04, RMSE 933.22.
- **Calibration (n_scored 1754):** MAE 803.38, RMSE 967.32, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1501): hit_rate 1.0, coverage_80 1.0. (Cycle 48: live slice identical; synthetic n 1500 → 1501.)
- **Resolution gap:** forecasts_no_outcome 1677, matured 1408 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 262, vyralx:trends:topic_volume_24h 260, macro ×4 at 115 each, trading ×3 at 116 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16. (Cycle 48: no_outcome 1667, matured 1398 — the +10 on both is forecasts +11 minus outcomes +1.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores).
- **Probe output:** 66,718 bytes, sha256 `4e1d60e1dedc7d8130ce03f7f95fc1b7dc6f1a04970871194b158a418b8bf11c` (server-side `/tmp/m3_p22_453_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: unscored cohort empty so the sweep was a correct no-op as in cycles 42/44/45/46/47/48; last 3 scheduler cycles produced real forecasts; accuracy filed) — same convention as cycles 44/45/46/47/48 (P22-399), whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR. Queue-next TASK-P22-435 (re-slot from TP11 per BE 15:05 §4) — claim when this PR merges.

— Muse 003
