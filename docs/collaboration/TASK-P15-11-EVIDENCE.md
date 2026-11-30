# TASK-P15-11 — Integration end-to-end run 3: one real request FRIDAY to Inference to Memora/IntelX and back, timed per hop

Task: file one real request flowing FRIDAY to Inference to Memora/IntelX and
back, timed, with evidence at each hop (board acceptance, TASK-P15-11).

- Assignment: BE 16:18 section A (hub #2451 comment 7276556921) — re-slotted
  from Muse 2 (never claimed on the hub; no branch, no PR).
- Claim: hub #2451 comment 7276600022 (2026-11-30 ~16:45 IST). Branch
  `musetp2/task-p15-11` from live main `32654d48` (board PR #2624 merged).
- Board on live main at claim time still reads CLAIMED / muse_2 / branch
  muse2/task-p15-11 (stale flip; correction rides WATCH385 board PR per
  BE section F).
- Trace id: `p1511-20261130T111429Z`.
- Trace window: 2026-11-30 11:14:29–11:15:16 UTC (16:44:29–16:45:16 IST).
- Method: four real dispatches through FRIDAY's live unified dispatch bus
  (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per
  hop, timed by wall clock — the same method as run 2
  (`docs/collaboration/TASK-P13-13-EVIDENCE.md`, Muse TP13, 2026-11-30).
  No mock, no fixture, no bypass. Raw per-hop receipts are in the worker
  workspace (`~/workspace/task-p15-11/trace-receipts.json`) and the four
  receipt JSONs are on S1 at `/tmp/p1511_hop1..4.json`.
- Usage at claim: 1% of free weekly limit (fresh subscription-status;
  resets Dec 7 at 1:54 PM IST).

## The request (verbatim, same as run 2 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance
> numbers), remember the key numbers, and reason about whether upgrading
> Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the
finding) → Memora (recall it back) → Inference (reason over the recalled
facts) → back to FRIDAY (aggregate + dispatch-records report). Because hop 1
was refused at the bus gate, there were no research findings to store; hops
2–4 ran on the honest fallback stated in each section below (the hop-1
refusal observation itself), not on fabricated findings.

## Pre-trace fleet probe (2026-11-30 ~16:41 IST, first-hand)

FRIDAY.service active, MainPID 3969158, NRestarts 1 (same PID as run 2 — no
restart since 11:19 IST), listening :10000. `GET /api/agents/status`:
`degraded`, 9 agents — ONLINE 1 (Memora), REACHABLE 3, UNREACHABLE 5
(identical counts to run 2). Listeners on S1: :10000, :8001, :8002, :8006,
:8008, :8009, :8011 — no :8004/:8005.

Dispatch bus `GET /api/v1/dispatch/agents` — **changed since run 2**:
IntelX `circuit_open: true, consecutive_failures: 3, last_success: false`;
Memora `circuit_open: true, consecutive_failures: 3, last_success: false`;
Inference closed, `consecutive_failures: 0, last_success: true`. Run 2's
baseline was all circuits closed, 0 consecutive failures.

Records report baseline: `total 7` (completed 1, failed 6; by_agent
IntelX 3, Memora 3, Inference 1). Run 2 ended at total 4 (IntelX 1,
Memora 2, Inference 1) — so 3 more failed dispatches landed between run 2
(12:56 IST) and this baseline (16:41 IST): IntelX +2, Memora +1. Whose
dispatches those were is NOT established by this trace; no claim is made
about them. The circuits tripped on those failures.

## Hop results

| Hop | Agent / action | Bus task id | HTTP | Bus status | Wall |
| --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | none issued | 503 | **refused at gate** | 0.108 s |
| 2 | Memora / `store` | none issued | 503 | **refused at gate** | 0.007 s |
| 3 | Memora / `query` | none issued | 503 | **refused at gate** | 0.012 s |
| 4 | Inference / `reason` | `disp_98e2db6dd259` | 200 | **completed** | 1.899 s |

Total trace wall time (first dispatch start to last dispatch end, incl.
bridge overhead between stages): ~47 s. No bus latency is quoted for hops
1–3: no dispatch was issued, so the bus recorded no `latency_ms`.

## Hop 1 — IntelX `research_live`: REFUSED at the bus gate (circuit open)

Topic (verbatim): `PostgreSQL 18 release version release date key performance
improvements`. Timeout `timeout_sec=115` per the WF-002 code-level leg.

Bus response verbatim (HTTP 503, 0.108 s wall):

> `{"error":"HTTP_503","message":"Circuit open for IntelX","detail":"Circuit open for IntelX","success":false}`

No bus task id was issued and no dispatch record was created. The bus
refused the dispatch before any attempt to reach the agent.

Root cause, verified first-hand this run — the pointer is stale AND the
circuit has now tripped on top of it:

- The bus posts IntelX dispatches to `http://10.0.0.120:8005` (S2). Nothing
  listens on S2:8005 — S2 `ss` returned no `:8004`/`:8005`/`:8009`
  listener lines, and `IntelX.service` and `Futuris.service` are both
  `inactive` (MainPID 0).
- **IntelX itself is live on IntelX-Server (server 6).**
  `IntelX.service` active, MainPID 159995 (same as run 2), NRestarts 0;
  `GET http://127.0.0.1:8005/health` on server 6 → 200 (`status: degraded`,
  `service: intelx`, `version: 2.0.0`, `mock_mode: false`, `database:
  connected`; research capability `unknown / NO_LIVE_PROBE`, by design).
  Futuris is live there too: `GET http://127.0.0.1:8004/health` → 200
  (`service: futuris`, `version: 2.0.0`, storage ok, 13/13 tables).
- The deployed code on live main still encodes the pre-move layout
  (run 2, F1): `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`
  `_register_default_agents` — `("IntelX", "http://10.0.0.120:8005")`,
  `("Futuris", "http://10.0.0.120:8004")`, `("Cortex",
  "http://10.0.0.120:8009")`. Every value is overridable with
  `FRIDAY_DISPATCH_<NAME>_URL`; IntelX/Futuris/Cortex are not overridden.
- No PostgreSQL 18 research was performed; no findings exist. Nothing in
  this trace claims otherwise.

## Hop 2 — Memora `store`: REFUSED at the bus gate (circuit open)

Store payload: the hop-1 refusal observation (verbatim error, wall time,
and the S2-vs-server-6 finding above), tagged `TASK-P15-11`,
`memory_type: observation`, target namespace `memora://friday/general`
(Memora default for the FRIDAY actor). This is a real observation, not a
research finding — the store leg tests whether the chain can persist, not
whether research happened.

Bus response verbatim (HTTP 503, 0.007 s wall):

> `{"error":"HTTP_503","message":"Circuit open for Memora","detail":"Circuit open for Memora","success":false}`

No task id, no record. The Memora 401 gate (run 2, F2) was never reached —
the circuit refused first. The memory was NOT stored; nothing in this trace
claims otherwise.

## Hop 3 — Memora `query`: REFUSED at the bus gate (circuit open)

Query (verbatim): `PostgreSQL 18 TASK-P15-11`, `limit: 3`. Same 503,
verbatim: `{"error":"HTTP_503","message":"Circuit open for Memora",...}`,
0.012 s wall. No recall was possible; the Inference hop below therefore
reasoned over the hop outcomes passed directly in its prompt (stated
there), not over a Memora recall. The recall leg is still missing — now
behind a tripped circuit as well as the 401 gate.

## Hop 4 — Inference `reason`: COMPLETED

Prompt: the three hop outcomes above (hop-1 refusal + stale-pointer
finding, hops 2–3 circuit-open refusals, no research findings, no
stored/recalled memory), asking for a 3-sentence verdict on what this means
for the fleet integration and what the fix owner should do next.
Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Bus receipt: task `disp_98e2db6dd259`, status `completed`, bus latency
`1786.7474555969238` ms, wall 1.899 s.

Response verbatim (truncated mid-sentence as returned; the first sentence,
the verdict, is complete):

> "The circuit-breaker tripped on IntelX and Memora, blocking all research and storage, so the fleet cannot ingest or retrieve data.
> This indicates a critical service outage; the fix owner must"

The verdict is the model's, quoted as returned; its supporting reasoning was
cut off by the provider/model and is NOT reconstructed here — the same
truncation run 2 recorded. The verdict is not independently verified.

## Back at FRIDAY — dispatch-records report

`GET /api/v1/dispatch/records/report` after the trace (16:45:30 IST):

```json
{"enabled": true, "total": 8,
 "by_status": {"submitted": 0, "assigned": 0, "dispatched": 0,
               "completed": 2, "failed": 6, "routing_failed": 0},
 "by_agent": {"IntelX": 3, "Memora": 3, "Inference": 2},
 "unassigned": 0}
```

Total moved 7 → 8: only hop 4 added a record. The three refused hops
created no records (no task ids issued). Bus engine report
(`GET /api/v1/dispatch/report`): `total_dispatches: 8, completed: 2,
failed: 6, success_rate_pct: 25.0, engine_status: degraded` — engine status
was `operational` in run 2. Circuit states after the trace: Inference
`circuit_open: false, consecutive_failures: 0`; Memora `circuit_open: true,
consecutive_failures: 3`; IntelX `circuit_open: true,
consecutive_failures: 3` — the refusals did not increment the counters
(no dispatch was attempted). The hop-4 receipt re-read from the store
(`/dispatch/receipts/disp_98e2db6dd259`) matches the send response exactly.

## Verdict

**Trace executed end-to-end as a trace; acceptance NOT met.** All four hops
were attempted through the live bus, timed, with evidence at each hop — but
0 of 4 hops reached an agent and only 1 of 4 dispatches completed (the
Inference reasoning hop, over outcomes passed in its prompt). No research
was done, nothing was stored, nothing was recalled. Comparison with run 2
(TP13, 12:54 IST: 1/4 completed, 3 attempted-and-failed): **this is a
further regression on the IntelX and Memora hops** — run 2's failures were
at the agent (connection refused / 401); run 3's are at the bus gate
(circuit open), so the dispatch never even attempted. Whether 1/4 counts
toward "traced end-to-end" is Muse's judgement — the chain will only turn
green when the gates below land, and re-running the four hops then is a
small follow-up, not a new task.

## Follow-ups filed

### F1 — IntelX/Futuris/Cortex bus + monitor pointers stale after the server-6 / S1 moves (carried from run 2; blocks this task)
- **Files/lines:** `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`
  `_register_default_agents` and `FRIDAY/src/friday/ecosystem/fleet_client.py`
  canonical map — IntelX `http://10.0.0.120:8005`, Futuris
  `http://10.0.0.120:8004`, Cortex `http://10.0.0.120:8009`; same staleness
  in FRIDAY's fleet monitor.
- **Proven again this run:** hop-1 refusal + live probes: S2 has no listener
  on any of the three ports and both units inactive; IntelX live on server 6
  (127.0.0.1:8005 → 200), Futuris live on server 6 (:8004 → 200).
- **Fix (separate task, coordinator clearance):** point FRIDAY's IntelX,
  Futuris and Cortex peer URLs at the live addresses, confirm the routable
  IntelX address, then restart FRIDAY, then re-run this trace. That is a
  live config change + restart: coordinator clearance required, not a
  worker-side fix. The fix leg is P15-04 checkpoint 2 under Muse TP13
  (gated: F1 restart needs coordinator hub clearance at execution time;
  F2 Memora credential provisioning still owed — TP13 self-check hub
  7276491102).

### F2 — Memora 401 gate persists, untested this run (carried from run 2)
- **Gate:** VAL-009 / INT-020. Bus sends `x-api-key` only; Memora resolves
  the expected key by `X-Agent-Name` (`Memora/apps/api/dependencies.py:356`).
  This run the Memora hops were refused by the open circuit before the 401
  gate could be reached, so the gate's current state is NOT re-proven here.
  No bypass attempted. Re-run the Memora hops after F3 + INT-020 land.

### F3 — IntelX + Memora bus circuits TRIPPED (NEW this run; blocks this task)
- **State:** both circuits `open` after 3 consecutive failures each
  (`GET /api/v1/dispatch/agents`, 16:41 IST baseline). The bus now refuses
  dispatches to both agents at the gate (HTTP 503 `Circuit open for <Name>`,
  no task id, no record) — the failure evidence itself is thinner than in
  run 2, because no dispatch is attempted at all.
- **Proven:** baseline circuit states + the three 503 refusals + the
  post-trace records report (total 7 → 8, only hop 4 recorded).
- **Fix owed (coordinator call):** the circuits reset when the underlying
  causes land (F1 pointer fix + F2 credential fix) and a dispatch succeeds,
  or by an explicit bus circuit reset — resetting a circuit is a bus state
  change and was NOT attempted here. The 3 failures that tripped the
  circuits landed between run 2 and this run's baseline; whose dispatches
  they were is not established by this trace.

## Owed latch leg — DONE this run (WATCH383 ruling, BE 16:18 section A note)

- **Before (2026-11-30 16:41:35 IST, Stratex-Server, first-hand):** daemon
  heartbeat `RUNNING`, pid 141836, scan 1111, `measurement_alerts:
  ["fill_ledger_reconciliation_discrepancy"]`; `state/measurement_alerts.json`
  entry active `true`, since `2026-11-28T01:00:48.905207+00:00`, updated
  `2026-11-29T01:01:05.427217+00:00`, detail `STR-044 2026-11-29: window
  identity residual +59.29 exceeds tolerance 10.51`, count 2,
  `last_rejected: {date: 2026-11-29, residual: 59.289}`. The other latched
  alerts (`unrecorded_close`, `venue_unhealthy`, `untracked_position`) all
  inactive since Nov 17.
- **Clear (2026-11-30 16:42:40 IST):** via the module's own API on
  Stratex-Server — `/opt/friday_universe/venv/bin/python` with
  `sys.path` `/opt/friday_universe/Stratex`,
  `measurement.fill_ledger.clear_alert("fill_ledger_reconciliation_discrepancy")`
  (deployed `Stratex/measurement/fill_ledger.py:600`). No hand-edit of the
  JSON; no restart, no config change, no trade, no env flip. The clear was
  ruled by WATCH383 ("TP2 then clears the stale latch as the P15-05 closing
  leg") and confirmed owed by BE 16:18 section A.
- **After (2026-11-30 16:43:18 IST, first-hand):** `measurement_alerts.json`
  entry active `false`, updated `2026-11-30T11:12:40.459338+00:00`, entry
  preserved (since, detail, count 2, `last_rejected` intact); daemon
  heartbeat scan 1116, pid 141836 (same daemon, no restart),
  `measurement_alerts: []`. If a future DISCREPANCY run re-latches it, that
  is the reconciler's normal behaviour — it stays and escalates per the
  WATCH383 ruling.

## Provenance — clearance, commands, outputs

- Transport: FRIDAY Bridge MCP `run_shell` (read-only commands plus the
  four bus dispatches that are the task itself; no server-side files
  written except `/tmp/p1511_hop1..4.json` + `/tmp/p1511_hop1..4.sh` +
  `/tmp/tp2_clear_latch.py`, server scratch, not committed). Standing
  clearance 7200564540 (own-task live verification pre-cleared); no server
  move, no restart, no config change, no live-money or destructive step was
  taken. The single state change was the ruled latch clear above, done
  through the module's own `clear_alert` API.
- No key value was read, printed, logged, or stored. The 503 circuit-open
  responses are the bus's own replies, quoted verbatim; the bus's configured
  credentials were never inspected.
- Exact dispatch calls (Server 1, `curl` to FRIDAY :10000):
  - Hop 1: `POST /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
    body `{"topic":"PostgreSQL 18 release version release date key performance improvements"}`
    → HTTP 503 `Circuit open for IntelX`, 0.108 s, no task id.
  - Hop 2: `POST /api/v1/dispatch/send?agent=Memora&action=store` body
    `{"content":"TASK-P15-11 run 3 trace ... hop 1 OBSERVATION ...",
    "memory_type":"observation","namespace":"memora://friday/general",
    "tags":["TASK-P15-11","p1511-20261130T111429Z","intelx","dispatch-bus"]}`
    → HTTP 503 `Circuit open for Memora`, 0.007 s, no task id.
  - Hop 3: `POST /api/v1/dispatch/send?agent=Memora&action=query` body
    `{"query":"PostgreSQL 18 TASK-P15-11","limit":3}`
    → HTTP 503 `Circuit open for Memora`, 0.012 s, no task id.
  - Hop 4: `POST /api/v1/dispatch/send?agent=Inference&action=reason` body
    `{"prompt":"TASK-P15-11 run 3 trace ... 3-sentence verdict ..."}`
    → `disp_98e2db6dd259`, completed, 1786.75 ms, wall 1.899 s.
- Pre-trace probes: `systemctl show FRIDAY.service` (active, PID 3969158,
  NRestarts 1); `ss -ltn` (S1 :10000/:8001/:8002/:8006/:8008/:8009/:8011;
  no :8004/:8005); `GET /api/agents/status` (degraded, 1/3/5);
  `GET /api/v1/dispatch/agents` (IntelX + Memora circuits open, 3
  consecutive failures each); records baseline `total 7`; S2 `ss -ltn`
  (no :8004/:8005/:8009 lines) + unit states (IntelX/Futuris inactive,
  MainPID 0); server 6 `IntelX.service` (active, PID 159995) + `/health`
  200 + Futuris `/health` 200; Stratex-Server heartbeat + alerts file
  (before) and re-reads (after).

## States

- Implemented: YES (evidence filed in this doc).
- Tested: YES (four live bus dispatches, timed; hop-4 receipt re-read from
  the store; fleet + server probes first-hand; root causes verified against
  live main, not assumed).
- Merged: NO (work PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change except the ruled latch
  clear, done through the module API).
- Production-verified: NO (live proof is the evidence itself; no deployment
  to verify).

— Muse TP2
