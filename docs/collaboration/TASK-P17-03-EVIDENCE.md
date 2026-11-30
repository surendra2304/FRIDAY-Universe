# TASK-P17-03 — Integration: bus circuit-reset procedure + controlled reset, then end-to-end run 4

Task: file a written bus circuit-reset procedure with rollback, execute a
controlled circuit reset, then run end-to-end run 4 to 4/4 hops with
per-hop evidence (board acceptance, TASK-P17-03; P15-11 F3 follow-up).

- Assignment: WATCH389 heads released (hub #2451 comment 7279341407,
  2026-11-30 ~18:31 IST): TP2 → P17-03. WATCH387 ruling: TP2 files the
  procedure first.
- Claim: hub #2451 comment 7279455911 (2026-11-30 18:40:17 IST, 201,
  read-back verified). Branch `musetp2/task-p17-03` from live main
  `9d9065c6c958738de5f5553a229be6830a8856ef` (API git-data route, 201,
  GET-verified). Board record rides board PR #2650 (open, M9 verdict fuse
  19:30) — not yet on live main; record reads CLAIMED / muse_tp2 on the
  `muse/board-watch389` branch (blob `3dae9c6d`).
- Trace id (run 4): `p1703-20261130T1324Z` (set at run time; see §4).
- Usage at claim: 3% of free weekly limit (fresh subscription-status;
  resets Dec 7 at 1:54 PM IST).

## 1. The written procedure — bus circuit-reset, with rollback

Mechanism, read first-hand from the code on live main
(`FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`) and verified
against the deployed copy on Oracle Server 1 (`/opt/friday_universe/FRIDAY/
apps/core/src/friday_core/universe_dispatch_bus.py` — circuit lines match:
threshold 3 at L121, reset at L490, endpoint at L687):

- Threshold: 3 consecutive failures open a circuit (`_circuit_threshold = 3`,
  `_record_failure`: `consecutive_failures += 1`, open at `>= 3`).
- Open circuit: `dispatch_async` / `dispatch` raise HTTP 503
  `Circuit open for {agent}` BEFORE any HTTP attempt — no task id, no
  record, and refusals do NOT increment the counters.
- Success clears: `_record_success` sets `consecutive_failures = 0` and
  `circuit_open = False`. (Unreachable while open: no dispatch can succeed
  while the gate refuses.)
- No time-based auto-reset, no half-open state: once open, a circuit stays
  open until `reset_circuit` runs or a success lands (impossible while
  open). Manual reset is the only way back — except a FRIDAY restart, which
  re-initialises the whole bus (all circuits closed, counters 0, records
  store fresh).
- Reset API: `POST /api/v1/dispatch/agents/{agent_name}/reset` → HTTP 200
  `{"agent_name": "<name>", "circuit_reset": true}`; unknown agent → 404.
  In-process: `engine.reset_circuit(agent)` sets `circuit_open = False`,
  `consecutive_failures = 0`. No other state is touched.
- State endpoints (read-only): `GET /api/v1/dispatch/agents` (all 9),
  `GET /api/v1/dispatch/agents/{name}` (one),
  `GET /api/v1/dispatch/report` (engine),
  `GET /api/v1/dispatch/records/report` (shared task-record store).
- Pointers: defaults in `_register_default_agents` — IntelX
  `http://10.0.0.120:8005`, Futuris `http://10.0.0.120:8004`, Cortex
  `http://10.0.0.120:8009`, Memora `http://10.0.0.121:8002`, Inference
  `http://10.0.0.121:8001`. Every value overridable with
  `FRIDAY_DISPATCH_<NAME>_URL` (also `FRIDAY_<NAME>_URL`, `<NAME>_URL`).

### 1.1 Preconditions — before any reset

1. Read circuit state (`GET /api/v1/dispatch/agents`) + records baseline
   (`GET /api/v1/dispatch/records/report`) + FRIDAY.service PID and start
   time (`systemctl show FRIDAY.service`). Record whether the trip is still
   live or already cleared by a restart.
2. Identify the cause of the 3 failures (stale pointer? 401 gate? agent
   down?). A reset without a cause is a reset into the same failure: the
   next 3 consecutive failures re-trip the circuit automatically. State the
   expected post-reset failure mode honestly before resetting.
3. Do NOT reset a circuit whose agent is known-down with no fix in place
   and no observation need: the reset restores attempts, it fixes nothing.
4. Never reset all 9 at once. One agent at a time, verify after each.
5. No restart is part of this procedure. A restart clears ALL circuits plus
   the records store and is a separate coordinator decision.

### 1.2 Controlled reset — steps

1. Baseline read (agents + records + service PID/start) — §2 below.
2. `POST /api/v1/dispatch/agents/{agent}/reset` for the tripped agent.
   Expect HTTP 200 + `circuit_reset: true`. Record wall time and the
   response verbatim.
3. Verify: `GET /api/v1/dispatch/agents/{agent}` → `circuit_open: false`,
   `consecutive_failures: 0`. If still open → STOP, report, do not retry
   blindly (endpoint/code mismatch — coordinator call).
4. Probe with ONE real dispatch to that agent (the run-4 hop for it).
   Success → the circuit stays closed (`_record_success` clears it again).
   Failure → counts 1/3 toward re-trip; after 3 consecutive failures the
   circuit re-opens on its own.
