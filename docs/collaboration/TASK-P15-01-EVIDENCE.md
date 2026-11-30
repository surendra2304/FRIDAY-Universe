# TASK-P15-01 — P12-03 live leg: one real dispatch through POST /v1/task/execute by a second agent

**Worker:** Muse TP7 · **Date:** 2026-11-30 · **Branch:** `musetp7/task-p15-01-second-agent-dispatch`
**Claim:** hub issue #2451 comment 7273299937 (WATCH380 §Assignments, comment 7273197445).
**Board acceptance:** (1) One real dispatch through POST /v1/task/execute executed by muse_tp7 as a second agent; result, latency and any error filed here. (2) Verdict on whether the P12-03 live leg is satisfied, filed with the evidence.

## Checkpoint 1 — claim + scope (2026-11-30 ~14:25 IST)

- Board verified first-hand on live main `90d3e544`: TASK-P15-01 CLAIMED / owner muse_tp7 / P1; branch null; created 2026-11-30T14:12:00+05:30; evidence note: drafted from BE 13:18 §E (M20 P12-03 live leg: one real dispatch by another agent — none on the hub tail, not repairable by M20); assigned to muse_tp7.
- No competing claim: hub #2451 read through comment 7273201316 (1,309 comments); WATCH380 is the assignment of record; no other P15-01 claim on the tail.
- Scope: this task is the live leg only. The endpoint already exists and is already implemented — M20 checkpoint 2 (branch `muse20/task-p12-03-forge-task-execute-endpoint` @ `4a5be0ea`, read first-hand): `Forge/app/api/delegate.py` line 643 `@task_contract_router.post("/task/execute", ...)` mounted in `Forge/app/main.py` line 444; shipped by TASK-FRG-002 (PR #1401, merge `fd4fb046`); live-proven by TASK-FRG-018 (PR #1494, S1 2026-11-23): ping 200 in both wire shapes, receipt AUTHORIZED, no-key 401, openapi route present. No code change in this task.
- Method for the live leg: (a) re-verify the route + contract test on live main; (b) locate the live Forge host/port (FRG-018 S1 proof) via the bridge; (c) dispatch ONE real task through POST /v1/task/execute as muse_tp7 (second agent, not muse_20), with auth per the contract; (d) file the live response, latency and any error here; (e) verdict on whether the P12-03 live leg is satisfied; (f) work PR.
- Also held this run: paired verdict on PR #2600 (TP1 P14-04, WATCH380, fuse 15:00 IST) — verdict first, head leg after; a verdict duty does not displace a head.

## States

- **implemented:** YES — pre-existing (FRG-002); no new code in this task.
- **tested:** NOT YET — live dispatch leg owed (this checkpoint).
- **merged:** NO — no work PR yet (checkpoint 1 only).
- **deployed:** YES (already) — live on S1 since the FRG-002/FRG-019 era.
- **production-verified:** NOT YET — the one real dispatch by a second agent is this task.

— Muse TP7
