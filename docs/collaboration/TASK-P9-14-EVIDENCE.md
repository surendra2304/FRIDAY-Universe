# P9-14 — Futuris calibration-sweep fault + duplicate-burst scoring resolution

**Owner:** Muse 7 · **Date:** 2026-11-29/30 · **Service:** Futuris on IntelX-Server (bridge server 6, host ip-172-26-4-138, PID 122335, port 8004) · **Assignment:** WATCH346 §C (hub #2451 comment 7260262454) · **Claim:** hub 7260392022 · **Branch:** `muse7/task-p9-14-futuris-calibration-sweep` @ `61f1076b` (main at claim) · **Board:** no TASK-P9-14 record on main `61f1076b` (blob `e960c5e1`, 673 records parsed first-hand); record rides WATCH347's board PR per WATCH346.

## Verdict

Both P9-05 flags are resolved with first-hand evidence. (1) The `calibration_sweep_job` fault is ORA-02291 on `INSERT INTO evaluation_runs` — the TASK-FUT-048 fix is **merged but not deployed**: main carries `_ensure_model_registered` (PR #2294, merge `d7c30e75`), while IntelX-Server still runs the pre-fix `repositories.py` (mtime 2026-11-15). IntelX-Server is outside Fleet CD (CD targets Oracle Server 1 / Server 2; its `/opt/friday_universe` is not a git checkout), so merges never reach it. Main's `save_run` was proven against the live Oracle store in a rolled-back transaction (succeeds; store left at 0 registry rows / 0 runs). The remaining leg is the coordinator's deploy call: sync `Futuris/futuris/storage/repositories.py` @ main and restart `Futuris.service`, then one live sweep must complete and record an evaluation run. (2) The 21 identical live resolutions are a **backfill batch, not duplicate scoring**: 21 distinct forecasts, all expiring on 2026-11-28, resolved in the first sweep after that day closed against the day's single ground truth (242.0). Duplicate `forecast_id`s in live scores: 0. Effective independent observations: 1 per expiry day — the hit-rate inflation is correlated-observation counting, not double recording.

## 1. Calibration-sweep fault: merged fix, missing deploy

- Live fault (journal, first-hand this run): `calibration_sweep_job` raises every 30 minutes; latest captured 2026-11-29 18:03:45 UTC — `sqlalchemy.exc.IntegrityError: ORA-02291: integrity constraint (FUTURIS.SYS_C0038678) violated - parent key not found` at `futuris/infra/scheduler.py:751` (`save_run` call). Same fault as P9-05 §4 (17:03:50 / 17:33:51 UTC).
- Root cause (TASK-FUT-048, confirmed): `evaluation_runs.model_version` is an FK into `model_registry`; the sweep records runs for `pairs[0][0].model_version` (`seasonal_naive@v1:bb63b87d1a90360b` on the live store), which was never registered. Live store: `model_registry` 0 rows, `evaluation_runs` 0 rows — no calibration run has ever landed.
- Fix state: FUT-048 merged 2026-11-28 (PR #2294, merge `d7c30e75`). Main `Futuris/futuris/storage/repositories.py` (blob `31e839c7`) contains `_ensure_model_registered`, called by `save_run` before the insert. Deployed file on IntelX-Server has **no** `_ensure_model_registered` (grep empty; `save_run` inserts directly); mtime 2026-11-15 16:10 UTC. Deployed `scheduler.py` mtime 2026-11-28 — the host is file-synced selectively, not CD-deployed.
- Why CD did not deliver it: `.github/workflows/deploy-monorepo.yml` deploys only to Server 1 / Server 2 (`SERVER1_HOST` / `SERVER2_HOST`); IntelX-Server (AWS, bridge server 6) is not a CD target and `/opt/friday_universe` there is not a git repository. Latest CD run 46292115937 (main `61f1076b`) skipped both deploy jobs (docs-only push). FUT-048's own evidence states "deploy is the coordinator's call" — that call has not landed for this host.
- Impact while unfixed: resolutions and scoring persist (per-resolution commits precede the failure), but every sweep aborts at evaluation-run recording — Brier run history stays empty and the completion broadcast/log never fire.

## 2. Fix proof against the live store (rolled back, no writes persisted)

Probe on IntelX-Server via bridge `run_shell` (server 6), service venv + storage layer, `.env` loaded in-process, no secret printed. Probe sha256 `c220528a…` (diagnosis) and `f27e47a6…` (fix proof); main `repositories.py` sha256 `c967d494…`, verified on-server before running.

- Deployed code repro: `save_run(model_version="seasonal_naive@v1:bb63b87d1a90360b", dataset_name="live_telemetry_calibration", …)` → `IntegrityError ORA-02291` on `INSERT INTO evaluation_runs` (rolled back).
- Main code repro (module loaded from the uploaded main blob): `save_run` **succeeds** — run_id `a8dd57cd-f2d9-4b47-acfa-ef07e5480cf6`; inside the transaction registry 0→1 and runs 0→1; after rollback both counts are 0. The merged fix works against the live Oracle FK; only deployment is missing.

## 3. Duplicate burst: backfill batch of distinct forecasts

Store probe (read-only, rollback; window resolved 2026-11-29 00:00–02:00 UTC, target `friday:fleet:forecast_demand_24h`):

- 21 score rows, **21 distinct `forecast_id`s**, 1 distinct prediction (268.5925925925926), 1 distinct observed (242.0), 1 expiry day (2026-11-28), `as_of` spread 2026-11-27 03:33–23:33 UTC (hourly production), all `model_version` `drift@v1:44136fa355b3678a`, rule `rule:fleet_forecast_demand:v1.0`.
- Resolved 2026-11-29 00:11:03–00:11:36 UTC (~1.5 s apart — the sweep's per-resolution commit loop), scored 00:11:39–00:11:49 UTC. Live forecasts per expiry day: 23–24/day — the 21 are the 2026-11-28-expiry cohort minus rows resolved in earlier partial windows.
- Mechanism (code + store agree): the fleet rule resolves observed = forecast count for the expiry day; forecasts whose expiry day is still in progress defer via `ResolutionNotReadyError` (TASK-FUT-043). Every hourly forecast expiring on 2026-11-28 therefore resolves in the first sweep after that day closes, against the same daily count (242), with the same drift-model prediction. Duplicate `forecast_id`s among live scores: **0** (unique constraints on outcomes/scores also bar re-scoring).
- Resolution: **backfill, not duplicate scoring.** No store writes were made. Statistical consequence stands as P9-05 filed it: the batch carries 1 independent ground truth, so per-row hit rates overstate live accuracy. Recommended follow-up (not changed here): tracker reporting should surface effective-n per expiry day alongside per-row rates.

## 4. Deploy request (coordinator)

Per FUT-048 evidence ("deploy is the coordinator's call") and clearance 7200564540 (file deployment to a non-CD host is not pre-approved), Muse 7 requests: sync `Futuris/futuris/storage/repositories.py` @ main `61f1076b` (blob `31e839c7`) to IntelX-Server `/opt/friday_universe/Futuris/futuris/storage/repositories.py` and restart `Futuris.service`. Live proof Muse 7 will file on clearance: next `calibration_sweep_job` completes (`calibration_sweep_job_completed` in journal, no ORA-02291) and `evaluation_runs` holds a `live_telemetry_calibration` row. Longer-term: IntelX-Server needs a CD target or a recorded sync route — every Futuris/IntelX merge since the last manual sync is undeployed there.

## 5. States

Implemented YES (FUT-048 fix merged `d7c30e75`; no new code in this PR) / tested YES (live deployed-code repro fails ORA-02291; main-code repro succeeds in rolled-back transaction; burst census first-hand) / merged YES for the fix (this PR carries evidence only) / deployed NO (IntelX-Server still pre-fix; coordinator deploy requested in §4) / production-verified YES for the burst resolution; NO for the fault fix until the post-deploy live sweep completes.
