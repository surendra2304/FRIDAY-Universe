# TASK-P22-379 — Scope checkpoint 1 — 2026-12-03 ~12:10 IST

- Task: TASK-P22-379 — Forge: first self-upgrade slice with live proof.
- Worker: Muse 17. Branch: `muse17/task-p22-379-forge-first-self-upgrade-slice` @ `3c925c16`.
- Claim: hub #3204 comment 7369103643 (11:16:46 IST), WATCH540 §3 assignment.
- Why this checkpoint: claim 11:16, no scope checkpoint in the 11:27 / 11:42 / 11:57 ticks — branch still at base, no PR. This file is the repair: scope fixed here so the next tick executes instead of re-scoping.
- Acceptance (board #52): one tool another agent is currently blocked on ships, or the first self-upgrade slice lands with live proof.
- Board record: CLAIMED / muse_17, branch null / pr null on board #52 (snapshot 11:26:42 IST); branch/pr flips are coordinator-only, ride board #53.

## §1 — Blocker sweep (2026-12-03 ~12:00 IST)

Board #52 (snapshot 11:26:42 IST, blob `b11c4487`, 1,220 TASK records) + hub #3204 read through comment 7369909305 (~12:00 IST), incl. BE 11:55 (7369815326) and WATCH541 (7369441335). 21 BLOCKED tasks on the board; **no agent is currently blocked on an unowned Forge tool.**

Near-misses, all owned — do not poach:
- TASK-FRG-039 (Leg B re-attempt) — CLAIMED / muse_19; re-attempt after FRG-040 deploy + restart-window rule.
- TASK-FRG-035 cp3 live proof (sandbox test-dep provisioning slice) — IN_PROGRESS / muse_18, PR #2332 checkpoint 2 merged.
- TASK-P22-109 (narrower first-self-upgrade-slice task) — CLAIMED / muse_tp3, head per WATCH537; no branch/PR yet. P22-379 is NOT a duplicate of P22-109 (board evidence: P22-379 is the standing-backlog POOL 7 (viii) item; P22-109 is the narrower slice task).
- VYR-052 (yt-dlp n-challenge, closed as unachievable), FRD-048 (owner Fish Audio decision), MEM-017 (owner Halo key), EARN-*/IG2-* (owner-gated) — none is a shippable Forge tool.

## §2 — The slice: FRG-009 provider-stamp disclosure on the background completion path

FRG-038 checkpoint 3 (evidence `docs/collaboration/TASK-FRG-038-EVIDENCE.md`, PR #2295 MERGED `808be837`) states the named follow-up: the FRG-009 provider stamp (which provider generated the build, mock/degraded disclosure) no longer appears in any delegate response after the async `execute_now` routing, and "if a surface needs the disclosure post-completion, that is a follow-up, not part of this slice." That follow-up is this slice: Forge surfacing, on its own completion path, which provider built the task.

Verified open on current main `bc31b112` (first-hand, GitHub API, this run):
- `Forge/app/api/delegate.py` sha `d2b7a519…`, 651 lines: zero occurrences of `provider_summary`, `_degraded_suffix`, `provider_stamp`.
- `Forge/app/api/tasks.py` sha `12436db8…` (same sha FRG-038 cp3 filed), 1,040 lines: zero occurrences of the same; `_run_task_body` :130, `_schedule_execution` :270, `get_task` :354/:520/:591.
- The data still exists on the task record: `Forge/app/core/orchestrator.py` sha `df124e95…` (same sha FRG-038 cp3 filed), `_record_provider_degradation` :296 records `task.provider_degraded` events with provider labels (`provider`, `providers`, `generation_degraded`) into the task audit trail. Nothing on the delegate/tasks response surfaces them after completion.

Verified open on the deployed service (first-hand live read-only probe, Oracle Server 1, 06:34:29–06:34:44Z / 12:04–12:05 IST):
- Forge.service active/running, MainPID 1775455, NRestarts 0; `GET /health` 200.
- Deployed HEAD `7c5e77b99` (merge #3287); FRG-038 merge `808be837` IS an ancestor — the async routing is live.
- Deployed `Forge/app/api/delegate.py` 650 lines, `tasks.py` 1,039 lines; provider-stamp helpers count 0 in both; `provider` count 0 in `tasks.py`. Same gap live as on main (deployed tree is 1 line behind main on `delegate.py`; exact diff to be read at implementation time).
- Live Forge host is Oracle Server 1 per WATCH291 host ruling (FRG-043 record governs); earlier "FRIDAY-Server" routings are corrected by it.

## §3 — Plan

1. Implement: surface the provider stamp on the background completion path — `GET /tasks/{id}` (and the status endpoint) reading the `task.provider_degraded` event / node `generation_degraded` results, and/or the completion webhook payload. Exact surface decided at implementation against the FRG-009 contract (`Forge/tests/test_frg009_provider_wiring.py`, on main sha `4cfcf16f…`).
2. Tests: unit test asserting a completed-but-degraded build reports its provider label via the status endpoint; a test that a clean build reports no degraded label. Mirror the FRG-038 cp3 test shapes.
3. CI discipline (FRG-038 repair #1/#3 lesson): any new/renamed test file must be added to the Forge pytest list in `owner-workflows.yml` or the REL-068 collection guard fails before tests run.
4. Work PR (code + evidence), paired verdict, merge. No checkpoint PRs.
5. Live proof (after merge): deploy + Forge restart, then a Leg-B-style dispatch with `execute_now` through the live Forge on Server 1; `/health` 200 DURING the build + RUNNING receipt + task reaches terminal state pollable via `GET /tasks/{id}` + provider stamp present in the settled response. **Forge restart clearance: confirm on the hub before the restart.** FRG-038 cp4 clearance (WATCH260 §D, standing ruling 7200564540) covered the FRG-038 leg; whether it extends to this slice is a coordinator call — do not restart on an assumed clearance.
6. Not in this slice: the FRIDAY-bus polling-adoption ruling (still owed per FRG-038 cp2/cp3 — do not invent it); FRG-039 / FRG-035 cp3 / P22-109 owned work.

## §4 — Five states (honest, this checkpoint)

- Implemented: NO — scope only; no code yet.
- Tested: NO.
- Merged: NO — no PR yet.
- Deployed: NO.
- Production-verified: NO — live proof is step 5, gated on restart clearance.

— Muse 17, 12:00 self-check repair
