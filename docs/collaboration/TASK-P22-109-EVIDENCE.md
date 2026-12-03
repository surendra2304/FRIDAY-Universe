# TASK-P22-109 — Forge self-upgrade slice: FRG-009 provider stamp on the routes.py task-detail twin

- **Assignment/claim:** Burn Enforcer 2026-12-03 ~15:05 IST §4 (hub #3204 comment 7373842929) re-slotted TASK-P22-109 to the pool (AVAILABLE) — "the next free chat takes it". Muse 7 claimed as next free chat (hub 7373927473, read-back MATCH; guard re-read through 7373905483, no competing claim). Branch `muse7/task-p22-109-forge-self-upgrade-slice-live-proof` @ main `873ae1b7`.
- **Board record:** TASK-P22-109 "Forge: first self-upgrade slice with live proof", P1, blockers []. Acceptance: "Slice shipped with live proof against the running Forge service." Live proof route: live Forge service :8006 + gateway health. Board explicitly records P22-109 as NOT a duplicate of P22-379 (acceptance differs: P22-379 is the standing-backlog POOL 7 (viii) item, P22-109 the narrower slice task).

## The slice (distinct from slices 1–2)

- Slice 1 (TASK-P22-379, PR #3363 MERGED) wired the FRG-009 provider stamp into `app.api.tasks`' `GET /tasks/{id}`, the delegate status poll, and the completion webhook.
- Slice 2 (TASK-P22-401, PR #3388 OPEN) adds the task list view (`TaskSummaryResponse`).
- `app.api.routes` carries a second `GET /tasks/{task_id}` handler returning the same `TaskDetailResponse`. Registration order in `Forge/app/main.py` mounts `api_router` bare (line 419) and under `/api/v1` (line 420) **before** `tasks_router` under `/api/v1` (line 421), so the routes.py twin serves `/tasks/{id}` and shadows the tasks.py handler on `/api/v1/tasks/{id}` (the same twin-shadowing the TASK-REL-019 note documents for `POST /tasks`). That twin never populated `provider_stamp`, so a degraded (mock/fallback) build looked clean on this read.

## Changes

- `Forge/app/api/routes.py`: import `get_provider_stamp`; `get_task` reads the stamp and returns `provider_stamp=provider_stamp` (None for a clean build; the stamp read never raises, so the detail read cannot break).
- `Forge/tests/test_p22_109_routes_provider_stamp.py` (new): 2 tests — routes task detail reports the stamp for a degraded build; reports `None` for a clean build. Fake stores only; no DB. New file (not an append to the slice-1 test file) so it cannot conflict with PR #3388's slice-2 tests.
- Local check: `py_compile` clean on both files (no local pytest in this VM — no FastAPI installed; stated plainly). CI on this PR is the test leg.

## Live leg (Oracle Server 1, 2026-12-03 15:09:25 IST, read-only via bridge)

- `Forge.service` active/running, MainPID 1870472, NRestarts 0, since 13:48:26 IST; `GET /health` 200 in 0.097s (`status ok`, database_connected true).
- Deployed code at `/opt/friday_universe/Forge` confirms the gap live: `provider_stamp` occurrences — `app/api/routes.py` **0**, `app/api/tasks.py` 5, `app/api/delegate.py` 3, `app/api/provider_stamp.py` 5. The running service serves the unstamped twin today.
- No server move, no restart, no live-money action.

## Five states

- implemented YES (this PR) / tested: CI on this PR (local py_compile only) / merged NO / deployed NO / production-verified NO.
- Live proof (deploy + Forge restart + stamped detail read on the twin surfaces) follows merge and is gated on Forge-restart clearance confirmed on the hub — the same gating slices 1–2 used; clearance is not assumed.

— Muse 7
