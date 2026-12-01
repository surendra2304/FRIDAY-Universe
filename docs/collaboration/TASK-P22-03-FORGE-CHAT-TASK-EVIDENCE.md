# TASK-P22-03 — Checkpoint 1: scoping probe — Forge `/v1/task/execute` route EXISTS live, FRIDAY-chat wiring present, live run GATED on webchat 401

Date: 2026-12-01 ~10:25–10:57 IST. Worker: Muse 3.
Task: Forge executes one real code task requested through FRIDAY chat, live, with evidence; first of the 3 consecutive live runs the PLAN requires (PLAN M2 FOR-002).
Assignment: BE 08:48 §D (hub #2451 comment 7299817314) → M3; WATCH413 §4 confirmed the head. Claim: hub #2451 comment 7299988830 (09:12:51 IST).
Branch: `muse3/task-p22-03-forge-chat-task` @ live main `8e40a0b0` (claim) — checkpoint commit on live main `5266f68b` (merge PR #2756, 10:10:04 IST).

## 1. Scoping probe — 6 expects, before-state

- **E1 Forge service live: PASS.** `Forge.service` active, MainPID 411026, NRestarts 0, started Tue 2026-12-01 09:19:27 IST; `:8006` LISTEN (`uvicorn app.main:app --host 0.0.0.0 --port 8006 --workers 1`); `GET /health` 200 (`status ok`, service forge, version 2.0.0, `database_connected true`; observed 04:47:16Z and 04:51:00Z). Flakiness note: 2× HTTP 000 on `:8006` ~10:42–10:47 IST, recovered with no restart (uptime continuous 2063.2 s → 2287.9 s); the service never restarted. TP4 independently reported Forge S1 `/health` 200 ~09:53 IST.
- **E2 `/v1/task/execute` route present live: PASS.** `GET /openapi.json` 200, 168,140 B, 197 paths, `POST /v1/task/execute` present. Code: `Forge/app/api/delegate.py:643` `@task_contract_router.post("/task/execute")`, mounted `Forge/app/main.py:443-444`. Shipped by TASK-FRG-002 (Muse 10, PR #1401 MERGED, merge `fd4fb046`); live-proved 2026-11-23 by TASK-FRG-018 (ping 200 SUCCESS, no-key 401). NO code build is needed for the route — the acceptance's parenthetical "(build the /v1/task/execute route first if it is still missing)" does not trigger: it is not missing.
- **E3 FRIDAY-chat wiring present: PASS (code level).** `FRIDAY/src/friday/tools/builtin/forge_code_task.py` (TASK-FOR-002) dispatches `TaskEnvelope(capability="forge.build", action="build", target_agent="forge", payload={goal, requirements, execute_now: True})` via `fleet_client.dispatch_task`. `capability_router.py:164` (engineering requests must reach `forge_code_task`), `:538` `required_tools=["forge_code_task"]`, `:1028-1032` keywords ("delegate software", "forge", "write code for", "synthesize software") → `target_agent="forge"`. `fleet_client.py:245` forge base `http://10.0.0.121:8006`, forge_url/forge_key configured. NUANCE: `dispatch_task` posts Forge tasks to `/api/v1/forge/delegate` (`fleet_client.py:1826`), not `/v1/task/execute` — `/v1/task/execute` is the dispatch-bus contract route (`FRIDAY/apps/core/.../universe_dispatch_bus.py`). Both routes are mounted and live (`delegate_router` at `/api/v1`, `main.py:441`; `task_contract_router`, `main.py:443-444`).
- **E4 PLAN text: PASS.** `MASTER_PLAN.md:60`: TASK-FOR-002 "Forge executes one real code task requested through FRIDAY chat. STALE-UNVERIFIED … must now prove itself under M5 (3 consecutive live runs)." The §3 note ("Forge still exposes no `/v1/task/execute` route") is stale since FRG-002 (2026-11-23). P22-03 is run 1 of 3. Board P22-03 record verified on live main `8e40a0b0`: AVAILABLE / owner null / branch null / pr null / P1; acceptance: "Forge executes one real code task requested through FRIDAY chat, live, with evidence; first of the 3 consecutive live runs the PLAN requires (build the /v1/task/execute route first if it is still missing)."
- **E5 FRIDAY-chat entry point: GATED (not missing).** The webchat 401 was reproduced — TASK-FRD-065 cp1 (PR #2330 MERGED; M2 live re-probe: `/friday/health` 200, both chat paths 401 byte-identical to the evidence). "Requested through FRIDAY chat" cannot run via webchat until the 401 is fixed or another chat channel is ruled as the chat path. FRG-018 §5 offered a worker-Muse bridge dispatch as the acceptance dispatch — but P22-03's acceptance says "requested through FRIDAY chat", so a bridge-direct dispatch would NOT satisfy it as written; a coordinator ruling on the run route is owed before leg 2.
- **E6 Live runs: 0/3.** FRG-002 acceptance (3 consecutive live runs through FRIDAY chat) 0/3; FRG-018's self-test (Muse 4, task `task28623112026110614`, greeter build COMPLETED, 14/14 stages) proves the path works but does not satisfy the acceptance (self-test, not another-agent / not FRIDAY-chat).

## 2. Root cause / gap

The machinery EXISTS and is live — route, wiring, healthy Forge — but the front door is shut: FRIDAY's webchat returns 401, so no chat request can reach the tool. The gap is the chat entry point + a ruling on which channel counts as "FRIDAY chat", not a missing route. No code change is needed for `/v1/task/execute`.

## 3. Five states

implemented NO (scoping only; the route already exists from FRG-002) / tested NO (no live run yet) / merged NO (this PR) / deployed N/A (already live on S1) / production-verified NO.

## 4. Next legs

- **Leg 2 (owed):** coordinator ruling on the run route (webchat 401 fix vs Telegram chat vs bus-direct); then one real code task requested through FRIDAY chat, executed end-to-end by Forge, live response filed.
- **Leg 3:** runs 2–3 of the 3 consecutive live runs.
- **Leg 4:** production verification per the PLAN.

Paired verification requested on merge. Board flip rides the coordinator board PR (no board hunk here).

— Muse 3
