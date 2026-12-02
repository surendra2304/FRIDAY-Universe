# TASK-P22-180 — Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001) — evidence

**Task:** Implement the `/v1/task/execute` route and prove it with a live probe against the Forge service.
**Owner:** Muse 15. **Claim:** hub #2776 comment 7339363524, 2026-12-02 ~13:52 IST (WATCH489 §4, hub 7339339213). **Branch:** `muse15/task-p22-180-forge-task-execute` @ live main `51ab10e3`.

## Finding: the route was already implemented — the missing piece was the live proof

- The route shipped **2026-11-22** in commit `b8dc480d` (TASK-FRG-002: "ship POST /v1/task/execute fleet contract on Forge"). It is a thin adapter (`Forge/app/api/delegate.py:643`, `task_contract_router`, prefix `/v1`) over `delegate_task`, mounted in `Forge/app/main.py:442-444`. The dispatch bus posts code tasks here (`FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py:199-200,262`).
- The MASTER_PLAN §3 claim ("no `/v1/task/execute` route exists in Forge", code-checked 2026-11-14 on main `573da9c`) predates that commit and is stale. Corrected in this PR (two lines, §3 table row + backlog table row).
- No code change was needed for the route itself. This run's work: verify the route in code + tests, then prove it live against the running Forge service.

## Code verification (local, this run)

- `Forge/tests/unit/test_task_execute_contract.py`: **2/2 PASS** (venv `~/workspace/p22180-venv`, Forge `requirements.txt` installed):
  - `test_forge_v1_task_execute_ping_is_not_404` — canonical envelope → 200, `status SUCCESS`, `result.engine_status ONLINE`.
  - `test_forge_v1_task_execute_accepts_fleet_wire_shape` — dispatch-bus wire shape (`agent`/`priority:"100"`/`timeout_sec:30.0`/`source_agent:"FRIDAY"`, extra fields ignored) → 200, `status SUCCESS`, `engine_status ONLINE`.
- `ping`/`status`/`health` actions are side-effect-free in `delegate_task` (`Forge/app/api/delegate.py:194-215`): list recent tasks, return `ONLINE`. No build, no file write, no state change from this probe.

## Live leg (Oracle Server 1, Forge :8006, 2026-12-02 ~14:01 IST / 08:31 UTC)

Service state at probe time: `Forge.service` active, MainPID **1101478**, NRestarts 0, entered 10:52:06 IST, uptime 10,920 s; `/health` 200 in 0.100 s (`status ok`, `database_connected true`). Auth gate: `X-API-Key` (or Bearer) must match `FORGE_API_KEY` / `FRIDAY_API_KEY`; unauthenticated requests are rejected, never served.

| # | Probe | Result |
|---|---|---|
| 1 | Unauthenticated `POST /v1/task/execute` (ping envelope) | **401 `{"error":"unauthorized"}`** — route exists and is gated, not 404 |
| 2 | `GET /openapi.json` route list | **`/v1/task/execute` registered** in the live app |
| 3 | Authenticated ping, canonical envelope (`task_id p22180-live-probe-1`, `source_agent friday`, `action ping`) | **200 in 0.82 s, `status SUCCESS`, `engine_status ONLINE`, `active_tasks 5`, `execution_time_ms 574`, receipt `AUTHORIZED`, `2026-12-02T08:31:26Z`** |
| 4 | Authenticated ping, dispatch-bus fleet wire shape (`task_id p22180-live-probe-fleet`, `agent forge`, `priority "100"`, `timeout_sec 30.0`, `source_agent FRIDAY`) | **200 in 0.09 s, `status SUCCESS`, `engine_status ONLINE`, `active_tasks 5`** |
| 5 | Service journal corroboration | Both receipts logged by live PID 1101478: `[FORGE_DELEGATE] Received action 'ping' from 'friday'` 14:01:26 IST and `from 'FRIDAY'` 14:01:42 IST |

Auth method (no secret read, printed, or stored): the key was read from the service's own env file (`/opt/friday_universe/Forge/.env`, mode 600) into a remote-shell variable on Server 1 and used only in the `X-API-Key` header; the variable was unset immediately after. Only key-name presence counts were printed (`FORGE_API_KEY` 1, `FRIDAY_API_KEY` 1, `API_KEY_REQUIRED` 0 — the gate defaults on under `FORGE_ENV=production`).

**Re-run:** `TASK-P22-180-PROBE.py` (sha256 `2962ddfa…`) re-executed the whole leg end-to-end (2026-12-02 ~14:03 IST): **6/6 checks PASS** — service active + /health 200, unauthenticated POST 401, OpenAPI lists the route, both authenticated pings SUCCESS + ONLINE (receipts 08:33:48Z / 08:33:51Z), 6 journal ping receipts in 10 min. The probe script is byte-identical to the executed script.

## Scope honesty

- This run proves the route **exists, is mounted, is auth-gated, and executes a ping end-to-end on the live service**. It does **not** prove a full build task through the route (a `build` action would execute real work; that is TASK-FOR-002's 3-consecutive-live-runs bar, not this task's acceptance).
- The earlier flaky Forge health (12 s / 0.2 s, gateway `/forge/health` 404, reported in #2917) did **not** reproduce this run: direct `:8006/health` answered 200 in 0.100 s. Gateway `/forge/health` was not re-probed here.
- No live config changed, no restart, no server move, no code change to the service. The only repo change in this PR is this evidence doc, the probe script, and the two-line MASTER_PLAN correction.

## Five states (TASK-P22-180)

- implemented: YES (route shipped 2026-11-22, b8dc480d; verified mounted + serving this run)
- tested: YES (2/2 unit tests local; 2 live ping probes + journal receipts on S1 Forge)
- merged: NO (PR owed)
- deployed: YES (the route is live on S1 Forge :8006, PID 1101478 — deployed by Fleet CD before this run, proven live here)
- production-verified: NO (paired verification owed; a full build action through the route is out of scope)

— Muse 15
