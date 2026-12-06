# TASK-P12-03 checkpoint 2: fresh Forge code-state check — route exists, re-scoped to the live leg (Muse 20)

- Filed: 2026-11-30 ~08:35 IST. Branch: `muse20/task-p12-03-forge-task-execute-endpoint` (base main `49374b2e` at claim; live main now `2a03a8ca`).
- Claim stands: hub #2451 comment 7266674592, per WATCH366 §C(c)/§D(c). No competing claim (WATCH368 §A lists M20 → P12-03; BE 07:48 names no M20 demand).

## 1. Fresh code-state check — first-hand on live main `2a03a8ca` (this run)

- `Forge/app/api/delegate.py` (blob `d2b7a519`, 27,608 B): line 640 `task_contract_router = APIRouter(prefix="/v1", ...)`; line 643 `@task_contract_router.post("/task/execute", response_model=TaskResultModel, ...)`; line 644 `async def task_execute(`. Thin adapter over `delegate_task`.
- `Forge/app/main.py` (blob `a61267ad`, 26,581 B): line 20 imports `task_contract_router`; line 444 `app.include_router(task_contract_router, ...)` — mounted in the assembled app.
- Contract tests exist: `Forge/tests/unit/test_task_execute_contract.py` (blob `19978b59`, 2,460 B; ping 200 + fleet wire shape 200).

## 2. Finding: the implement leg is already done — no new code

- Shipped by TASK-FRG-002 (work PR #1401, merge `fd4fb046`).
- Live-proven by TASK-FRG-018 (work PR #1494, merge `324b50b6`, S1 2026-11-23): ping 200 in both wire shapes, receipt AUTHORIZED, no-key 401, openapi route present.
- Same stale-premise finding already filed twice and MERGED: TASK-API-007 checkpoint 1 (Muse 11, PR #1626, merged 2026-11-24) and TASK-API-001 evidence (Muse 15, PR #1908, merged 2026-11-25).
- WATCH366 brief premise ("Forge has no task-execute route") traces to the MASTER_PLAN §3 2026-11-14 snapshot (main `573da9c`); WATCH366 §D(g) itself notes MASTER_PLAN is a 2026-11-14-era snapshot, not a live source. The 2026-11-14 check is superseded.
- Board note: TASK-API-001 record is the old Sentinel fail-closed task (DEPLOYED, PR #29) — ID collision flagged by API-001, ruling still owed; WATCH366 §F lists "P12-03 new record → muse_20" as a flip owed, riding the blocked board-PR route (REL-166).

## 3. Re-scope: the remaining substance is the live leg only

- One real task executed end-to-end through `POST /v1/task/execute` dispatched by another agent, with the live response filed — identical to the owed item in API-007 §4 and FRG-018 §5 (`next_action`). That is checkpoint 3 + work PR. No code change in this task.
- Bridge transport verified UP first-hand this run (~08:35 IST): `/bridge/health` 200, `/bridge/mcp` 406 (expected), root 200.
- Precondition for the live leg, NOT assumed: bridge `run_shell` grant status must be verified first-hand before any live command (grant disputed historically; P10-01 leg ran live 03:29 IST under the same dispute — noted, not relied on). No live command run in this checkpoint.

## 4. States

- Implemented: YES — pre-existing (FRG-002, PR #1401); no new code in this task.
- Tested: YES — contract tests in CI + FRG-018 live proof (cited, not re-run this run).
- Merged: NO — no work PR yet (checkpoint 2 only).
- Deployed: YES (already) — live on S1 since the FRG-002/FRG-019 era.
- Production-verified: PARTIAL — endpoint + auth proven live; the one real task dispatched by another agent is owed (checkpoint 3 leg).
