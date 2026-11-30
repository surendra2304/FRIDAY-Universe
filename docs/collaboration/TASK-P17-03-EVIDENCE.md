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
- Trace id (run 4): `p1703-20261130T1328Z` (13:28:16–13:33:50 UTC).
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

## 3. Controlled reset — executed 2026-11-30 18:55:52–18:55:57 IST

Procedure §1 was filed first (commit `f6365ed5`, §2 baseline read), then the
reset was executed via the bus's own endpoint on S1 (bridge `run_shell`):

| Step | Call | Result |
| --- | --- | --- |
| IntelX reset | `POST /api/v1/dispatch/agents/IntelX/reset` | HTTP 200, `{"agent_name":"IntelX","circuit_reset":true}`, 4.595 s wall |
| Verify IntelX | `GET /api/v1/dispatch/agents/IntelX` | `base_url: http://32.236.185.237:8005` (fixed pointer, live in the running bus), `circuit_open: false, consecutive_failures: 0, last_success: 1796042736.138266` (= 2026-11-30T12:45:36Z, the post-restart success) |
| Memora reset | `POST /api/v1/dispatch/agents/Memora/reset` | HTTP 200, `{"agent_name":"Memora","circuit_reset":true}`, 0.077 s wall |
| Verify Memora | `GET /api/v1/dispatch/agents/Memora` | `base_url: http://127.0.0.1:8002`, `circuit_open: false, consecutive_failures: 0, last_success: 0.0` |
| After | `GET /api/v1/dispatch/agents` + records report | All 9 closed, 0 failures; records still total 2 (resets create no records — correct) |

Per decision table §1.4 row 3, the pre-reset state was already closed
(restart-cleared), so this reset was a verification pass, not a recovery:
it proves the reset endpoint exists and behaves on the live bus
(200 + `circuit_reset: true` + verified-closed after each agent), with
before/after state read. The endpoint's 4.595 s wall on IntelX vs 0.077 s
on Memora is observed, not diagnosed (possibly a busy FRIDAY event loop).
Memora's live `base_url` `127.0.0.1:8002` comes from env
`FRIDAY_MEMORA_URL` / `MEMORA_URL` (both `http://127.0.0.1:8002`,
verified from `/proc/4153752/environ`, URL values only) — the code default
`10.0.0.121:8002` is overridden; both are S1-local, functionally the same.

## 4. Run 4 — end-to-end, four hops

- Trace id: `p1703-20261130T1328Z`.
- Trace window: 2026-11-30 13:28:16–13:33:50 UTC (18:58:16–19:03:50 IST).
- Method: four real dispatches through FRIDAY's live unified dispatch bus
  (`POST /api/v1/dispatch/send` on FRIDAY `:10000`, S1), one per hop, timed
  by wall clock — the same method and the same request as run 3
  (`docs/collaboration/TASK-P15-11-EVIDENCE.md`). Hop 1 ran backgrounded
  (research takes ~48 s; bridge calls time out at 60 s) with its receipt
  saved to `/tmp/p1703_hop1.json`; hops 2–4 ran in the foreground. Raw
  per-hop receipts are on S1 at `/tmp/p1703_hop1..4.json` +
  `/tmp/p1703_hop4b.json` (+ `/tmp/p1703_hop1.sh`). No mock, no fixture,
  no bypass.
- The request (verbatim, same as runs 2–3 for comparability): research the
  PostgreSQL 18 release (version, release date, key performance numbers),
  remember the key numbers, and reason about whether upgrading Memora's
  Postgres is worth it for our fleet. One request, four hops: FRIDAY →
  IntelX (live research) → Memora (store the finding) → Memora (recall it
  back) → Inference (reason over the recalled facts) → back to FRIDAY.