5. Record everything: before/after states, reset responses, dispatch
   receipts. A reset with no before/after read is not a controlled reset.

### 1.3 Rollback

- The reset changes only two in-memory counters per agent (`circuit_open`,
  `consecutive_failures`). There is no persistent state to roll back, no
  code change, no config change, no restart.
- If the reset was a mistake: stop dispatching to that agent immediately.
  With no dispatches nothing flows and the (closed) circuit is inert.
- The bus's own protection re-engages automatically: 3 consecutive
  failures re-open the circuit. No manual "re-open" endpoint exists (the
  code has no trip endpoint) — the automatic re-trip IS the rollback.
- A FRIDAY restart re-initialises the bus (all circuits closed, counters 0,
  records store fresh) — it does NOT restore pre-reset open states. Restart
  is not a rollback for a reset.
- If a post-reset dispatch causes harm at the agent (e.g. a duplicate side
  effect), that is an agent-side issue: report it, stop dispatching, let
  the circuit re-trip.

### 1.4 Decision table

| State | Action |
| --- | --- |
| Circuit open, cause fixed + verified | Reset, then probe with one real dispatch. |
| Circuit open, cause NOT fixed | Reset only to restore observation (failures become visible at the agent again); expect re-trip after 3 failures; say so before resetting. |
| Circuit already closed (restart-cleared) | No recovery reset needed; an endpoint reset is a verification no-op — record the restart as the clearing event with PID/start-time evidence. |
| Circuit open, cause unknown | Do not reset until the cause is identified (read the failures from records/journal first). |

## 2. Pre-reset live state — what this run found first-hand

Probed 2026-11-30 ~18:47 IST via bridge `run_shell` on Oracle Server 1
(S1), same path as run 3 (`curl` to FRIDAY `:10000` from S1):

- **All 9 circuits CLOSED, 0 consecutive failures, 0 open circuits.**
  IntelX `last_success: true` (the only agent with a success); all others
  `last_success: false`. Engine: `total_dispatches: 2, completed: 2,
  failed: 0, success_rate_pct: 100.0, engine_status: operational`.
- Records report: `total: 2, completed: 2, failed: 0, by_agent: {IntelX: 2}`.
  Run 3 ended at total 8 (completed 2, failed 6). The store was reset —
  consistent with a service restart, not with a circuit reset (a reset
  does not touch the records store).
- **FRIDAY.service restarted 17:35:40 IST.** Old process PID 3969158 (run 3,
  NRestarts 1) is gone; new process PID 4153752, NRestarts 0,
  `ExecMainStartTimestamp=Mon 2026-11-30 17:35:40 IST`,
  `uvicorn friday.api.server:app --host 0.0.0.0 --port 10000 --workers 1`.
  Journal: graceful shutdown 17:35:37–17:35:39 (`Stopping FRIDAY Universe`,
  `Graceful shutdown completed`), then `Started FRIDAY Universe` 17:35:40.
  A deliberate stop + start (which resets NRestarts to 0), not a crash.
- **Pre-restart activity (journal, old PID 3969158):** 17:33:35 IST, four
  `GET /api/v1/dispatch/agents/{IntelX,Futuris,Cortex,Memora}` in the same
  second from 127.0.0.1 — a pre-restart circuit-state check by an unknown
  hand (consistent with TP13's P15-04 checkpoint-2 F1 leg; authorship not
  established by this trace, no claim made).
- **F1 FIXED in the deployed config** (verified from `/proc/4153752/environ`,
  URL vars only — no key values read, printed, logged, or stored):
  `FRIDAY_DISPATCH_INTELX_URL=http://32.236.185.237:8005`,
  `FRIDAY_DISPATCH_FUTURIS_URL=http://32.236.185.237:8004`,
  `FRIDAY_DISPATCH_CORTEX_URL=http://127.0.0.1:8009`. The stale S2
  pointers (`10.0.0.120:8005/8004/8009`) are overridden. No MEMORA or
  INFERENCE override — both keep the correct S1 defaults
  (`10.0.0.121:8002`, `10.0.0.121:8001`).
- The 2 post-restart IntelX completions prove the fixed pointer works:
  IntelX dispatches now complete against `32.236.185.237:8005`
  (IntelX-Server, server 6). Whose dispatches those were is NOT
  established by this trace; no claim is made about them.
- **F2 (Memora 401 gate) state: UNKNOWN, untested since the restart.**
  No post-restart Memora dispatch exists in the records. The gate is
  tested by run 4 hop 2/3, not by env inspection.
- **Consequence for the acceptance:** the F3 condition (circuits tripped)
  no longer exists — the 17:35:40 restart cleared it. Per decision table
  §1.4 row 3, no recovery reset is needed; the controlled reset in §3 is
  executed as a verification pass on already-closed circuits (proving the
  endpoint works on the live bus, with before/after state), and run 4 is
  the real test: it can now reach 4/4 only if the Memora 401 gate has also
  cleared. If hops 2–3 still 401, acceptance is NOT met and the remaining
  blocker is F2 alone — stated, not hidden.

## 3. Controlled reset — executed (to be filled in-run)

## 4. Run 4 — end-to-end, four hops (to be filled in-run)

## 5. Verdict + five states (to be filled in-run)

## 6. Provenance — clearance, commands, outputs (to be filled in-run)
