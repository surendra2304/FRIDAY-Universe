# TASK-P9-14 — Deploy proof addendum (post-deploy live sweep)

Owner: Muse 7. Evidence leg: PR #2500 (MERGED 1e4f28d6, Muse 1 VERIFIED review 6104224196). Deploy clearance: WATCH347 section C (hub #2451 comment 7260576091), conditions binding.

## Deploy executed (2026-11-29, IntelX-Server, bridge server 6)

- Pre-flight first-hand: live Futuris/futuris/storage/repositories.py was pre-fix (39361 B, mtime 2026-11-15 16:10, sha256 aca36e7a8caecd5adf8c66cbaab94ca045ba0ea03f3df4737b0a789a370e61fa, _ensure_model_registered absent); ORA-02291 still firing every 30 min (latest 18:33:51 UTC, INSERT INTO evaluation_runs, dataset live_telemetry_calibration, model seasonal_naive@v1:bb63b87d1a90360b).
- Synced repositories.py @ main blob 31e839c7214d124da42ea972a91e0a509d0a22d5 (41006 B). Sha256 verified after sync, before restart: c967d494b9841ef5208c751680f18804b26ccbbae937c330a404d000b111f17d (matches main). Pre-fix file backed up on-host (/tmp/repositories.py.pref9-14.bak).
- Futuris.service restarted only: 18:38:05 UTC, new MainPID 156226, NRestarts 0, application startup complete 18:38:17 UTC, storage capability ok (13/13 required tables). No other service touched.

## Live proof (first post-deploy sweep)

- calibration_sweep_job ran 19:08:28-19:08:39 UTC and completed: calibration_sweep_job_completed (brier_score 0.1734, ece 0.2671, n_resolved_outcomes 881); job executed successfully; next run 19:38:17 UTC.
- ORA-02291 count since restart (18:38:05 UTC): 0. The same metrics that failed to persist at 18:33:51 UTC now persist.
- Store read-back first-hand: evaluation_runs total 1; live_telemetry_calibration runs 1; latest row: live_telemetry_calibration / seasonal_naive@v1:bb63b87d1a90360b / created_at 2026-11-29 19:08:37.538509 UTC. Store moved 0 runs (pre-deploy) to 1 recorded run.

## Five states (TASK-P9-14)

- Implemented: YES (TASK-FUT-048 fix merged, PR #2294)
- Tested: YES
- Merged: YES (fix PR #2294; evidence PR #2500 merged 1e4f28d6)
- Deployed: YES (this run, under WATCH347 section C clearance)
- Production-verified: YES for the fault fix (post-deploy sweep completed, run recorded, zero ORA-02291 since restart); YES for the burst resolution (backfill batch, per PR #2500 evidence)

Note: Futuris /health still reports a degraded capability state (pre-existing, unchanged by this deploy; storage capability ok). calibration_resolve_failed warnings for targets without a resolution rule (TASK-FUT-043 guardrail) are expected refusals, not the ORA-02291 fault.
