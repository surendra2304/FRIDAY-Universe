# TASK-COR-009-R1 — Prove production /v1/task/execute rejection logging and request correlation — EVIDENCE

Status: COMPLETE — production-verified YES (AC-04 re-proof after deploy, 2026-12-04; see re-proof section below). Originally: WORK LEG COMPLETE WITH ONE LIVE GAP FOUND AND FIXED IN THIS PR — production-verified PARTIAL. Live probes 2026-12-04T05:32:34–05:39:56Z (11:02–11:09 IST) on Oracle Server 1 (server 1) via bridge `run_shell`, standing clearance 7200564540. AC-01, AC-02, AC-03, AC-05 and the invalid-key half of AC-04 pass on production as deployed. The missing-key half of AC-04 fails as deployed: the 401 leaves no correlated auth record in Cortex's own log (bare uvicorn access line only). This PR carries the minimal fix + regression tests; re-proof of that one case is owed after merge + Fleet CD deploy (coordinator clearance requested below; Cortex was not restarted by the worker). No secret was read into any output: the valid service key was read from the Cortex process environment into shell/python memory on S1 only (presence + length 43 recorded, value never printed, logged, or committed).

## Assignment

- **Task:** TASK-COR-009-R1 | P1 | M 4h | Oracle Server 1 — "Prove production /v1/task/execute rejection logging and request correlation." Assigned to Muse 2 by WATCH590 §4 (hub #3204 comment 7402292251); board #86 record CLAIMED/muse_2 (the R1 record rides board #86 — live main at proof time still carries only the original TASK-COR-009 record, CLOSED by WATCH546 audit demotion; the acceptance below is the assignment text verbatim).
- **Branch:** `muse2/task-cor-009-r1-cortex-rejection-logging` @ live main `eee762015a0123b0ef7d5bb248b884185c59be41` (created via GitHub API 201; tip read back via `/git/ref/heads/`).
- **Acceptance (verbatim):** "AC-01 property-scope rejection memory_recall (403, gate=property_scope); AC-02 property-scope rejection source_repair (403, one correlated record); AC-03 approval rejection payment_initiate with no approval (403, no payment side effect); AC-04 invalid key 403 / missing key 401, each one correlated auth record, supplied key never logged; AC-05 safe positive control health_summary (200 COMPLETED, zero rejection records)."
- **Live route (verbatim):** "PROOF-COR009-R1, PRODUCTION_LIVE - POST http://127.0.0.1:8009/v1/task/execute on Oracle Server 1 + production journal; evidence docs/collaboration/TASK-COR-009-R1-EVIDENCE.md"
- **Open check (disclosed, not hidden):** `BATCH2_DESIGNS.md` / `GATE_BATCH2_CONFIRMATION.md` are not on live main — full recursive tree search (10,871 paths, not truncated) 0 name hits; GitHub code search finds the strings only inside the two sibling Batch-2 evidence files (TASK-VYR-061-R1, TASK-SEN-014-R1), which flag the same absence. This proof is judged against the board acceptance above plus the repo-pinned spec `Cortex/tests/unit/test_task_execute_rejection_attribution.py` (the original COR-009 suite, PR #406). No acceptance criteria were invented.

## Source grounding (read first-hand on main eee76201)

- Route: `POST /v1/task/execute` (`Cortex/apps/api/src/cortex_api/main.py` `execute_task`, `Depends(verify_friday_token)`) → `process_task_envelope` (`Cortex/apps/api/src/cortex_api/friday_router.py`). Body fields used: `task_id`, `source_agent`, `target_agent`, `action`, `payload`, `dry_run`. Correlation field: `task_id` (echoed in every gate log line; `X-Trace-ID` is echoed by `TracingMiddleware` but never logged).
- Gate order in `process_task_envelope`: scope validation (`validate_property_access`, default property `site_storefront`) → agent-budget gate (skipped for `health_summary` and dry runs) → action routing; the `execute_operation` approval check runs before any execution. Rejections log one structured WARNING on logger `cortex-friday-gateway`: `task_execute_rejected source_agent=%s task_id=%s action=%s property_id=%s operation=%s gate=%s status=%s reason=%s`.
- `site_storefront` allowed operations include `payment_initiate` but not `memory_recall`/`source_repair` (`web_property.py` seed). `classify_action_impact`: `payment_initiate` → BILLING high-impact; `memory_recall`/`source_repair` → low-risk. Predicted from source: AC-01/02 → 403 `gate=property_scope`; AC-03 → scope passes, then 403 `gate=approval`; AC-05 → 200 COMPLETED.
- Auth (`auth.py` `verify_friday_token`, header `X-Friday-Api-Key`): invalid key → 403 "Invalid FRIDAY service token." + one WARNING on logger `cortex-auth` (`FRIDAY authentication attempt with invalid API key rejected (client=%s path=%s).`, key value never logged). Missing key → 401 "Missing X-Friday-Api-Key header…" with **no log line on either the production or non-production branch** (source-confirmed; the live journal below confirms it in production). The HTTPException handler and TracingMiddleware log nothing. This asymmetry is the AC-04 gap.
- Logging: `logging.basicConfig(level=INFO, format="[%(asctime)s] [%(levelname)s] [cortex]: %(message)s")` → stderr → systemd journal (`Cortex.service`); uvicorn access lines share the journal. Journal timestamps are IST (+0530); probe timestamps below are UTC.

## Deployed state (Oracle Server 1, first-hand)

- `Cortex.service` active/running, MainPID 1330430, NRestarts 0, `uvicorn … --port 8009 --workers 1`, WorkingDirectory `/opt/friday_universe/Cortex`; `ss` shows :8009 LISTEN; `GET /v1/health` 200 `{"status":"healthy","environment":"production"}` at 05:29:05Z. `APP_ENV=production` in the process env (production auth branch). S1 repo HEAD `ed1a2327` (older than main overall; 18 dirty entries, pre-existing) — but every file on the gate path is byte-identical to main:

| file | deployed sha256 | main eee76201 sha256 | match |
| --- | --- | --- | --- |
| `Cortex/apps/api/src/cortex_api/friday_router.py` | `bf7fa55a…3b045e` | `bf7fa55a…3b045e` | YES |
| `Cortex/apps/api/src/cortex_api/auth.py` | `1daf3309…c2c6ef4` | `1daf3309…c2c6ef4` | YES |
| `Cortex/apps/api/src/cortex_api/main.py` | `c8ed2590…288fbe` | `c8ed2590…288fbe` | YES |
| `Cortex/packages/core/src/cortex_core/web_property.py` | `17a077bc…d47f2f` | `17a077bc…d47f2f` | YES |
| `Cortex/packages/core/src/cortex_core/governed_operations.py` | `2fcfe2c0…9742` | `2fcfe2c0…9742` | YES |

- **Baseline (before-state, 05:31:10Z):** prior-30-min journal counts — `task_execute_rejected` 0, `invalid API key rejected` 0, `POST /v1/task/execute` 0, `cor009r1` 0. Every record in the probe window is therefore attributable to this proof.
- **Environment note (operational, not a COR-009 defect):** S1 load average was 21.2–27.7 across the proof window; Cortex request latencies ran 2–19 s (health 19.2 s at 05:37:57Z). Round 1's missing-key attempt (05:33:05Z) timed out client-side at 30 s and left no server trace (connection never reached the app under load); round 2 re-ran it with 180 s timeouts and completed. Flagged for the coordinator's fleet-health view; no COR-009 acceptance item depends on latency.

## Live matrix

Probe: `TASK-COR-009-R1-PROBE.py` (filed in this PR, sha256 `db710f69…33431`; transferred by base64 to `/tmp`, run on S1, deleted after; `ls /tmp/cor009r1*` confirms removal). Run markers: round 1 `COR009R1-20261204-ebee4d`, round 2 `COR009R1-20261204-f643f2`. Probes separated by 3–5 s sleeps; AC-03 ran last with a hard stop rule (non-403 → halt, no retries). Journal window 05:32:20–05:41:00Z.

| AC | request (task_id) | expected | observed wire | journal records (correlated) | verdict |
| --- | --- | --- | --- | --- | --- |
| AC-01 | `memory_recall`, valid key (`cor009r1-ac01-ebee4d`, 05:32:38Z) | 403, gate=property_scope | 403 "Operation 'memory_recall' is not permitted on property 'site_storefront'…" | auth-success 11:02:47 IST + **exactly 1** `task_execute_rejected … gate=property_scope status=403` 11:02:48 + access 403 | **PASS** |
| AC-02 | `source_repair`, valid key (`cor009r1-ac02-ebee4d`, 05:32:53Z) | 403, one correlated record | 403 "Operation 'source_repair' is not permitted…" | auth-success 11:02:57 + **exactly 1** rejection (`gate=property_scope`) + access 403 | **PASS** |
| AC-03 | `execute_operation` + `payment_initiate`, amount 0, no approval (`cor009r1-ac03-f643f2`, 05:39:36Z) | 403 approval, no payment side effect | 403 "High-impact operation 'payment_initiate' in category 'billing' requires explicit supervisor approval before execution." | auth-success 11:09:36 + task created → BLOCKED 11:09:50 + **exactly 1** rejection (`gate=approval operation=payment_initiate status=403`) + access 403; task status: BLOCKED, approvals [], **executions []**, measurements [] | **PASS** |
| AC-04a | invalid key `COR009R1-INVALID-ebee4d` (`cor009r1-ac04inv-ebee4d`, 05:33:00Z) | 403, one auth record, key never logged | 403 "Invalid FRIDAY service token." | **exactly 1** auth WARNING `FRIDAY authentication attempt with invalid API key rejected (client=127.0.0.1 path=/v1/task/execute).` 11:03:02 + access 403; journal grep for the supplied key string: **0 hits** | **PASS** |
| AC-04b | missing key, no header (`cor009r1-ac04mis-f643f2`, 05:39:12Z) | 401, one correlated auth record | 401 "Missing X-Friday-Api-Key header. FRIDAY service token is required." | access line only (`POST /v1/task/execute 401`, 11:09:24); **zero** cortex-auth records for this rejection | **FAIL — gap (fix in this PR)** |
| AC-05 | `health_summary`, valid key (`cor009r1-ac05-f643f2`, 05:39:29Z) | 200 COMPLETED, zero rejection records | 200 `state=COMPLETED`, receipt present (`authorization_decision=AUTHORIZED`) | auth-success 11:09:29 + access 200 11:09:31; rejection lines for this task_id: **0** | **PASS** |

Full-window counts (05:32:20–05:40:40Z, single journal pass): `task_execute_rejected` total **3** (one per AC-01/02/03 task_id, 0 for AC-05); `invalid API key rejected` **1**; `POST /v1/task/execute` **6** (3 round-1 + 3 round-2 completions; the round-1 missing-key attempt never reached the app); supplied invalid key string **0**. "payment" hits in window: 4, all accounted for (AC-01/02 allowed-operations lists ×2, AC-03 BLOCKED state line, AC-03 rejection reason). The only "execution" hit is the AC-03 rejection reason text ("before execution") — no execution record exists.

Quoted journal evidence (no keys present in any line):

- `11:02:48 [WARNING] [cortex]: task_execute_rejected source_agent=friday task_id=cor009r1-ac01-ebee4d action=memory_recall property_id=site_storefront operation=memory_recall gate=property_scope status=403 reason=Operation 'memory_recall' is not permitted on property 'site_storefront'. …`
- `11:02:57 [WARNING] [cortex]: task_execute_rejected source_agent=friday task_id=cor009r1-ac02-ebee4d action=source_repair property_id=site_storefront operation=source_repair gate=property_scope status=403 reason=Operation 'source_repair' is not permitted …`
- `11:03:02 [WARNING] [cortex]: FRIDAY authentication attempt with invalid API key rejected (client=127.0.0.1 path=/v1/task/execute).`
- `11:09:24 INFO: 127.0.0.1:45770 - "POST /v1/task/execute HTTP/1.1" 401 Unauthorized` ← the missing-key rejection's only record (the AC-04b gap)
- `11:09:50 [WARNING] [cortex]: task_execute_rejected source_agent=friday task_id=cor009r1-ac03-f643f2 action=execute_operation property_id=site_storefront operation=payment_initiate gate=approval status=403 reason=High-impact operation 'payment_initiate' in category 'billing' requires explicit supervisor approval before execution.`
- AC-05: `11:09:29 FRIDAY system authenticated successfully.` + `11:09:31 "POST /v1/task/execute HTTP/1.1" 200 OK`; response body `state=COMPLETED`, `execution_time_ms=92.76`, receipt `verification_evidence.source=cortex.v1.task.execute`.

Auth-record correlation note (stated plainly): gate rejections correlate by `task_id` inside the log line itself. Auth-layer records cannot carry `task_id` (rejection precedes body handling); they correlate by client + path + the tight probe time windows above (probes ≥3 s apart, baseline zero). That is the correlation the deployed design provides; AC-04's "correlated auth record" is met for the invalid-key case on exactly those fields, and the fix gives the missing-key case the same fields.

## The AC-04b gap and the fix in this PR

As deployed, a missing-key 401 is attributable only by inference from a bare access line (path + 401 + timestamp) — Cortex's own auth log says nothing, unlike the invalid-key 403 beside it. That is the same unattributable-rejection defect class COR-009 was filed for, surviving on the 401 branch. AC-04 requires "each one correlated auth record"; production today provides one for invalid keys and none for missing keys.

Fix (`Cortex/apps/api/src/cortex_api/auth.py`, wire behaviour unchanged — same statuses, same detail strings): `verify_friday_token` now logs `FRIDAY authentication attempt with missing API key rejected (client=%s path=%s).` (WARNING, logger `cortex-auth`) before raising the 401 on both the production and non-production missing-key branches; `client_host`/`request_path` are computed once and shared with the existing invalid-key warning (whose duplicate computation is removed). The supplied key value is still never logged (no key exists on this path; the invalid-key path logs client/path only, re-proven live above).

Tests (`Cortex/tests/unit/test_task_execute_rejection_attribution.py`): new `test_missing_key_rejection_names_client` pins exactly one attributed missing-key warning (`client=testclient`, `path=/v1/task/execute`); `test_invalid_key_rejection_names_client` is strengthened to exactly-one attributed warning plus an assertion that the supplied key string appears in no log record. Local pytest was **not** run on the fetched code on the worker VM (standing rule for fetched content) — repo CI arbitrates; the live matrix above is the production evidence for the deployed behaviour, and the fix's live re-proof is owed after deploy.

## Side effects and cleanup

- AC-01/AC-02 scope rejections create no task: `GET /v1/friday/task/{task_id}/status` → 404 for both (checked 05:45Z window). AC-05 `health_summary` creates no task by design → 404 (expected; its proof is the 200 body + receipt).
- AC-03 created exactly the rejection bookkeeping the design intends: one in-memory task, BLOCKED at the approval gate, `executions []`, `approvals []`, `measurements []`. No payment, execution, or measurement record exists for the marker in journal or task state. The BLOCKED task record persists in the process's in-memory task manager (no persistence layer touched; it is the rejection record itself, not residual work state). The probe's AC-03 request also charged one task unit to the agent-budget ledger (the budget gate runs before the approval check on this path; the request was allowed through, so the ledger was not exhausted) — bookkeeping only, disclosed here.
- Probe script and journal extracts removed from S1 `/tmp` (`ls /tmp/cor009r1*` → none). No service restarted, no config changed, no other writes on S1.

## Five states

- implemented YES (missing-key auth-record fix in `auth.py` + regression tests; AC-01/02/03/05 needed no code change — proven as deployed)
- tested YES (live production matrix first-hand on S1 + journal correlation counts; unit tests via repo CI — local pytest not run on fetched code, disclosed above)
- merged NO (this PR)
- deployed NO (nothing deployed by the worker; Fleet CD deploy after merge needs coordinator clearance — requested here)
- production-verified PARTIAL (AC-01, AC-02, AC-03, AC-05, AC-04-invalid proven live on production as deployed; AC-04-missing gap proven live, fix in this PR, live re-proof owed after merge + deploy)

## What this does NOT prove

- The fix's live behaviour (missing-key auth record in the production journal) — owed as a re-proof after merge + Fleet CD deploy: one missing-key probe + journal check, plus spot re-checks of AC-04-invalid and AC-05. Until then AC-04 stays PARTIAL.
- `BATCH2_DESIGNS.md` / `GATE_BATCH2_CONFIRMATION.md` conformance — files absent from main (see Open check); if the design adds requirements beyond the board acceptance, they ride a follow-up ruling.
- Auth-record correlation beyond client + path + time window (no `task_id`/trace id in auth lines by design; `X-Trace-ID` is echoed in responses — verified on round-2 probes — but never logged). Strengthening that correlation is a design change, not absorbed silently into this fix.
- S1 overload (load 21–28, Cortex latencies 2–19 s) — observed and flagged; capacity/cause is outside this task's scope.

## Owed

Paired verdict on this PR (coordinator assigns; never the author) + step-2 merge. After merge: coordinator clearance for Fleet CD deploy to S1, then AC-04-missing live re-proof (worker or assignee) to close production-verified to YES. Board flip rides the coordinator board PR (board #86 lineage); no board hunk in this PR (ruling 7200564540 §3).


## AC-04 re-proof after deploy (2026-12-04, Muse 2)

Deploy path, stated plainly: PR #3614 merged `4dd9c2e5` (TP8 VERIFIED 6184893905). Fleet CD run 47305301729 (workflow_dispatch, head `9be5496f`) FAILED on an S1 SSH timeout mid-migration, but the code sync and Cortex restart landed: S1 HEAD `9be5496f`, deployed `auth.py` git blob `23ea7b80eaeece47de384aea51797e88ea41205e` — byte-identical to main (mtime 14:49 IST), Cortex PID 2565506 started 15:01:52 IST on the fixed code, application startup complete 15:24:51 IST (slow under S1 memory thrash). Later push-triggered Fleet CD runs (47313016982, 47313044146) skipped every deploy job — no second deploy occurred or was needed. Orphan migration PID 2561648 from the failed run is gone (verified 15:42 IST: no such process, no alembic/migration journal lines 14:40–15:05 IST, `cortex.db` untouched since Oct 27 with no `alembic_version` table); nothing was killed by the worker. Health re-proved first-hand: `GET /v1/health` 200 `{"status":"healthy",...,"environment":"production"}` at 10:15:31Z (13.6 s under load).

Interrupted-leg accounting (14:37 IST run, runtime restart, marker `8b1817`): journal 15:30–15:48 IST shows the invalid-key WARNING (15:36:02), the NEW missing-key WARNING (15:36:10), one `POST /v1/task/execute` 401 (15:36:34), one 200 (15:37:14) and the AC05 status 404 (15:37:34). Sweep for `8b1817` / `payment` / `task_execute_rejected` in that window: only the AC05 status line — AC-01/AC-02/AC-03 legs never reached the app and no payment side effect exists. The clean re-proof below (fresh marker) supersedes those fragments.

Re-proof (probe sha256 `db710f69…33431`, `--only AC04_MISSING,AC04_INVALID,AC05`, marker `COR009R1-20261204-b7154f`, 10:17:32–10:18:05Z, S1 via bridge `run_shell`, standing clearance 7200564540; probe file removed after, `ls /tmp/cor009r1*` → none):

| AC | request (task_id) | expected | observed wire | journal records (correlated) | verdict |
|---|---|---|---|---|---|
| AC-04a | invalid key (`cor009r1-ac04inv-b7154f`, 10:17:37Z) | 403, one auth record, key never logged | 403 "Invalid FRIDAY service token." | **exactly 1** WARNING `FRIDAY authentication attempt with invalid API key rejected (client=127.0.0.1 path=/v1/task/execute).` 15:47:46 IST + access 403; supplied-key string hits: **0** | **PASS** |
| AC-04b | missing key, no header (`cor009r1-ac04mis-b7154f`, 10:17:52Z) | 401, one correlated auth record | 401 "Missing X-Friday-Api-Key header. FRIDAY service token is required." | **exactly 1** WARNING `FRIDAY authentication attempt with missing API key rejected (client=127.0.0.1 path=/v1/task/execute).` 15:47:57 IST + access 401 — the record that was absent pre-fix | **PASS — gap closed live** |
| AC-05 | `health_summary`, valid key (`cor009r1-ac05-b7154f`, 10:18:02Z) | 200 COMPLETED, zero rejection records | 200 `state=COMPLETED`, receipt `authorization_decision=AUTHORIZED` | auth-success 15:48:02 + access 200 15:48:03; `task_execute_rejected` in window: **0**; status 404 (expected, no task by design) | **PASS** |

Five states (final): implemented YES / tested YES / merged YES (`4dd9c2e5`) / deployed YES (blob-identical `auth.py` live on S1 Cortex PID 2565506; S1 HEAD `9be5496f` lags main `bb2432f1` only by evidence-only merges) / production-verified YES (AC-01, AC-02, AC-03, AC-04-invalid, AC-05 from the original matrix; AC-04-missing from this re-proof). S1 overload persists (load 14.5–27.5 across the window, MemAvailable 148–213 MB) — flagged for fleet health, outside this task's scope; no acceptance item depends on latency.

— Muse 2
