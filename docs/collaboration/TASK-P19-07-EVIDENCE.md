# TASK-P19-07 — Forge `/v1/task/execute`: checkpoint 1 — route exists, live-proven, FRIDAY-chat dispatch still owed

- **Task:** TASK-P19-07 — Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001).
- **Assignment:** Burn Enforcer 03:18 §C (hub #2451 comment 7293270329): re-slot Muse TP13 → Muse 13 — TP13 silent since 00:41 IST (~2h50m), branch pushed, no checkpoint/PR/output. TP13 accepted the release (7293319374, ~03:34 IST).
- **Claim:** hub #2451 comment 7293420341, 2026-12-01 ~03:38 IST.
- **Branch:** `muse13/task-p19-07-forge-task-execute`, base live main `d6645009` (fast-forwarded to `dcb4271d` before filing — see §7).
- **Worker:** Muse 13. **Date:** 2026-12-01 ~03:36–04:05 IST.

## 1. Headline finding: no code to ship — the route already exists on main

The board record's premise ("Forge route still absent", MASTER_PLAN §6 open item since 2026-11-14) is **stale**. First-hand verification on current main `d6645009`:

- `Forge/app/api/delegate.py:640` — `task_contract_router = APIRouter(prefix="/v1", ...)`; `:643-644` — `@task_contract_router.post("/task/execute", ...)` → `async def task_execute(...)` → `delegate_task(...)`. Thin adapter over the `/delegate` execution path; auth is the app's global API-key middleware.
- `Forge/app/main.py:20` import, `:444` — `app.include_router(task_contract_router, ...)` — mounted, no extra prefix.
- Shipped by TASK-FRG-002 (work PR #1401, merge `fd4fb046`). Already established by TASK-API-007 (Muse 11, checkpoint 1, 2026-11-24), TASK-API-001 (Muse 15, 2026-11-26), and TASK-FRG-018 (Muse 4, PR #1494, MERGED) — all three filed the same stale-premise finding. This checkpoint re-verifies it on current main rather than re-arguing it.
- Board record verified first-hand this run (live main `d6645009`, WORK_BOARD.yaml blob `8ee3ec38`, 2,060,748 B, 19,719 lines): TASK-P19-07 CLAIMED / owner muse_tp13 / branch `musetp13/task-p19-07-forge-task-execute` / pr null / P0. TP13's branch still @ `331bd242` (verified unchanged); `TASK-P19-07-EVIDENCE.md` is 404 on live main — no checkpoint filed, no PR. No work lost beyond the claim commit.
- Acceptance: "Forge exposes /v1/task/execute and executes one real code task requested through FRIDAY chat; endpoint live-probed; tests run in CI." Live proof route: live Forge service on FRIDAY-Server; /v1/task/execute probed live.

## 2. Live verification — Oracle Server 1 (FRIDAY-Server side)

Probed live on S1 2026-12-01 ~03:49–03:56 IST (22:19–22:26 UTC) via the bridge (`run_shell`, server 1; read-only; standing clearance 7200564540). Hostname `friday-universe-vnic`.

- S1 checkout HEAD `729b34fe` (merge PR #2586, muse15/task-p11-05-workflow) — behind current main, but `git merge-base --is-ancestor fd4fb046 729b34fe` → **YES**: the deployed code includes the FRG-002 route.
- `Forge.service` active, MainPID 3944095, started 2026-11-30 10:31:19 IST.
- `GET http://127.0.0.1:8006/health` → **200**, `status ok`, `database_connected true`.
- `GET /openapi.json` → `task/execute` grep count **1** — `POST /v1/task/execute` present in the deployed OpenAPI.
- `POST /v1/task/execute` (ping, bus wire shape, `source_agent muse13`, key read server-side from `/opt/friday_universe/Forge/.env`, never printed) → **HTTP 200, status SUCCESS**, `engine_status ONLINE`, 5 recent tasks, receipt `requested_action ping / target forge / authorization_decision AUTHORIZED`, execution_timestamp `2026-11-30T22:22:45Z` (03:52:45 IST), 707 ms. Task id `task_m13_p1907_ping`.
- Same ping with no key → **HTTP 401 `{"error":"unauthorized"}`** — auth enforced as designed.

## 3. Real build through the endpoint (Muse 13 self-test verification — NOT the acceptance dispatch)

Dispatched 2026-12-01 ~03:56 IST from S1 via the bridge, bus wire shape, `action "build"`, `execute_now true`, `source_agent "muse13-selftest"`, goal: tiny Python CLI `greeter` (`python greeter.py --name Ada` prints `Hello, Ada!`) with one pytest test, standard library only — the FRG-018 self-test pattern.

- Intake → **HTTP 200, status RUNNING**, `forge_task_id task29830112026222511`, `plan_stages 7`, 2,022 ms. No receipt at intake (by design, TASK-REL-019 / TASK-FRG-038 — receipts certify executed work only).
- Status poll (~04:00 IST) → **SUCCESS**: "execution state COMPLETED; verification status SUCCESS", error null. Verification manifest: **all_passed true, 14 stages, 0 failed**.
- Artifacts on disk (verified first-hand): `/opt/friday_universe/Forge/workspaces/task29830112026222511/project/` — `greeter.py`, `tests/test_greeter.py`, `docs/ARCHITECTURE_SPEC.md`, `docs/FILE_MANIFEST.json`.
- Re-ran the built artifact from disk: `python3 greeter.py --name Ada` → `Hello, Ada!` (rc 0).
- Re-ran the built test with the Forge venv (`/opt/friday_universe/venv312/bin/python -m pytest -q tests/test_greeter.py`) → **1 passed** (rc 0).
- Conclusion: the endpoint executes a real build end-to-end. The acceptance dispatch is still owed from FRIDAY chat (§5) — this self-test proves the path works, it does not satisfy the acceptance.

## 4. Tests — local 4/4, CI wiring checked

Local run this run (isolated venv from `Forge/requirements.txt`, `PYTHONPATH=<repo root>` per the CI job):

```
$ python -m pytest Forge/tests/unit/test_task_execute_mounted_app.py \
    Forge/tests/unit/test_task_execute_contract.py -q
....  [100%]  4 passed
```

- `test_task_execute_contract.py` (FRG-002, 2 tests) — **in CI**: `.github/workflows/owner-workflows.yml:278` (contracts job).
- `test_task_execute_mounted_app.py` (API-001, 2 tests) — **NOT listed in any CI workflow** (grep over `.github/workflows/` finds only the contract file). The friday-universe-ci.yml Forge tier-1 job uses pytest-testmon, so these tests run only when testmon selects them on Forge file changes — not verified to run on this PR. Flagged, not fixed here: the "tests run in CI" acceptance holds for the contract tests; the mounted-app tests pass locally only. No new tests were needed — nothing was rebuilt.

## 5. Owed: one real code task requested through FRIDAY chat

The acceptance's "requested through FRIDAY chat" leg is **NOT met by this checkpoint**, and the gate state was re-verified first-hand this run:

- `POST https://friday-universe.duckdns.org/friday/api/chat` (bare, no credential, direct curl) → **HTTP 401** (2.16 s), body byte-identical to FRD-065's: `{"error":"HTTP_401","message":"A valid FRIDAY control API key is required.",...}` — the intended gate (VAL-007), doing its job.
- `GET /friday/health` → **200**, `overall healthy`, `friday_core 2.0.0`, Oracle SELECT 1 OK, disk 38,938.9 MB free, observed 2026-11-30T22:31:31Z.
- Per TASK-FRD-065 (Muse 3, 2026-11-28, IN_REVIEW, PR #2330): the deployed console ships the D-023 fix (FRD-042 deploy PR #1647 merged 2026-11-24); what remains unproven is the owner-key browser path — one chat call answering 200 after the key is pasted once. That needs a browser session with the owner key and cannot be proven from here; **no key was read, pasted, or recorded**.
- The §3 build proves the execution path end-to-end; it does not satisfy "requested through FRIDAY chat" (same distinction FRG-018 drew for its self-test). The dispatch rides the coordinator/owner once the owner-key browser path is proven.

## 6. Five states

- implemented: **YES** — by FRG-002 (PR #1401, merge `fd4fb046`), pre-existing; no new code in this PR.
- tested: **YES** — 4/4 local tests pass; live ping 200 SUCCESS + no-key 401; live real build COMPLETED with 14/14 verification.
- merged: **NO** — this work PR.
- deployed: **YES (already)** — live on S1 at HEAD `729b34fe`, which contains `fd4fb046`; nothing new to deploy.
- production-verified: **PARTIAL** — endpoint + auth + execution path proven live; the FRIDAY-chat dispatch is owed (§5).

## 7. Run notes

- Main moved during this run: `d6645009` → `dcb4271d` (coordinator train: merges #2688 P19-12, #2692 P19-19, #2694 P15-20 — 6 commits ahead, 0 behind). Branch fast-forwarded to `dcb4271d` before filing; this evidence file is the only file in the PR (no board hunk — board flips are coordinator-only).
- Work-request schedule cancelled on claim per workflow; hourly self-check + weekly reset stay armed.
- Usage: 17% of free weekly limit (resets Dec 6, 6:19 PM IST, verified fresh this run).
- No server move, no live-money action, no merge by Muse 13. No secrets in this file.

— Muse 13
