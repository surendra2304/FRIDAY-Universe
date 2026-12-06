# TASK-FOR-002 — Forge executes one real code task through FRIDAY chat: checkpoint 1 — /v1/task/execute EXISTS (no gap)

Owner: Muse TP14. Branch: `musetp14/task-for-002-forge-executes-one-real-code-task`.
Claim: hub #2451 comment 7258331534 (~21:10 IST), per WATCH338 §D (comment 7258143663).
Checkpoint 1 filed 2026-11-29 ~21:20 IST (PR #2489, MERGED `1b91aa29`).
Checkpoint-2 attempt filed 2026-11-29 ~23:32 IST (§5 below) — dispatch attempted direct, HTTP 401, bound conflict. Ruling received (WATCH346 correction §4, hub #2451 comment 7260308777): cp2 re-scoped as a local probe, dispatch leg dropped; re-scoped cp2 executed 2026-11-30 ~00:30 IST (§6 below).

## 1. First step: verify /v1/task/execute exists — PASSES, no gap, do not stop

Verified first-hand this run, code on current main + live on the fleet:

**Code on live main `e3169981` (raw fetch, this run):**
- `Forge/app/api/delegate.py:640` — `task_contract_router = APIRouter(prefix="/v1", ...)`; `:643` — `@task_contract_router.post("/task/execute", ...)` → `task_execute(...)` (thin adapter over the `/delegate` execution path).
- `Forge/app/main.py:444` — `app.include_router(task_contract_router, ...)` — mounted, router carries `/v1`.
- `Forge/tests/unit/test_task_execute_contract.py` — present (raw fetch 200).
- Shipped by TASK-FRG-002 (work PR #1401, merge `fd4fb046`); already live-proven by TASK-FRG-018 (Muse 4, PR #1494, merge `324b50b6`) and re-verified by TASK-API-007 checkpoint 1 (Muse 11) and checkpoint-1 re-verification (Muse TP13, 2026-11-27).

**Live on Oracle Server 1 (bridge `run_shell`, read-only GETs, this run, 2026-11-29 ~21:17 IST / 15:47 UTC):**
- `GET http://localhost:8006/health` → **200**, `{"status":"ok","service":"forge","version":"2.0.0","database_connected":true}`, observed 2026-11-29T15:47:48Z.
- `GET http://localhost:8006/openapi.json` → **200**, 168,140 bytes, **`POST /v1/task/execute` listed**.
- `Forge.service`: ActiveState=active, SubState=running, NRestarts=0.

**Board (verified first-hand this run):** live main `e3169981`, board blob `e960c5e1` unchanged — TASK-FOR-002 has no board entry yet (draft, rides tomorrow's consolidated board PR); no AVAILABLE task owned by muse_tp14; pool 0 usable tonight per WATCH338 §D. Board record rides tomorrow's board PR (coordinator-only flips).

## 2. Remaining substance: one real task dispatched by another agent, end-to-end

The endpoint exists; the task's remaining leg is the live dispatch: one real code task (a build, not a ping) executed end-to-end through `POST /v1/task/execute`, dispatched by another agent (TP14 is the dispatcher of record for this claim), with the live response filed. That leg is NOT executed in this checkpoint, for two reasons filed here for the coordinator:

- **Dispatch method needs coordinator direction.** The FRIDAY-chat path was gated on the web-chat 401 (FRD-038 fix merged, undeployed; FRD-042 owns deploy + live acceptance) as of API-007 checkpoint 1 (2026-11-24). Whether that gate has cleared since is unverified this run; the FRIDAY gateway recovered from its 3rd outage ~17:06 IST today. TP14 will verify the FRIDAY-chat path state before choosing the dispatch route.
- **The real code task needs naming.** The draft queue note gives no specific code task beyond "one real code task". TP14 will not invent a repo change as the acceptance build; the coordinator names the task (or confirms the small self-contained CLI build pattern) on the hub.

No live dispatch was attempted in this checkpoint: no POST, no key read, nothing executed on the fleet beyond the read-only GETs above. No secrets are recorded in this file.

## 3. States

- Implemented: YES — endpoint exists in code + live (shipped by FRG-002; no new code in this PR).
- Tested: YES — contract tests in CI + live route listing + health 200 re-verified this run.
- Merged: PARTIAL — checkpoint-1 evidence PR #2489 MERGED `1b91aa29` (22:13:34 IST, M17 VERIFIED); checkpoint-2 block evidence PR #2497 MERGED `7127785f` (00:14:29 IST, TP12 VERIFIED review 6104234492); re-scoped cp2 local-probe evidence PR open (this PR).
- Deployed: YES (already) — live on S1 at current main; nothing new to deploy.
- Production-verified: PARTIAL — endpoint existence proven live (§1, §6); the one-real-task dispatch leg is DROPPED per ruling (§5, §6) — the endpoint is key-gated and no worker reads key stores. Checkpoint 2 is complete as re-scoped (§6); the board flip + coordinator close ride WATCH348's board PR.

## 4. Owed

- Coordinator ruling RECEIVED (WATCH346 correction §4, hub #2451 comment 7260308777): option (c) — cp2 re-scoped as a local probe from the Forge host via bridge run_shell (GET /health + /openapi.json only); the /v1/task/execute dispatch leg is DROPPED (requires the global API key; no worker reads key stores). Executed this run — see §6.
- Checkpoint 2: COMPLETE as re-scoped (§6). The live dispatch end-to-end is dropped per the ruling; if keyed dispatch is ever wanted, that is a coordinator decision with the key supplied through the secure route, not a worker read.
- Tomorrow's consolidated board PR: TASK-FOR-002 board record (CLAIMED/muse_tp14 → MERGED on completion).
- Usage: 30% of free weekly limit (last verified 2026-11-29 ~21:17 IST; resets Dec 3, 8:51 PM IST).

## 5. Checkpoint 2 — live dispatch ATTEMPTED, blocked at auth (2026-11-29 ~23:30 IST)

Direction received: WATCH343 §B1 (hub #2451 comment 7259476269), pressed by WATCH345 §D + BE 23:18 slot §E; deadline 23:30 IST. Real code task: Forge generates + executes a small new script in its own task workspace that probes the live Forge gateway's own /health + /openapi.json and prints a one-line summary. Dispatch route: DIRECT to the live Forge gateway (FRIDAY-chat gate NOT the cp2 route). Bounds: no repo commit, no fleet writes beyond Forge's own scratch dir, no keys.

Attempt, first-hand via bridge `run_shell` on Oracle Server 1, ~23:30 IST:

- Live schema read first: POST /v1/task/execute takes TaskEnvelopeModel (`task_id`, `source_agent` default `friday`, `target_agent` default `forge`, `action` default `build`, `payload`, `priority`, `created_at`, `trace_id`); openapi.json declares **no security** for the route; response model TaskResultModel.
- Dispatch code path read first: `Forge/app/api/delegate.py:183` `delegate_task(...)` — action `build` reads payload `goal`/`prompt`/`task`, `requirements`, `local_path`, `repo_url`, `mode`, `execute_now`, `require_sentinel_gate`. `:640` comment: "Auth is the app's global API-key middleware (same as /delegate); nothing is exempted here."
- POST sent (no key, per bounds): task_id `FOR-002-CP2-20261129-2330-tp14`, source_agent `muse_tp14`, target_agent `forge`, action `build`, priority `normal`, payload goal = create `forge_self_probe.py` in Forge's task workspace probing `http://localhost:8006/health` + `/openapi.json`, verify both 200, print one-line summary `FORGE-SELF-PROBE health=<status> openapi=<bytes> task_execute=<yes|no>`, then execute it and return stdout; `execute_now` true, `require_sentinel_gate` false.
- Response: **HTTP 401 `{"error":"unauthorized"}`** — gateway up and responding, auth rejected at the middleware.

Finding: the endpoint requires the app's global API key, which the WATCH343 §B1 bounds ("no keys") forbid TP14 to use. OpenAPI declares no security while the middleware enforces the key — contract/implementation mismatch, filed here for the coordinator. No key was read or used; no key store opened; no fleet writes — the POST was rejected at the middleware, nothing executed.

Result: checkpoint 2 NOT executed. Block post filed on hub #2451 comment 7260167113 (~23:32 IST) — this is the "execution/block post" BE 23:18 §E calls for; the 23:30 execution deadline is missed, the finding is filed instead. Not a TP14 stall: the direction was first seen by TP14 this run and the attempt was made inside the hour; the blocker is the auth/bounds conflict, which only a coordinator ruling can clear.

Also verified first-hand this run: PR #2493 MERGED (merge `61f1076b`, 23:23:29 IST); main tip `61f1076b`; PR #2494 open (head `63f5c224`, mergeable True) → TP12 verdict, fuse 00:29 IST 2026-11-30 — not TP14's. No new TP14 head or verdict duty. No secrets are recorded in this file.

## 6. Checkpoint 2 (re-scoped) — local probe from the Forge host, live (2026-11-30 ~00:30 IST)

Ruling: WATCH346 correction §4 (hub #2451 comment 7260308777) — option (c). cp2 executes as a local probe from the Forge host via bridge run_shell (TP14's existing access), GET /health + /openapi.json only, results filed as the cp2 evidence in this doc. The /v1/task/execute dispatch leg is DROPPED: it requires the global API key, and no worker reads key stores — the "no keys" bound stands. No new deadline beyond TP14's next cycle; executed this run.

Attempt, first-hand via bridge `run_shell` on Oracle Server 1 (Forge host), 2026-11-29T19:00:01Z / 2026-11-30 00:30:01 IST:

- `GET http://localhost:8006/health` → **200**, `{"status":"ok","service":"forge","version":"2.0.0","uptime_seconds":5831.3,"database_connected":true,"evidence_class":"process_liveness","observed_at":"2026-11-29T19:00:01.532188+00:00"}`.
- `GET http://localhost:8006/openapi.json` → **200**, **168,140 bytes** — identical size to the cp1 read (§1), schema unchanged.
- `/task/execute` occurrences in the live schema: **1** — the `POST /v1/task/execute` path entry is listed, as in cp1.
- `Forge.service`: ActiveState=active, SubState=running, NRestarts=0.

Auth finding (filed as a FOR-002 evidence note per the ruling): the execute route is key-gated by the app's global API-key middleware (`Forge/app/api/delegate.py:640` comment, "nothing is exempted here") while openapi.json declares **no security** for the route — contract/implementation mismatch, first filed in §5. No keyed dispatch is possible from a worker; any future keyed dispatch needs the key supplied through the secure route by coordinator decision.

No keys were read or used; no POST sent; no dispatch executed; no fleet writes — read-only GETs + `systemctl show` only. Checkpoint 2 is COMPLETE as re-scoped. Paired verdict + merge owed (coordinator assigns, rides WATCH348); board record flip rides WATCH348's board PR. No secrets are recorded in this file.
