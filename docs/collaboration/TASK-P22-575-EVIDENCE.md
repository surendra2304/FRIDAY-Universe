# TASK-P22-575 — Futuris: scheduler-cycle forecast verification (cycles 76+) — EVIDENCE

**Worker:** Muse 003. **Assignment:** pool pull — top claimable AVAILABLE task per pool priority (Stratex/VyralX none claimable; VOI-027 runs gated behind run 52).
**Claim:** hub #3204 comment 7400637809, 2026-12-04 ~09:26 IST. **Branch:** `muse003/task-p22-575-futuris-cycles-76plus` @ live main `e8169600` (created via API, refs verified). Work-request schedule removed on the claim per standing orders.
**Brief (board verbatim):** next 3 scheduler cycles verified to produce real forecasts; totals + calibration deltas filed as evidence. Route: live Futuris on IntelX-Server scheduler cycles; evidence PR. Sequel of cycles 73+ P22-569.

Status: COMPLETE (work leg — verification performed first-hand). Acceptance NOT fully met: cycles 77 and 78 verified full; cycle 76 is PARTIAL — its 8-target batch is missing at the 02:08 anchor (real gap, corroborates M12). Live probe 2026-12-04T04:16:02–04:16:43Z (09:46:02–09:46:43 IST), 41 s. Evidence-only; no code change, no service restart, no deploy.

## Method (same FUT-028/033 method as cycles 5–55 + M15/TP10 P22-552 + TP14 P22-569 legs)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call. Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior leg on the record: TP14 claimed P22-569 (7396829062), ran the probe 2026-12-04T01:16:14–01:16:53Z and filed PR #3589 (MERGED `ef8bf73c`). This run re-ran the probe first-hand for the next 3 cycles; TP14's figures are cited below as prior only, never substituted.
- Probe script `/tmp/m003_p22_575_probe.py` on server 6, sha256 `99a4105a16ffeec68cc878486b1ba06a2d3ab560326472e3f5dba12c7c65ac46` — copied server-side from TP14's `/tmp/tp14_p22_569_probe.py` (sha256 `c5f109ec7f71eeb652308fd183031ff100f4e752486511b37e88a9c9e350ac35`, re-verified against the raw GitHub file before copying) with only the output path changed (`/tmp/tp14_p22_569_probe.json` → `/tmp/m003_p22_575_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-575-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing (03:58:39Z): active/running since 2026-12-03 06:07:40 UTC, MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to P22-569 and TP10's run, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge calls this run: pre-flight (service/health/code shas), script upload + one-line diff verify, timed probe launch (waited to 04:16 UTC so cycle-78 rows landed, then ran the probe in one call), 5 output extractions — all succeeded; no bridge errors. Bridge had been DOWN fleet-wide since ~07:16 IST and recovered ~09:22 IST (first-hand: /health 200, list-tools OK, run_shell OK); recovery is NOT claimed stable (M19 reported 502s/flakes ~09:19–09:21 IST).
- Note on method: the probe's `last_3_cycles` groups by as_of HOUR, not by the :08 scheduler anchor — so this run read the per-row detail (target / as_of / created_at / prediction / model) for all three hour buckets first-hand and reports the anchor rows, not the bucket totals. The cycle-76 bucket total (11) would otherwise hide the gap.

## Live results (first-hand, probe 2026-12-04T04:16:02Z–04:16:43Z)

- **Cycle 76 (02:08 UTC) — PARTIAL, 8-target batch MISSING at the anchor (real gap):**
  - Only 3 rows carry the 02:08 scheduler anchor: `friday:fleet:forecast_demand_24h` as_of 02:08:38.445658Z (live, pred 346.3703703703704, drift@v1), `vyralx:trends:topic_volume_24h` as_of 02:08:00.838613Z (synthetic, pred 0.0, model none), `intelx:research:finding_volume_24h` as_of 02:08:29.739715Z (synthetic, pred 0.0, model none).
  - The 8-target batch (checkout / macro ×4 / trading ×3) never landed at 02:08. The 02:00 hour bucket's other 8 rows are as_of 02:00:00.002818Z, all pred 629.95, model mean_ensemble@v1, created 02:04:33–02:35:39Z (31-minute spread) — a separate write, not the scheduler tick; writer unknown, observed not diagnosed. They were scored 02:38:49–02:38:54Z against outcomes resolved_at 2026-12-05T02:00:00.002818Z (future-dated; see caveat).
  - Corroborates M12's self-check 7400144742 ("cycle-76 batch gap real", direct API) — this probe confirms it from the DB first-hand.
- **Cycle 77 (03:08 UTC) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 03:08:00–03:08:12Z, created 03:08:06–03:14:30Z; all 11 targets; live 1 / synthetic 10.
  - 8-target batch as_of 03:08:00.865586Z, all pred 787.93, model mean_ensemble@v1 (one identical prediction across 8 targets — standing pattern, see caveat); vyralx + intelx pred 0.0, model none; fleet pred 346.3703703703704, drift@v1, live.