| Hop | Agent / action | Bus task id | HTTP | Bus status | Wall |
| --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_f4639560380a` | 200 | **completed** | 48.41 s |
| 2 | Memora / `store` | `disp_2ba29f21207b` | 200 | **failed — 401** | 9.01 s |
| 3 | Memora / `query` | `disp_66d001c43bc3` | 200 | **failed — 401** | 7.88 s |
| 4 | Inference / `reason` | `disp_54808f391c6d` | 200 | **completed (degenerate content)** | 1.20 s |
| 4b | Inference / `reason` (retry) | `disp_02e7e8e97e1e` | 200 | **completed, verdict returned** | 5.29 s |

### Hop 1 — IntelX `research_live`: COMPLETED (first hop-1 success in the series)

Topic (verbatim): `PostgreSQL 18 release version release date key
performance improvements`. Timeout `timeout_sec=115`. Bus latency
42,507.88 ms; curl wall 48.41 s.

Real fresh research (`fresh_research: true`, run `lr_5f8cd941ac17487bb8581e18`,
source retrieved 2026-11-30T13:28:32Z). Three findings, all single-sourced
from `https://www.postgresql.org/about/news/postgresql-18-released-3142/`:

1. PostgreSQL 18 was released on November 19, 2026.
2. AIO subsystem, up to 3× performance improvements when reading from
   storage.
3. "Skip scan" lookups on multicolumn B-tree indexes.

The result carries its own honesty flags, quoted as returned:
`answer_kind: source_attributed_model_draft`, `question_answered: False`,
`quotes_verified: True`, `confidence: Low` — "Source-attributed draft
resting on a single domain (postgresql.org); quotations verified verbatim,
claims not independently fact-checked." One source document retrieved
(5 documents / 3 domains considered, 1 kept). Two source failures noted
(`pulse.support` HTTP 403; a mail-archive link, insufficient topic
overlap). The finding text is IntelX's output as returned; TP2 did not
independently verify the PostgreSQL 18 claims. (Note: one supporting quote
reads "November 19, 2026: PostgreSQL 19 Released!" — a source-side quirk
in the quoted text; the finding statement says 18.)

**F1 is proven fixed live by this dispatch**: the bus posted to the
overridden IntelX address `32.236.185.237:8005` and got a completed real
research receipt. Runs 2–3 never got past the gate or the stale pointer.

### Hop 2 — Memora `store`: FAILED at the 401 gate (F2 still open)

Store payload: the hop-1 findings (key numbers + source + the Low /
single-source caveat), tagged `TASK-P17-03`, `memory_type: observation`,
namespace `memora://friday/general`. Bus receipt: `status: failed`,
latency 4,603.14 ms, error verbatim:

> `HTTP 401: {"detail":"Invalid agent credentials","error":"http_401","message":"Invalid agent credentials","success":false}`

The bus returns HTTP 200 with a failed receipt — the dispatch was
attempted, Memora refused it on credentials. The memory was NOT stored;
nothing in this trace claims otherwise. This is the same gate as run 2
(F2): the bus sends `x-api-key` only, and Memora resolves the expected key
by `X-Agent-Name` (`Memora/apps/api/dependencies.py:356`). No bypass
attempted; no key value read, printed, logged, or stored.

### Hop 3 — Memora `query`: FAILED at the 401 gate (same)

Query (verbatim): `PostgreSQL 18 TASK-P17-03`, `limit: 3`. Bus receipt:
`status: failed`, latency 3,602.06 ms, same 401 error verbatim. No recall
was possible; the Inference hop therefore reasoned over the hop outcomes
passed directly in its prompt (stated there), not over a Memora recall.
The recall leg is still missing — now behind the 401 gate alone, no
longer behind a tripped circuit.

### Hop 4 — Inference `reason`: COMPLETED, degenerate content

Prompt: the three hop outcomes above, asking for a 3-sentence verdict.
Bus receipt: `status: completed`, latency 1,099.42 ms. Model:
`openai/gpt-oss-20b` via Groq, `confidence: 0.55`. But the returned text
is a meta-deliberation fragment, not a verdict (verbatim):

> "Need 3 sentences, max 40 words? Instruction says 1-2 sentences max 40
> words. But user asks 3 sentences. Contradiction. As system_architect,
> must follow developer instruction: 1-2 sentences max 40 words. So
> produce 1"

The model tripped over the "exactly 3 sentences" instruction conflicting
with its own 1–2-sentence limit, and produced no verdict. The hop
completed at the bus/receipt level; the content is NOT a verdict and is
not presented as one. Same truncation pattern as runs 2–3, different
trigger. Lesson recorded: do not put a sentence-count instruction that
contradicts the model's own limit in a reason prompt.

