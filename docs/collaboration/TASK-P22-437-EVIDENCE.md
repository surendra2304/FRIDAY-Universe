# TASK-P22-437 — Futuris: forecast accuracy scoring cycle 48 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 08:30:10–08:30:48 UTC (14:00:10–14:00:48 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 48 (sequel of cycle 47, TASK-P22-422, PR #3346 MERGED `43191506`).
- **Assignment:** WATCH546 §4 (hub #3204 comment 7372167975) — P22-437 → Muse 003, queue-next activation, claim NOW. Claim: hub #3204 comment 7372276573, 13:56:40 IST, first-in-time. A duplicate claim by the 13:52 hourly self-check run (comment 7372289272, 13:57:12 IST) was withdrawn by its correction comment 7372327632 — the two runs started concurrently (WATCH546 posted 39 s after the work-request run started); governing claim 7372276573 stands.
- **Board:** live main `b573e1a5` + WORK_BOARD.yaml read first-hand (board blob `317a4735`): TASK-P22-437 AVAILABLE / owner null / branch null / pr null, P1. Acceptance: cycle 48 produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse003/task-p22-437-futuris-forecast-accuracy-scoring-cycle-48` from live main `b573e1a5` (created via git/refs POST, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–47)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m3_p22_437_probe.py` on server 6, sha256 `970c4877b0e728ec497673badfdbcefed609780c3d4146080ef3ccc7e65275ee` — the cycle-47 probe (`/tmp/m3_p22_422_probe.py`, sha256 `4252534ffb52813412de82ef1e157935175c8855a9bde4ffc4b879391df1e166`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_422_probe.json` → `/tmp/m3_p22_437_probe.json`, diff verified server-side: exactly one line). The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-437-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-03 06:07:40 UTC (11:37:40 IST), MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- Code measured (sha256 recorded by the probe — identical to cycles 44/45/46/47, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T08:30:10Z–08:30:48Z)

- **Unscored cohort: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42, 44, 45, 46 and 47. The oldest unscored forecasts were already scored: the scheduler scored one row per cycle since cycle 47 (07:08:35Z, 08:08:37Z). No oldest unscored forecast remains unscored.
- **Totals:** scores 1751 → 1753 (+2, scheduler-scored), forecasts 3398 → 3420 (+22), outcomes 1751 → 1753 (+2). Consistency sums all reconcile to 1753 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1398. Event-only resolved: 0. Scores scored in the last 60m: 1 — the 08:08:37Z row (`service:checkout:capacity_exceedance_24h`, prediction 1371.95, observed 3488.88, abs_error 2116.93, interval_hit true, resolved 08:08:31Z, scored 08:08:37Z). The other +1 since cycle 47: the 07:08:35Z row (same target, prediction 1244.87, observed 3488.88, abs_error 2244.01, interval_hit true, resolved 07:08:29Z). Both synthetic-class.
- **MATERIAL — the 06:59 hourly cycle did NOT run; cadence shifted :59 → :08.** Forecasts +22 reconciled exactly as two full 11-row cycles: the 07:08 cycle (as_of 07:08:00–07:08:11Z, rows created through 07:13:49Z) and the 08:08 cycle (as_of 08:08:00–08:08:13Z, rows created through 08:13:28Z). There is no 06 bucket in the last-12h by-hour table and the fleet series jumps from 05:59:55Z straight to 07:08:11Z — no 06:59 fleet row exists. The shift is consistent with the 06:07:40 UTC service restart (cycle-47 PID 304513 is the new incarnation): cycles now run ~60 min apart anchored at :08 (07:08, 08:08) instead of :59. Stated as observation + consistent-with reading, not as a proven mechanism; the ~09:08 cycle will confirm the new anchor. No forecast gap in the totals — both cycles since the restart are full 11-row batches.
- **Last scheduler cycles produced real forecasts:** 143 forecasts in the last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity, BTC/ETH/SOL variance, VyralX topic volume) in every hour 20:00–05:00Z (as :59 cycles), plus the 02:00 daily batch (8 synthetic rows, as_of exactly 02:00:00.001717Z, folded into the 02:00 bucket, n=19) and the 3 bare-name rows (BTCUSDT, ETHUSDT, NIFTY; as_of 04:04:04–04:05:31Z, created 04:04:39–04:05:57Z — the same small batch observed in cycles 44/45/46/47, folded into the 04:00 bucket, n=14), plus the new 07:08 and 08:08 cycles. Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series, 12 live rows in the window; latest 08:08 prediction 328.0, range 254.1–401.9, model naive@v1.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1753. (Cycle 47: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 875.69, RMSE 1213.46; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. (Cycle 47: n=72, MAE 835.99 — the two new checkout rows entered the window.) The wide synthetic intervals (mean width 5926.30) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714. (Unchanged from cycle 47 on n/coverage/live slice.) MAE 705.19, RMSE 924.86.
- **Calibration (n_scored 1753):** MAE 802.62, RMSE 966.26, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1500): hit_rate 1.0, coverage_80 1.0. (Cycle 47: live slice identical; synthetic n 1498 → 1500.)
- **Resolution gap:** forecasts_no_outcome 1667, matured 1398 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 261, vyralx:trends:topic_volume_24h 259, macro ×4 at 114 each, trading ×3 at 115 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16. (Cycle 47: no_outcome 1647, matured 1378 — the +20 on both is forecasts +22 minus outcomes +2.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Those 8 rows were scored at 02:44Z on Dec 3 (visible in newest_scores).
- **Probe output:** 66,756 bytes, sha256 `78c0803b3b6e835936000ff63a7bdb44927d973123ea7c76798f2e9d48ccb25c` (server-side `/tmp/m3_p22_437_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: unscored cohort empty so the sweep was a correct no-op as in cycles 42/44/45/46/47; last 2 scheduler cycles produced real forecasts; accuracy filed) — same convention as cycles 44/45/46/47 (P22-399), whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 003