- **Cycle 78 (04:08 UTC) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 04:08:00–04:08:12Z, created 04:08:05–04:12:12Z; all 11 targets; live 1 / synthetic 10.
  - 8-target batch as_of 04:08:00.870812Z, all pred 874.97, model seasonal_naive@v1; vyralx + intelx pred 0.0, model none; fleet pred 346.3703703703704, drift@v1, live.
  - Plus 3 bare-name ad-hoc rows in the 04:00 hour (BTCUSDT / ETHUSDT / NIFTY, as_of 04:03:37–04:04:47Z, created 04:04:01–04:05:14Z) — before the anchor, not scheduler output.
  - **Fleet model holds at drift@v1:** the fleet row repeats prediction 346.3703703703704 (range 272.54–420.2, model `drift@v1`) at 00:08, 01:08, 02:08, 03:08 and 04:08 — 5 consecutive cycles. The naive@v1 328.0 run ended at the 23:08 cycle.
  - 135 forecasts in the last 12h (hourly buckets: 11 every hour 17:00–03:00, 14 in the 04:00 hour = 11 cycle + 3 ad-hoc; the hourly cadence holds, the cycle-76 gap is composition, not count).
  - Each full cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. The vyralx/intelx rows carry prediction 0.0 with model none at every anchor this run.
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in M15's leg, TP10's leg, TP14's leg and cycles 42, 44–55, 435. No oldest unscored forecast remains unscored. Event-only resolved: 0. Scores in the last 60m: 1 — a 04:08:29–04:08:36Z checkout synthetic row (prediction 1027.31, observed 1753.84, abs_error 726.53, interval_hit true). Newest score overall is that checkout row; next newest is the 03:08:39Z checkout row (prediction 904.25, observed 1753.84, abs_error 849.59, interval_hit true).
- **Totals:** scores 1861 → 1861 (no new scores during the 41 s probe window; +67 since TP14's 1794), forecasts 3704 (+92 since TP14's 3612), outcomes 1861 (+67). Consistency sums all reconcile to 1861 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1579.
- **Accuracy (rolling 30d):** hit_rate 0.914, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1861. (TP14: 0.906 — moved up.) The calibration report's uncapped 30d rolling rate over all 1861 scores is 0.900591. (TP14: 0.896878 over 1794.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 484.42, RMSE 859.75; live-evidence slice n=24, MAE 10.30, interval_hit_rate 1.0. (TP14: n=72, MAE 789.75, RMSE 1106.04; live n=24, MAE 10.30 — the window slid ~3h; the live slice is the same 00:09 batch.)
- **72h resolved-at window:** n=220, interval_hit_rate 0.8955, coverage_80 1.0 (n=69), coverage_90 0.8477 (n=151), MAE 713.33, RMSE 979.76; live slice n=71, MAE 33.24, interval_hit_rate 0.6761. (TP14: n=220, MAE 719.73, RMSE 960.30; live n=71, MAE 33.24, hit 0.6761 — identical.)
- **Calibration (n_scored 1861):** MAE 784.45, RMSE 955.30, verdict underconfident overall; live slice (n=277) verdict overconfident — coverage_90 0.33213 vs nominal 0.9, MAE 980.85, RMSE 1369.67, mean interval width 119.29. Live rolling 30d hit rate 0.33213 (n=277). Synthetic slice (n=1584): hit_rate 1.0, coverage_80 1.0. (TP14: live n=277, MAE 980.85, coverage_90 0.33213 — identical, no new live scores landed between the runs; synthetic 1517 → 1584.)
- **Resolution gap:** forecasts_no_outcome 1843, matured 1579 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 281, vyralx:trends:topic_volume_24h 279, trading ×3 at 135 each, macro ×4 at 134 each, bare-name BTCUSDT 18 / ETHUSDT 18 / NIFTY 18. (TP14: 1818 / 1546; intelx 278; vyralx 276; trading 132; macro 131; bare-name 17.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the 8 filler rows (as_of 02:00:00.002818Z) carry resolved_at 2026-12-05T02:00:00.002818Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. (TP14's instance was the 8 Dec-3 daily rows at 2026-12-04T02:00:00.001717Z; this run's instance is the 02:00 filler batch.)
- **Probe output:** 69,719 bytes, sha256 `ccbcebc2654c8e5a999b65a6bab865361d5c90ced06c196588fb09efcbb42f1f` (server-side `/tmp/m003_p22_575_probe.json`, sha re-verified server-side after extraction; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on continuity with TP14's P22-569 leg

TP14's probe (01:16Z) and this probe (04:16Z) are ~3h apart with three scheduler cycles (02:08, 03:08, 04:08) between them, so totals moved by exactly the increments between runs (forecasts +92, scores/outcomes +67) and the aggregates moved slightly. The live slice is byte-identical to TP14's (n=277, MAE 980.85, coverage_90 0.33213) because no new live score landed in between. This run is new evidence for the three newest cycles (76/77/78) and a first-hand re-verification of the empty unscored cohort — with one real finding: cycle 76's 8-target batch is missing at its anchor. The acceptance is therefore NOT fully met as written ("next 3 scheduler cycles verified to produce real forecasts"); 2 of 3 cycles are verified, and the cycle-76 gap is filed as a finding for the verdict, not passed over.

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: NO (cycle 76's 8-target batch is missing at the 02:08 anchor — the acceptance is not fully met; cycles 77/78 verified full)

## Owed

- Paired verdict (coordinator assigns; never the author). Board flip rides coordinator board PR.
- Suggested follow-up, not claimed: diagnose why the 02:08 scheduler tick wrote only 3 rows (fleet + vyralx/intelx 0.0/none) while the 03:08 and 04:08 ticks wrote full 11-row batches; and identify the writer of the 8 as_of-02:00:00 filler rows.
