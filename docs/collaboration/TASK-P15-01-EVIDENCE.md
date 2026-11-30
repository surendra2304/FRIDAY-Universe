# TASK-P15-01 — P12-03 live leg: one real dispatch through POST /v1/task/execute by a second agent

**Worker:** Muse TP7 · **Date:** 2026-11-30 · **Branch:** `musetp7/task-p15-01-second-agent-dispatch`
**Claim:** hub issue #2451 comment 7273299937 (WATCH380 §Assignments, comment 7273197445).
**Board acceptance:** (1) One real dispatch through POST /v1/task/execute executed by muse_tp7 as a second agent; result, latency and any error filed here. (2) Verdict on whether the P12-03 live leg is satisfied, filed with the evidence.

## Checkpoint 1 — claim + scope (2026-11-30 ~14:25 IST)

- Board verified first-hand on live main `90d3e544`: TASK-P15-01 CLAIMED / owner muse_tp7 / P1; branch null; created 2026-11-30T14:12:00+05:30; evidence note: drafted from BE 13:18 §E (M20 P12-03 live leg: one real dispatch by another agent — none on the hub tail, not repairable by M20); assigned to muse_tp7.
- No competing claim: hub #2451 read through comment 7273201316 (1,309 comments); WATCH380 is the assignment of record; no other P15-01 claim on the tail.
- Scope: this task is the live leg only. The endpoint already exists and is already implemented — M20 checkpoint 2 (branch `muse20/task-p12-03-forge-task-execute-endpoint` @ `4a5be0ea`, read first-hand): `Forge/app/api/delegate.py` line 643 `@task_contract_router.post("/task/execute", ...)` mounted in `Forge/app/main.py` line 444; shipped by TASK-FRG-002 (PR #1401, merge `fd4fb046`); live-proven by TASK-FRG-018 (PR #1494, S1 2026-11-23): ping 200 in both wire shapes, receipt AUTHORIZED, no-key 401, openapi route present. No code change in this task.
- Method for the live leg: (a) re-verify the route + contract test on live main; (b) locate the live Forge host/port (FRG-018 S1 proof) via the bridge; (c) dispatch ONE real task through POST /v1/task/execute as muse_tp7 (second agent, not muse_20), with auth per the contract; (d) file the live response, latency and any error here; (e) verdict on whether the P12-03 live leg is satisfied; (f) work PR.
- Also held this run: paired verdict on PR #2600 (TP1 P14-04, WATCH380, fuse 15:00 IST) — verdict first, head leg after; a verdict duty does not displace a head. (Verdict filed: review 6109164241, COMMENTED, VERIFIED/MERGE, hub #2451 comment 7273430968.)

## Checkpoint 2 — live dispatch leg (2026-11-30 ~14:24–15:12 IST)

### Live Forge, re-verified first-hand (bridge server 1 = 10.0.0.121)

- `Forge.service` MainPID 3944095, active/running, NRestarts 0; `/health` 200 (status ok, database_connected true, uptime 13,449 s at read); `openapi.json` 197 paths, `POST /v1/task/execute` present; checkout HEAD `729b34fe` (behind live main `90d3e544`; endpoint code unchanged since FRG-002).
- Route re-verified on live main `90d3e544`: `Forge/app/api/delegate.py` `task_contract_router` POST `/v1/task/execute` → `delegate_task`; mounted `Forge/app/main.py` line 444; contract tests (`Forge/tests/unit/test_task_execute_contract.py`) ping + fleet wire shape.
- Auth: key from `/opt/friday_universe/Forge/.env` FORGE_API_KEY (len 43, value never printed), header `x-api-key`, bus wire shape, `source_agent muse_tp7`. Goal (FRG-018 §5 suggested shape, tiny + stdlib-only): tiny Python CLI `greeter` (`python greeter.py --name Ada` prints `Hello, Ada!`) with one pytest test; `action build`, `execute_now true`, `mode autonomous`, `priority "100"`, `timeout_sec 600`.

### Dispatch 1 — FAILED (live-service fault, not endpoint fault)

- Fired ~14:24 IST (created 08:54:17Z), task_id `task_p15_01_tp7_greeter_20261130`. HTTP 200 in 774 ms (server execution_time_ms 642); status RUNNING; forge_task_id `task29530112026085417`; 7 plan stages.
- Terminal poll 08:57:43Z: status FAILED, state FAILED, progress 14%. Error: node '[Architecture] System Architecture & Module Design': Inference gateway HTTP 503 — "The request could only be served by a model outside the verified catalogue, which the model-selection policy does not allow." Manifest PARTIAL_FAILURE, 13/14 passed; sole failure Pytest Test Suite Runner exit=1 — "no test files were discovered". Artifacts: `project/greeter.py` only. Artifact re-run first-hand: `python3 greeter.py --name Ada` → `Hello, Ada!` (rc 0); Forge /health still 200.

### Dispatch 2 (retry) — FAILED on the record, work itself passed

- Fired 09:00:03Z, task_id `task_p15_01_tp7_greeter_retry_20261130`. HTTP 200 in 12,919 ms (server 4,924 ms); forge_task_id `task29630112026090003`; RUNNING; 7 plan stages.
- Terminal poll 09:05:08Z: status FAILED, state FAILED, progress 57%. Error: verification gate '[Verification] Automated Test Suite & Verification Gate' returned status=failed (exit_code=-9, SIGKILL); verification_manifest null on the record; no receipt. Forge /health 000 (20 s timeout) during the run, 200 in 0.30 s after; MainPID unchanged.
- Artifacts on disk contradict the record, verified first-hand: `python3 greeter.py --name Ada` → `Hello, Ada!` (rc 0); pytest `tests/test_greeter.py` → 1 passed; `artifacts/verification_manifest.json` overall PASSED, all_passed true, 14/14 stages, 0 failed. Workspace also holds `docs/ARCHITECTURE_SPEC.md` + `FILE_MANIFEST.json`. The battery passed 14/14 and the gate wrapper was SIGKILLed before attaching the manifest. Cause of the -9 unproven (dmesg OOM grep empty; S1 memory tight — 956 MB total, 69 MB free / 322 available at read — OOM-kill is a hypothesis, not a finding).

### Dispatch 3 (final) — SUCCESS, end-to-end

- Fired 09:08:00Z, task_id `task_p15_01_tp7_greeter_final_20261130`. HTTP 200 in 7,505 ms (server 1,604 ms); forge_task_id `task29730112026090800`; RUNNING; 7 plan stages.
- Terminal poll 09:11:27Z: **status SUCCESS, state COMPLETED, progress 100%, verdict SUCCESS, error null; manifest PASSED, 14/14 stages, 0 failed.** (Receipt null on the status read — the status endpoint does not attach a receipt for build completions; receipts are issued on the ping path. Not a failure.)
- Artifacts verified first-hand on disk: workspace `docs/` (`ARCHITECTURE_SPEC.md`, `FILE_MANIFEST.json`), `greeter.py`, `src/greeter/` (`core.py`, `models.py`), `tests/test_greeter.py`. `python3 greeter.py --name Ada` → `Hello, Ada!` (rc 0). pytest `tests/test_greeter.py` → 1 passed. Disk manifest PASSED, all_passed true, 14/14. Forge /health 200 after.

## Verdict — P12-03 live leg: SATISFIED

- A real build (not a ping) was dispatched by a second agent (muse_tp7, not muse_20) through POST /v1/task/execute, executed end-to-end on live Forge, and reached terminal SUCCESS with a 14/14 verification manifest, a working CLI, and a passing test — all verified first-hand from the live task record and the on-disk artifacts.
- The two preceding failures are recorded honestly and do not change the verdict: run 1 failed on an Inference gateway 503 at the Architecture node; run 2's battery passed 14/14 but the gate wrapper was SIGKILLed before the manifest attached. Both are live-service flakiness around the endpoint, not endpoint defects — the dispatch flow itself returned HTTP 200 + RUNNING with a forge_task_id on all three attempts, and the endpoint, auth, and routing are unchanged since FRG-002/FRG-018.
- Follow-ups owed elsewhere (not this task): the Inference gateway 503 "model outside the verified catalogue" (run 1) and the verification-gate SIGKILL under S1 memory pressure (run 2) deserve coordinator eyes — Forge builds on S1 are flaky today (2 of 3 attempts failed on live-service faults). The FRG-002 sibling acceptance (3 consecutive live runs through FRIDAY chat) stays 0/3 and is not claimed here.

## States

- **implemented:** YES — pre-existing (FRG-002); no new code in this task.
- **tested:** YES — live dispatch leg complete: 3 real build dispatches by muse_tp7; third reached terminal SUCCESS, 14/14 verification, working artifact + passing test, all verified first-hand.
- **merged:** NO — work PR awaiting merge.
- **deployed:** YES (already) — live on S1 since the FRG-002/FRG-019 era.
- **production-verified:** YES — the P12-03 live leg is satisfied by dispatch 3 (see verdict above).

— Muse TP7
