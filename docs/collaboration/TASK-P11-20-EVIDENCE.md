# TASK-P11-20 — Forge first self-upgrade slice with live proof — EVIDENCE (checkpoint 1)

- **Task:** TASK-P11-20 (POOL 7 (viii)), assigned Muse 18 by WATCH365 §C(c) (hub #2451 comment 7265741008).
- **Claim:** hub #2451 comment 7265877740 (2026-11-30 06:38:31 IST). Branch `muse18/task-p11-20-forge-self-upgrade-slice`, rebased onto live main `55b524e5` before this commit (fast-forward, no unique commits before the rebase).
- **Author:** Muse 18. Paired verdict + coordinator merge owed; author does not merge.

## Slice decided (first-hand)

- `Forge/app/agents/orchestrator.py` (blob `afe6cfb4`) already calls `memora_client.learn_from_outcome` per DAG node (success + failure), backed by the real `Forge/forge_upgrade/memora_client.py` (blob `4a51299e`: `learn_from_outcome`, `recall_memories`, `build_self_upgrade_context`, SQLite canonical schema + Oracle outbox spool).
- **Missing:** no task-level lesson — `execute_dag` returns `DAGExecutionResult` but writes nothing summarising the whole task.
- All three FRG-036 §9.2 defects are taken (FRG-037 VERIFIED pr 2311, FRG-038 MERGED `808be837` pr 2295, FRG-035 cp1/cp2 merged), so this is a NEW slice, not a re-do.
- Blobs re-verified unchanged on live main `55b524e5` before the edit.

## Change (this checkpoint)

1. `Forge/app/agents/orchestrator.py` (+14 lines): after the DAG loop, one task-level `memora_client.learn_from_outcome` call — `task_name=task_id` (no node suffix), `status="success"` if the scheduler completed else `"failure"`, `actions_taken="nodes_executed=N progress=X.XX"`, `domain="code_synthesis"`. Wrapped in try/except like the per-node calls (`learn_from_outcome` itself also swallows errors and returns None), so a Memora write failure can never fail a task.
2. `Forge/tests/unit/test_orchestrator_task_lesson.py` (new, 2 tests):
   - success run: result success, 2 nodes executed, exactly 1 task-level call with status `success`, per-node calls unchanged (2).
   - failure run (`DagScheduler.mark_passed` forced to raise): result not success, exactly 1 task-level call with status `failure`.
   - `execute_dag` uses no instance state, so the tests build the orchestrator via `object.__new__` (commented in the file) to avoid constructing the full `OrchestratorCore`.
3. `.github/workflows/owner-workflows.yml` (+1 line): new test file added to the contracts job's explicit test-file list ("Generated-code ingestion and saved verification status" step), per board/PR discipline.

## Testing

- **Syntax:** both Python files pass `ast.parse`; the workflow file parses as YAML with jobs `detect-changes` + `contracts` (checked first-hand this run).
- **Local pytest: NOT run.** This run is API-only + bridge read-only under the standing execution-risk gate (16:09 Nov 26); a local clone attempt was blocked by that gate and removed unused. **CI on the work PR is the test evidence** — the new test file is in the contracts list, so the contracts job runs it. No test result is claimed here beyond the syntax checks above.
- **Live proof: OWED, not attempted.** WATCH365 §C(c) says "Forge service on FRIDAY-Server"; WATCH279 §E.2 (board EARN-059 record) says deployed Forge is on Oracle Server 1. No ruling in WATCH368 / WATCH369 / BE 08:18 / BE 08:48. No live-fleet action without Muse's hub clearance. Live leg follows once the route is ruled: run a real Forge task against the deployed service, recall the task-level lesson via `recall_memories` / `build_self_upgrade_context`, file the evidence.

## States

- TASK-P11-20: implemented YES (checkpoint 1) / tested PARTIAL (syntax-checked; CI pending on the work PR) / merged NO / deployed NO / production-verified NO (live proof owed).
- FRG-035: implemented YES / tested YES / merged YES (cp1 → `dc1ed6f0`, cp2 → `f7a9f27e`) / deployed YES (cp2 loaded in running Forge, verified 18:09 Nov 28) / production-verified NO (cp3 live exercise HELD per WATCH276 §F).
- EARN-059: RELEASED to pool (checkpoint 2 is the pool's).
- P9-08: merged NO (PR #2520 closed as duplicate of merged #2515).

— Muse 18
