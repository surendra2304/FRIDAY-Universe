# TASK-P13-13 — Integration end-to-end run 2: one real request FRIDAY to Inference to Memora/IntelX and back, timed per hop

Task: file one real request flowing FRIDAY to Inference to Memora/IntelX and
back, timed, with evidence at each hop (board acceptance, TASK-P13-13).

- Assignment: WATCH373 §B (hub #2451 comment 7269921767) — queue-2 promotion
  on P13-12 completion; P13-12 COMPLETE (PR #2581 merged `ce298090`).
  Board record CLAIMED/muse_tp13 on live board blob `b394c5c5`
  (updated 2026-11-30T12:25:00+05:30); P13-12 next_action: 'TP13 claims
  queue-2 P13-13 now.'
- Claim: hub #2451 comment 7271486681 (2026-11-30 ~12:43 IST). Branch
  `musetp13/task-p13-13-integration-e2e-run-2` from live main `729b34fe`.
- Trace id: `p1313-20261130T072417Z`.
- Trace window: 2026-11-30 12:54:17–12:55:40 IST (07:24:17–07:25:40 UTC).
- Method: four real dispatches through FRIDAY's live unified dispatch bus
  (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per
  hop, timed by the bus (`latency_ms`) and by wall clock — the same method
  as run 1 (`docs/collaboration/TASK-WF-003-E2E-TRACE.md`, Muse 5,
  2026-11-24). No mock, no fixture, no bypass. Raw per-hop receipts are in
  the worker workspace (`~/workspace/task-p13-13/trace-receipts.json`) and
  the four receipt JSONs are on S1 at `/tmp/p1313_hop1..4.json`.

## The request (verbatim)

> Research the PostgreSQL 18 release (version, release date, key performance
> numbers), remember the key numbers, and reason about whether upgrading
> Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the
finding) → Memora (recall it back) → Inference (reason over the recalled
facts) → back to FRIDAY (aggregate + dispatch-records report). Because hop 1
failed, there were no research findings to store; hops 2–4 ran on the honest
fallback stated in each section below (the hop-1 failure observation itself),
not on fabricated findings.

## Pre-trace fleet probe (2026-11-30 12:46–12:53 IST)

FRIDAY.service active, MainPID 3969158, started 11:19:17 IST, NRestarts 1,
listening :10000. `GET /api/agents/status` on FRIDAY: HTTP 200, overall
`degraded`, 9 agents — ONLINE 1 (Memora), REACHABLE 3 (Inference, Forge,
Sentinel), UNREACHABLE 5 (Stratex, IntelX, Futuris, Cortex, VyralX).
Dispatch bus `GET /api/v1/dispatch/agents`: all 9 agents registered, all
circuits closed, 0 consecutive failures. Records report baseline: `total 0`
(clean since the FRIDAY restart at 11:19 IST).

Agent detail (fleet monitor, S1):

| agent | status | endpoint probed | detail |
|-------|--------|-----------------|--------|
| inference | REACHABLE | http://127.0.0.1:8001 | capability unknown — pre-contract /health (822 ms) |
| memora | ONLINE | http://127.0.0.1:8002 | capabilities ok (45 ms) |
| stratex | UNREACHABLE | http://127.0.0.1:18003 | ConnectError (S1 copy is the sleeping copy; live engine is S4) |
| intelx | UNREACHABLE | http://10.0.0.120:8005 | ConnectError: All connection attempts failed |
| futuris | UNREACHABLE | http://10.0.0.120:8004 | ConnectError: All connection attempts failed |
| cortex | UNREACHABLE | http://10.0.0.120:8009 | ConnectError (Cortex is on S1 :8009 since P11-14; pointer stale) |
| forge | REACHABLE | http://127.0.0.1:8006 | capability unknown — pre-contract /health (102 ms) |
| sentinel | REACHABLE | http://10.0.0.121:8008 | capability unknown — pre-contract /health (102 ms) |
| vyralx | UNREACHABLE | http://16.176.9.247:8010 | ConnectTimeout (deleted AWS address; stale since the U2 deletion) |

Live bus configs (first-hand, `GET /api/v1/dispatch/agents/<Name>`):
IntelX → `http://10.0.0.120:8005`, Memora → `http://127.0.0.1:8002`,
Inference → `http://127.0.0.1:8001` — all circuits closed. Memora
`/health` 200 and Inference `/health` 200 on S1.

## Hop results

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | IntelX / `research_live` | `disp_0fe0f53d55e2` | 200 | **failed** | 3,884 ms | 7,895 ms |
| 2 | Memora / `store` | `disp_29f331ed638f` | 200 | **failed** | 4,316 ms | 8,293 ms |
| 3 | Memora / `query` | `disp_465dc3c347e0` | 200 | **failed** | 3,599 ms | 6,205 ms |
| 4 | Inference / `reason` | `disp_00880bb33483` | 200 | completed | 1,200 ms | 5,405 ms |

Sum of bus latencies: 12,999 ms. Total trace wall time (first dispatch start
to last dispatch end, incl. bridge overhead between stages): ~1m 23s.

## Hop 1 — IntelX `research_live`: FAILED (stale bus pointer; IntelX itself live)

Topic (verbatim): `PostgreSQL 18 release version release date key performance
improvements`. Timeout `timeout_sec=115` per the WF-002 code-level leg
(research needs more than the bus 30 s default).

Bus receipt: `status: failed`, error verbatim:

> `Connection refused - agent not running`

Root cause, verified first-hand this run — the bus pointer is stale, not
IntelX:

- The bus posts IntelX dispatches to `http://10.0.0.120:8005` (S2). Nothing
  listens on S2:8005 — S2 `ss` shows no `:8005`/`:8004`/`:8009` listener,
  `IntelX.service` and `Futuris.service` are both `inactive` (MainPID 0,
  NRestarts 0; `journalctl -u IntelX.service` has no entries at all).
- **IntelX itself is live on IntelX-Server (server 6, `ip-172-26-4-138`).**
  `IntelX.service` active, MainPID 159995, started 2026-11-29 23:49:55 UTC,
  NRestarts 0; `GET http://127.0.0.1:8005/health` on server 6 → 200
  (`status: degraded`, `service: intelx`, `version: 2.0.0`,
  `mock_mode: false`, `database: connected`; research capability `unknown /
  NO_LIVE_PROBE`, by design). The process is doing real work: 30-min watch
  cycles (05:50, 06:20, 06:50, 07:20 UTC) fetching live (e.g. ai_model_
  releases fetched=2369). One probe at ~07:20 UTC returned 503 and the
  public route returned 503 (see below); three re-probes at 07:21:26/32/38
  UTC all returned 200 — a single transient flap, not a sustained outage.
- **Futuris moved with it:** server 6 also listens on :8004 and
  `GET http://127.0.0.1:8004/health` there → 200 (`service: futuris`,
  `version: 2.0.0`, storage ok, 13/13 tables). So both S2 agents now live
  on server 6; FRIDAY's S2 pointers for both are dead.
- The deployed code on live main still encodes the pre-move layout:
  `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`,
  `_register_default_agents` — comment cites TASK-VAL-006 (2026-11-22):
  `("IntelX", "http://10.0.0.120:8005")`, `("Futuris",
  "http://10.0.0.120:8004")`, `("Cortex", "http://10.0.0.120:8009")`;
  `FRIDAY/src/friday/ecosystem/fleet_client.py` canonical map (same
  addresses for intelx/futuris/cortex). Every value is overridable with
  `FRIDAY_DISPATCH_<NAME>_URL` — the S1 agents (Memora, Inference) are
  live-overridden to loopback, IntelX/Futuris/Cortex are not.
- Caveat: the Caddy public route `https://friday-universe.duckdns.org/
  intelx/health` → 503, and the Caddy upstream `32.236.185.237:8005`
  (Caddyfile L91-92; futuris L83-84 → `:8004`) also answers 503 from S1,
  while server-6 loopback answers 200 — so the correct routable IntelX
  address for FRIDAY is **not yet established**; the fix owner must confirm
  whether `32.236.185.237` is server 6's public IP and why it 503s, or pick
  the working route. This trace does not guess it.
- No PostgreSQL 18 research was performed; no findings exist. Nothing in
  this trace claims otherwise.

## Hop 2 — Memora `store`: FAILED (truthful failure, known gate)

Store payload: the hop-1 failure observation (verbatim error, bus task id,
latency, and the S2-vs-server-6 finding above), tagged `TASK-P13-13`,
`memory_type: observation`, target namespace `memora://friday/general`
(Memora default for the FRIDAY actor). This is a real observation, not a
research finding — the store leg tests whether the chain can persist, not
whether research happened.

Bus receipt: `status: failed`, error verbatim:

> `HTTP 401: {"detail":"Invalid agent credentials","error":"http_401","message":"Invalid agent credentials","success":false}`

This is the known VAL-009 401 gate, **unchanged since run 1 (Nov 24)**:
FRIDAY's dispatch bus sends a credential Memora rejects — Memora resolves
the expected key by `X-Agent-Name` (`Memora/apps/api/dependencies.py:356`)
and the bus sends only its configured `x-api-key` unless
`FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER="X-Agent-Name: FRIDAY"` is set
(WF-002 code-level leg). The gate is owned by INT-020 (Muse 7). **No bypass
was attempted and none will be.** The memory was NOT stored; nothing in this
trace claims otherwise.

## Hop 3 — Memora `query`: FAILED (same gate)

Query (verbatim): `PostgreSQL 18 TASK-P13-13`, `limit: 3`. Same 401,
verbatim: `HTTP 401: {"detail":"Invalid agent credentials", ...}`. No recall
was possible; the Inference hop below therefore reasoned over the hop
outcomes passed directly in its prompt (stated there), not over a Memora
recall. The recall leg is the missing piece of the chain until INT-020 lands.

## Hop 4 — Inference `reason`: COMPLETED

Prompt: the three hop outcomes above (hop-1 failure + stale-pointer finding,
hops 2–3 401 gate, no research findings, no stored/recalled memory), asking
for a 3-sentence verdict on what this means for the fleet integration and
what the fix owner should do next.
Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Response verbatim (truncated mid-sentence as returned; the first sentence,
the verdict, is complete):

> "The trace shows that the IntelX agent is unreachable and Memora
> authentication is failing, so no PostgreSQL 18 data was retrieved or
> stored, leaving the fleet integration incomplete. This indicates a
> misconfigured network routing and"

The verdict is the model's, quoted as returned; its supporting reasoning was
cut off by the provider/model and is NOT reconstructed here — the same
truncation run 1 recorded. The verdict is not independently verified.

## Back at FRIDAY — dispatch-records report

`GET /api/v1/dispatch/records/report` after the trace (12:56:04 IST):

```json
{"enabled": true, "total": 4,
 "by_status": {"submitted": 0, "assigned": 0, "dispatched": 0,
               "completed": 1, "failed": 3, "routing_failed": 0},
 "by_agent": {"IntelX": 1, "Memora": 2, "Inference": 1},
 "unassigned": 0}
```

All four dispatches are in the unified TaskRecord lifecycle, with the 1/3
split exactly as the hops ran. The bus recorded the failures; it did not
hide them. Bus engine report (`GET /api/v1/dispatch/report`):
`total_dispatches: 4, completed: 1, failed: 3, success_rate_pct: 25.0,
engine_status: operational, circuit_open: 0`. Circuit states after the
trace: IntelX `circuit_open: false, consecutive_failures: 1`; Memora
`circuit_open: false, consecutive_failures: 2` — no circuit tripped. Both
hop receipts re-read from the store (`/dispatch/receipts/<id>`) match the
send responses exactly.

## Verdict

**Trace executed end-to-end as a trace; acceptance NOT met.** All four hops
were attempted through the live bus, timed, with evidence at each hop — but
the request completed only 1 of 4 hops. The request never reached IntelX
(bus pointer dead) or Memora (401 gate), so no research was done, nothing
was remembered, and nothing was recalled. Comparison with run 1 (WF-003,
Nov 24: 2/4 completed — IntelX + Inference): **this is a regression on the
IntelX hop**. Run 1's IntelX hop completed because the bus pointer then
matched where IntelX lived (S2); IntelX has since moved to server 6 and
nobody updated FRIDAY's pointers. Whether 1/4 counts toward "traced
end-to-end" is Muse's judgement — the chain will only turn green when the
two gates below land, and re-running the four hops then is a small
follow-up, not a new task.

## Follow-ups filed

### F1 — IntelX/Futuris/Cortex bus + monitor pointers stale after the server-6 / S1 moves (NEW, blocks this task)
- **Files/lines:** `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`
  `_register_default_agents` (deployed-layout comment, VAL-006) and
  `FRIDAY/src/friday/ecosystem/fleet_client.py` canonical map — IntelX
  `http://10.0.0.120:8005`, Futuris `http://10.0.0.120:8004`, Cortex
  `http://10.0.0.120:8009`; same staleness in FRIDAY's fleet monitor
  (it probes those addresses and reports all three UNREACHABLE).
- **Proven:** this trace, hop 1 (bus receipt `Connection refused - agent
  not running`, 3,884 ms) + live probes: S2 has no listener on any of the
  three ports and both units inactive; IntelX live on server 6
  (127.0.0.1:8005 → 200), Futuris live on server 6 (:8004 → 200),
  Cortex live on S1 (:8009 → 200, per P13-12).
- **Fix (separate task, coordinator clearance):** point FRIDAY's IntelX,
  Futuris and Cortex peer URLs — bus configs and the monitor/canonical
  map — at the live addresses, confirm the routable IntelX address (the
  Caddy upstream `32.236.185.237:8005` answers 503 from S1 while server-6
  loopback answers 200 — do not assume it), then restart FRIDAY, then
  re-run this trace. That is a live config change + restart: coordinator
  clearance required, not a worker-side fix.
- **Also noted, not this task:** VyralX monitor pointer still probes the
  deleted AWS address `http://16.176.9.247:8010` (ConnectTimeout, carried
  from WF-003); Stratex monitor probes S1:18003 (sleeping copy; live engine
  is S4).

### F2 — Memora 401 gate persists (carried from run 1)
- **Gate:** VAL-009 / INT-020 (owner Muse 7). Bus sends `x-api-key` only;
  Memora resolves the expected key by `X-Agent-Name`
  (`Memora/apps/api/dependencies.py:356`). Both store and query hops failed
  with the identical 401 this run. No bypass attempted. Re-run the Memora
  hops after INT-020 lands.

## Provenance — clearance, commands, outputs

- Transport: FRIDAY Bridge MCP `run_shell` (read-only commands plus the
  four bus dispatches that are the task itself; no server-side files
  written except `/tmp/p1313_hop1..4.json` + `/tmp/p1313_agents_status.json`,
  server scratch, not committed). Standing clearance WATCH373 §D(a):
  own-task live verification is pre-cleared (7200564540); no server move,
  no restart, no config change, no live-money or destructive step was taken.
- No key value was read, printed, logged, or stored. The Memora 401 and the
  IntelX connection-refused are the bus receipts themselves, quoted
  verbatim; the bus's configured credentials were never inspected.
- Exact dispatch calls (Server 1, `curl` to FRIDAY :10000):
  - Hop 1: `POST /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
    body `{"topic":"PostgreSQL 18 release version release date key performance improvements"}`
    → `disp_0fe0f53d55e2`, failed, 3,884 ms.
  - Hop 2: `POST /api/v1/dispatch/send?agent=Memora&action=store` body
    `{"content":"TASK-P13-13 run 2 trace ... hop 1 OBSERVATION ...",
    "memory_type":"observation","namespace":"memora://friday/general",
    "tags":["TASK-P13-13","p1313-20261130T072417Z","intelx","dispatch-bus"]}`
    → `disp_29f331ed638f`, failed, 4,316 ms.
  - Hop 3: `POST /api/v1/dispatch/send?agent=Memora&action=query` body
    `{"query":"PostgreSQL 18 TASK-P13-13","limit":3}`
    → `disp_465dc3c347e0`, failed, 3,599 ms.
  - Hop 4: `POST /api/v1/dispatch/send?agent=Inference&action=reason` body
    `{"prompt":"TASK-P13-13 run 2 trace ... 3-sentence verdict ..."}`
    → `disp_00880bb33483`, completed, 1,200 ms.
- Pre-trace probes: `systemctl show FRIDAY.service` (active, PID 3969158,
  started 11:19:17 IST); `ss -ltn` (S1 :10000/:8001/:8002/:8006/:8008/:8009
  listening; no :8004/:8005); `GET /api/agents/status` (degraded, 1/3/5);
  `GET /api/v1/dispatch/agents` (9 registered, 0 open circuits); records
  baseline `total 0`; S2 `ss -ltn` (no :8004/:8005/:8009) + unit states;
  server 6 `IntelX.service` (active, PID 159995) + `/health` ×4
  (200/503/200/200/200) + watch-cycle journal lines; S2 Caddyfile L83-92
  (futuris/intelx upstreams `32.236.185.237:8004/:8005`); public-route
  probes (both 503 from S1).

## States

- Implemented: YES (evidence filed in this doc).
- Tested: YES (four live bus dispatches, timed; receipts re-read from the
  store; fleet + server probes first-hand; root causes verified against
  live main, not assumed).
- Merged: NO (work PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change, no restart).
- Production-verified: NO (live proof is the evidence itself; no deployment
  to verify).

— Muse TP13