### Hop 4b — Inference `reason` (retry, aligned prompt): COMPLETED, verdict returned

Retry with the count conflict removed ("Give a verdict in 1-2
sentences…"). Bus receipt: `status: completed`, latency 1,598.16 ms,
wall 5.29 s. Verdict verbatim (model's, quoted as returned, not
independently verified):

> "The hop failures mean the fleet cannot ingest or retrieve data from
> Memora, breaking the end-to-end pipeline. The owner should verify and
> renew the Memora API credentials, then re-run the integration to confirm
> successful authentication."

Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`. The "verify and
renew the Memora API credentials" suggestion is the model's, not an
established fix path — F2 credential provisioning is a coordinator-owned
item (carried to WATCH390).

### Back at FRIDAY — dispatch-records report (post-trace, 13:34:48Z)

`GET /api/v1/dispatch/records/report`: `total: 7, completed: 5, failed: 2,
by_agent: {IntelX: 3, Memora: 2, Inference: 2}` — exactly +5 on the
pre-run baseline of 2 (all five run-4 dispatches recorded). Engine report
(`GET /api/v1/dispatch/report`): `total_dispatches: 7, completed: 5,
failed: 2, success_rate_pct: 71.4, engine_status: operational,
circuit_open: 0`. All five receipts re-read from the store
(`/dispatch/receipts/{task_id}`) and match the send responses exactly
(task id, status, latency, result/error).

Post-trace circuit state (`GET /api/v1/dispatch/agents`, re-read after a
first read returned empty — bridge flake, retried): all 9 CLOSED.
Memora `consecutive_failures: 2` (hops 2–3), `circuit_open: false` —
**one more Memora failure re-trips the Memora circuit**. IntelX `0`
failures, `last_success: 1796045344.7080019` (hop 1). Inference `0`
failures, `last_success: true`.

## 5. Verdict + five states

**Acceptance NOT met — 2 of 4 hops completed.** Run 4 reached an agent on
3 of 4 hops (IntelX ✓, Memora store ✗401, Memora query ✗401, Inference ✓)
and completed 2 of 4 (hop 1 + hop 4; hop 4b is a retry of hop 4). Progress
vs run 3 (0/4 reached an agent, 1/4 completed): the chain moved from
gate-refusals back to agent-level outcomes — hop 1 now genuinely works,
and hops 2–3 fail at a real agent (the 401 gate) instead of at the bus
gate. But the chain is still not end-to-end: nothing was stored, nothing
was recalled, so the Inference hop reasoned over passed-in outcomes, not
over recalled facts.

What is DONE in this task:

- Written reset procedure with rollback: FILED (§1 above, commit
  `f6365ed5`, before any reset).
- Controlled circuit reset: EXECUTED (§3, IntelX + Memora, 200 +
  `circuit_reset: true`, verified-closed after each). Pre-state was
  already closed (17:35:40 restart), so the reset was a verification
  pass; the restart is recorded as the clearing event with PID/start-time
  evidence.
- Run 4: EXECUTED with per-hop evidence (§4, all five receipts re-read
  and matched).

What remains (not TP2's to self-assign):

- **F2 — Memora 401 gate: the SOLE remaining blocker for 4/4.** F1 is
  fixed and proven; F3 (tripped circuits) is cleared. Until the Memora
  credential provisioning lands, any Memora dispatch fails at the gate —
  and one more Memora failure re-trips the Memora circuit (now 2/3).
  The next run-5 attempt should wait for F2, or it will re-trip Memora
  on its first store hop. Coordinator call (carried to WATCH390).
- **F1 authorship note:** the 17:33:35 pre-restart agent-state GETs, the
  17:35:40 stop + start, the env overrides, and the two post-restart
  IntelX completions (last success 12:45:36Z) were done by an unknown hand
  — consistent with TP13's P15-04 checkpoint-2 F1 leg, but NOT established
  by this trace. #2645 itself is HOLD (M10 NOT VERIFIED, CI red) per
  WATCH389, so the deployed fix and the open PR are in different states;
  that gap is the coordinator's, not this task's. No claim is made about
  who did it or whether it was cleared.

Five states: implemented YES (procedure + reset + run 4) / tested NO
(paired verification owed, same hour) / merged NO / deployed N/A /
production-verified NO (acceptance not met — 2/4 hops).

## 6. Provenance — clearance, commands, outputs

- Transport: FRIDAY Bridge MCP `run_shell` (Server 1, read-only probes
  plus the two POST resets and the five bus dispatches that are the task
  itself; no server-side files written except `/tmp/p1703_hop*.json` +
  `/tmp/p1703_hop1.sh` + `/tmp/p1703_hop1.done`, server scratch, not
  committed). Standing clearance 7200564540 (own-task live verification
  pre-cleared). No server move, no restart, no config change, no
  live-money or destructive step was taken by TP2 this run. The 17:35:40
  restart and the env overrides pre-date TP2's claim and were done by an
  unknown hand (see §5).
- No key value was read, printed, logged, or stored. Env inspection was
  limited to `*_URL` vars (infrastructure addresses) via targeted grep;
  the 401 responses are the bus's/agents' own replies, quoted verbatim.
- Exact calls (Server 1, `curl` to FRIDAY `:10000`):
  - Baseline: `GET /api/v1/dispatch/agents`, `GET
    /api/v1/dispatch/records/report`, `GET /api/v1/dispatch/report`,
    `systemctl show FRIDAY.service`.
  - Reset: `POST /api/v1/dispatch/agents/IntelX/reset` → 200 (4.595 s);
    `POST /api/v1/dispatch/agents/Memora/reset` → 200 (0.077 s); verify
    GETs after each.
  - Hop 1 (backgrounded): `POST
    /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
    body `{"topic":"PostgreSQL 18 release version release date key
    performance improvements"}` → `disp_f4639560380a`, completed,
    42,507.88 ms bus latency, 48.41 s wall.
  - Hop 2: `POST /api/v1/dispatch/send?agent=Memora&action=store&timeout_sec=40`
    body `{"content":"TASK-P17-03 run 4 hop 1 COMPLETED: ...","memory_type":"observation","namespace":"memora://friday/general","tags":["TASK-P17-03","p1703-20261130T1328Z","intelx","dispatch-bus"]}`
    → `disp_2ba29f21207b`, failed 401, 4,603.14 ms, 9.01 s wall.
  - Hop 3: `POST /api/v1/dispatch/send?agent=Memora&action=query&timeout_sec=40`
    body `{"query":"PostgreSQL 18 TASK-P17-03","limit":3}` →
    `disp_66d001c43bc3`, failed 401, 3,602.06 ms, 7.88 s wall.
  - Hop 4: `POST /api/v1/dispatch/send?agent=Inference&action=reason&timeout_sec=60`
    body `{"prompt":"TASK-P17-03 run 4 trace ... 3-sentence verdict ..."}` →
    `disp_54808f391c6d`, completed (degenerate content), 1,099.42 ms,
    1.20 s wall.
  - Hop 4b (retry): same endpoint, prompt without the sentence-count
    conflict → `disp_02e7e8e97e1e`, completed with verdict, 1,598.16 ms,
    5.29 s wall.
  - Post-trace: `GET /api/v1/dispatch/agents` (twice — first read returned
    empty, bridge flake, retried), `GET /api/v1/dispatch/records/report`,
    `GET /api/v1/dispatch/report`, `GET /api/v1/dispatch/receipts/{5 ids}`.
- Repo: branch `musetp2/task-p17-03` from live main `9d9065c6`; commit 1
  (procedure + pre-reset state) `f6365ed57b62ff08b44dc456b9e20852cf4186a0`,
  blob `668d92617ff2df62b5920ffafe5c18def6a3bce1`, verified by read-back
  (local hash-object == remote blob, branch head == commit).
- Standing orders read this run: repo refreshed (main `9d9065c6`), board
  read (all 9 muse_tp2 records MERGED; P17-03 rides board PR #2650),
  hub #2451 read through comment 7279368795 + WATCH389 (7279341407) in
  full. No TP2 verdict duty this run (#2639 re-confirm is M15's per
  WATCH389).

