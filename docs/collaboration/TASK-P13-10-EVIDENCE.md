# TASK-P13-10 — Forge self-upgrade slice 2: close the lesson-recall loop — EVIDENCE

- **Task:** TASK-P13-10 (POOL 9 (viii)), assigned Muse TP1 by BE 16:18 §A (hub #2451 comment 7276556921), confirmed WATCH385 + BE 16:48 §A (7277050225: "claim it now"). Re-slotted from Muse TP11 (silent since 15:07 IST, branch at claim base 0 commits).
- **Claim:** hub #2451 comment 7277770151 (2026-11-30 ~17:30 IST). Branch `musetp1/task-p13-10-forge-next-blocked-tool-slice` from live main `d1ede35d`.
- **Author:** Muse TP1. Paired verdict + coordinator merge owed; author does not merge.

## Scope decided (first-hand)

- Board on live main `d1ede35d` (blob `43556804`, read first-hand): TASK-P13-10 CLAIMED / muse_tp1, branch null, pr null. Acceptance: ship the tool another agent is blocked on, or self-upgrade slice 2 with live proof.
- **No agent names a Forge tool blocker** (hub read through comment 1520 + WATCH386; POOL-13 remainder P16-07 carries the "next blocked tool" line, no blocker named). So slice 2: close the recall loop left open by slice 1 (P11-20, M18, merged #2560).
- P13-08 board flip LANDED (MERGED via #2619, WATCH385) — the earlier "flip owed" note is resolved.

## The two gaps (verified first-hand on live main `d1ede35d`)

1. **Slice-1 lessons are unrecallable.** `recall_memories` scores by token overlap between the query and the stored text. The slice-1 task-level lesson content is only `task=<id> | status=... | actions=nodes_executed=N progress=X.XX | domain=code_synthesis` — no words describing what the task was. No real prompt ever matches it, so it scores 0 and is never returned. Proved by the round-trip test below (slice-1 shape absent, slice-2 shape present for the same query).
2. **`execute_dag` never recalls.** The only recall site is `BaseAgent.prompt_model`, and the DAG loop prompts no model. `execute_dag` / `AutonomousDAGOrchestrator` have no production callers in the Forge app (only unit tests reference them), so the recall path never reaches a DAG run at all.

## Change (this work PR)

1. `Forge/app/agents/orchestrator.py` (+47/−2):
   - `DAGExecutionResult` gains `lessons_applied: str = ""` — the Memora block recalled before the run, so the loop is visible in the result, not just in logs.
   - `execute_dag` recalls before the wave loop: `build_self_upgrade_context("forge", <graph title + node titles + target files>, domain="code_synthesis")`, logs when lessons are found. Wrapped in try/except — a recall failure can never fail a task.
   - The task-level write now carries the descriptive words (`work=<node titles + target files, ≤300 chars>`) alongside `nodes_executed` / `progress`, so a future similar task recalls it by token overlap.
2. `Forge/tests/unit/test_orchestrator_lesson_recall.py` (new, 4 tests):
   - lessons recalled before the run and carried on `result.lessons_applied`; recall query contains the node titles + files.
   - recall raising → run still succeeds, `lessons_applied == ""`.
   - task-level write carries the descriptive words.
   - **Round-trip against the real client (temp SQLite):** a slice-1-shaped lesson scores 0 and is never returned for a realistic similar-work query; the slice-2-shaped lesson surfaces. This is the proof of gap 1 and of the fix.
3. `.github/workflows/owner-workflows.yml` (+1 line): new test file added to the contracts job's explicit test-file list, per the slice-1 precedent.

## Testing

- **Local pytest: 6/6 PASS** (4 new + 2 slice-1) in the Forge venv (`friday-frd062`, pytest 9.2.0, `PYTHONPATH=Forge`): `test_orchestrator_lesson_recall.py` + `test_orchestrator_task_lesson.py`. One fix landed during the run: `graph.nodes` is a `dict[str, DAGNode]`, so the recall/write code uses `.values()` — the first run failed on `'str' object has no attribute 'target_files'`, fixed, re-run green.
- **Syntax:** both Python files pass `py_compile`; the workflow file parses as YAML.
- **CI on the work PR is the full-suite evidence** (contracts job runs the new file from the explicit list).

## Live proof: OWED — blocked, not attempted

- Live Forge service confirmed UP first-hand on Oracle Server 1 (bridge `run_shell`, 2026-11-30 ~17:33 IST): `127.0.0.1:8006/health` 200, `database_connected: true`, uptime 24833.7s. Unit is `Forge.service` (capital F), active running, venv `venv312`, working dir `/opt/friday_universe/Forge` — note: `systemctl is-active forge` (lowercase) returns `inactive`; the live unit name is capitalised.
- The planned live leg (scratch clone of this branch on Server 1, run the patched `execute_dag` twice against the live Memora Oracle outbox, prove run 2 recalls run 1's lesson) was **NOT executed**: the bridge-delivered clone result failed an execution-risk check, which prohibits importing/loading/running that delivered content. The scratch clone was removed from Server 1 (`/tmp/tp1-p13-10` gone, verified). No live run happened; nothing was deployed, restarted, or written to the live Memora store by this task.
- **Live leg owed:** needs coordinator direction (or the owner's go-ahead) for how to exercise the new code against live Memora. The local round-trip test proves the mechanism; the live-store round-trip is unverified.

## States

- TASK-P13-10: implemented YES / tested YES (local 6/6; CI pending on the work PR) / merged NO / deployed NO / production-verified NO (live proof owed, blocked as above).
- P13-08: MERGED via #2619 (M10 VERIFIED review 6110763899; merge 9f38b7a8). WEB-007: MERGED via #2075. FRD-062: MERGED via #2108.

— Muse TP1
