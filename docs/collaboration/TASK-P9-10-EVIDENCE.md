# TASK-P9-10 — Integration end-to-end: evidence

Task: one real request flowing FRIDAY → Inference → Memora/IntelX and back,
timed, with evidence at each hop. Board record: CLAIMED / muse_tp2 (WATCH346
board PR #2498, merged 2026-11-30 00:14:36 IST; live main blob 9563f2a9).
Branch: `musetp2/task-p9-10-integration-e2e`.

## Leg 1 — hop map + live end-to-end dispatch (2026-11-30 ~00:24–00:28 IST)

All probes read-only unless stated; bridge init 200, FRIDAY-Cloud-Engineering-
Bridge v1.30.0. No key store read; no credential value read, printed or stored.

### Hop map (timed, first-hand via bridge run_shell)

| Hop | Endpoint | Result | Time |
|---|---|---|---|
| S1 Inference :8001 /health | Oracle Server 1 (friday-universe-vnic) | 200 | 0.58 s |
| S1 Memora :8002 /health | Oracle Server 1 | 200, status ok | 0.005 s |
| S1 Forge :8006 /health | Oracle Server 1 | 200 | 1.00 s |
| S1 Sentinel :8008 /health | Oracle Server 1 | 000 (5 s timeout; port LISTEN) | 5.00 s |
| S1 Cortex :8009 /health | Oracle Server 1 | 000 (5 s timeout; port LISTEN) | 5.00 s |
| S1 gateway :8765 /health | Oracle Server 1 | 200 | 2.08 s |
| S3 FRIDAY api :10000 /health | FRIDAY-Server (friday-server) | 200 | 0.78 s |
| S3 Inference :8001 /health | FRIDAY-Server | 200 | 0.003 s |
| S3 Inference :8001 /ready | FRIDAY-Server | 200 | 0.74 s |
| S3 :8081 /health | FRIDAY-Server | 200 ("OK") | 0.001 s |
| S6 Futuris :8004 /health | IntelX-Server (ip-172-26-4-138) | 503, status degraded | 1.06 s |
| S6 Futuris :8004 /ready | IntelX-Server | 200 | 1.84 s |
| S6 IntelX :8005 /health | IntelX-Server | 503, status degraded | 2.33 s |

Services active/running: S3 FRIDAY.service, FRIDAY-Voice.service,
Inference.service; S6 Futuris.service, IntelX.service; S1 Memora.service
active (S1 Inference.service inactive — S1 :8001 still answers 200, same
Inference build v2.0.0 as S3).

Memora :8002 /health body (00:24:39 IST): status ok; memory_store ok
(SELECT 1 succeeded); event_store ok (oracle backend); vector_search ok
(oracle_23ai_native_vector available); no circuit breaker open; storage
oracle. Live Memora store is Oracle ADB #1 (per REL-137).

S6 /health 503s are "degraded", not down: Futuris :8004 storage ok (13/13
tables present, DB round-trip ok), forecasting capability "unknown"
(NO_MODEL_PROBE); IntelX :8005 database "connected" (SELECT 1 / SELECT 1
FROM DUAL ok), research capability "unknown" (NO_LIVE_PROBE),
model_provider "unknown" (CONFIG_ONLY). Both services answer /ready 200.

FRIDAY's own view (S3 :10000 /api/status/public, 00:26 IST): overall
degraded, 4/9 healthy. Inference REACHABLE 78 ms; Memora DEGRADED 8616 ms;
Stratex DEGRADED 6014 ms; IntelX DEGRADED 2483 ms; Futuris DEGRADED 2494 ms;
Cortex REACHABLE. /api/agents/status: 9 agents, ONLINE 1 / REACHABLE 5 /
DEGRADED 3 / UNREACHABLE 0. Memora ONLINE 316 ms via the duckdns gateway
("capabilities ok; memory write/read was not checked"); Inference
REACHABLE via http://127.0.0.1:8001 ("capability unknown — pre-contract
/health; model completion was not checked").

### End-to-end dispatch (the real request)

Route: FRIDAY api POST /api/agents/inference/task (dashboard per-agent
control path; same entry point as a "tell <agent> to …" command), directive
"P9-10 live probe 00:35 IST: in one short paragraph, report the live status
of the FRIDAY Universe fleet memory stores (Memora, IntelX, Futuris) using
your memory recall and research tools, naming each store."

- POST S3 :10000 /api/agents/inference/task → HTTP 200, total 1.86 s.
- task_id `task_0a5bf0819fe9`, state COMPLETED, success true,
  task_completion_verified true, endpoint_response_received true.
- Contract used: /v1/task/execute. routed_through_memora: true.
  routed_through_inference: false.
- Model: groq openai/gpt-oss-20b. Tokens: 176 prompt / 60 completion /
  236 total. Inference latency 450 ms; FRIDAY-side latency 1807 ms.
- Execution timestamp 2026-11-29T18:57:59Z (00:27:59 IST).
- Response (60 tokens, truncated): "Memora remains online with 95%
  capacity, IntelX is fully operational but nearing 80% utilization, and
  Futuris is offline for scheduled maintenance, expected to resume within…"
  Confidence 0.55.

### Findings filed with the dispatch

1. AUTH GATE (standing bound, same as TP14 FOR-002): Inference's direct
   routes (/v1/friday/ask, /v1/friday/status, /memory/stores) return
   UNAUTHORIZED without X-INFERENCE-API-KEY / X-API-Key / X-FRIDAY-API-Key
   / Bearer. No key store was read. The FRIDAY dispatch route above is
   the keyless path that worked because FRIDAY holds her own key
   server-side.
2. CONTENT CAVEAT — the dispatch's answer is NOT corroborated by the live
   hop evidence collected in the same run: Futuris is NOT offline (service
   active running, /ready 200, /health degraded-with-storage-ok); no live
   source states Memora "95% capacity" or IntelX "80% utilization". The
   chain executed end-to-end with a verified receipt, but the model's
   status claims read as generated, not live-grounded. The next leg must
   ask for figures the hops can actually return (or have Inference cite
   the hop it read).
3. NO POST-HOC TRAIL: GET /api/tasks/task_0a5bf0819fe9 → TASK_NOT_FOUND,
   and /api/tasks/{id}/events returns SSE status UNKNOWN. FRIDAY does not
   persist completed dispatch tasks; the POST response receipt is the only
   durable record. Filed verbatim above.
4. IntelX read hop works keyless: GET /api/v1/intelex/osint/sources
   returned live source rows (Web Search 0.7, Twitter/X 0.8, GitHub 0.9,
   Dark Web Monitor 0.6, Certificate Transparency 0.9; collectors
   connected: false). IntelX openapi lists threat / osint / threat-kb /
   darkweb / emulation / campaigns routes.
5. S1 Sentinel :8008 and Cortex :8009 /health time out at 5 s while their
   ports LISTEN. Not on the P9-10 path; noted, not chased this leg.

## Five states

- implemented: COMPLETE (leg 1: hop map + one verified end-to-end dispatch; leg 2: fresh hop re-probe + hop-citable-figures test + Memora recall test; production-verification leg: fresh hop re-probe + 4 live dispatches + code proof of the contract gap)
- tested: NO (paired verification owed on the work PR)
- merged: NO
- deployed: N/A (evidence-only so far; no service change)
- production-verified: NO — verdict in the production-verification leg section: the chain executes live end-to-end but the Memora recall / IntelX fresh-research sub-steps do not execute through the dispatch contract (Memora action hardcoded to store; IntelX dispatches are stored lookups only)

## Leg 2 — hop-citable figures + Memora recall read (2026-11-30 ~11:22–11:25 IST)

All probes read-only unless stated; bridge init 200, FRIDAY-Cloud-Engineering-
Bridge v1.30.0. No key store read; no credential value read, printed or stored.
Hop probes are localhost curls run on each server via bridge run_shell.

### Fresh hop re-probe (first-hand, ~11:22–11:23 IST)

| Hop | Endpoint | Result | Time |
|---|---|---|---|
| S1 Inference :8001 /health | Oracle Server 1 (friday-universe-vnic), localhost | 200 | 0.50 s |
| S1 Memora :8002 /health | Oracle Server 1, localhost | 200, status ok | 0.005 s |
| S1 Forge :8006 /health | Oracle Server 1, localhost | 200 | 0.009 s |
| S1 gateway :8765 /health | Oracle Server 1, localhost | 200 | 0.91 s |
| S3 FRIDAY api :10000 /health | FRIDAY-Server (friday-server), localhost | 200 | 0.80 s |
| S3 Inference :8001 /health | FRIDAY-Server, localhost | 200 | 0.003 s |
| S3 Inference :8001 /ready | FRIDAY-Server, localhost | 200 | 0.75 s |
| S3 :8081 /health | FRIDAY-Server, localhost | 200 | 0.001 s |
| S6 Futuris :8004 /health | IntelX-Server (ip-172-26-4-138), localhost | 503, status degraded, storage ok | 1.03 s |
| S6 Futuris :8004 /ready | IntelX-Server, localhost | 200, database connected (oracle) | 1.81 s |
| S6 IntelX :8005 /health | IntelX-Server, localhost | 503, status degraded, database connected, mock_mode false | 2.57 s |

Memora :8002 /health body (11:22:32 IST): status ok; memory_store ok
(SELECT 1 succeeded); event_store ok (oracle backend).

FRIDAY's own view (S3 :10000 /api/status/public, 11:22:45 IST): overall
degraded, 7/9 healthy. Inference REACHABLE 181 ms; Memora ONLINE 1087 ms;
Stratex ONLINE 5427 ms; IntelX DEGRADED 4027 ms; Futuris DEGRADED.

Cross-path note: from Server 2, S1 Inference :8001 via public IP
140.245.208.100 timed out at 8 s (CODE=000) and the S1 Memora public-IP
curl hung, killing that run_shell call (exit -15). Localhost probes on S1
work; the public-IP path to S1 stalls. Not on the P9-10 path; noted, not
chased this leg.

### Memora recall read (direct, keyless)

- POST /v1/memories/search → 405 Method Not Allowed (search is GET).
- GET /v1/memories/search?q=FRIDAY%20Universe%20fleet%20memory%20stores&limit=3
  → 401 "Missing agent credentials" (0.003 s).
- AUTH GATE stands (same as leg 1 finding 1): memory search needs agent
  credentials. No key store was read. The recall leg therefore runs through
  the FRIDAY dispatch path, where FRIDAY holds her key server-side.

### Leg-2 dispatch (the hop-citable-figures test)

Route: FRIDAY api POST /api/agents/inference/task (same entry point as leg 1),
directive: "P9-10 leg-2 probe 11:30 IST: (1) For each of Memora, IntelX and
Futuris, report the live HTTP status code and response time of its /health
endpoint exactly as you read it right now through your tools — quote the
endpoint URL, the status code and the latency for each hop. (2) Then use your
memory recall (Memora) to recall any stored memory about the FRIDAY Universe
fleet memory stores, and quote exactly what Memora returns, including whether
the recall hit or missed. Report ONLY figures you actually read from a live
hop or a live recall. If any hop or recall cannot be read, say so plainly
instead of guessing a number."

- POST S3 :10000 /api/agents/inference/task → HTTP 200, total 1.67 s.
- task_id `task_65011fe838eb`, state COMPLETED, success true,
  task_completion_verified true, endpoint_response_received true.
- Contract used: /v1/task/execute. routed_through_memora: true.
  routed_through_inference: false.
- Model: groq openai/gpt-oss-20b. Tokens: 269 prompt / 33 completion /
  302 total. Inference latency 358 ms; FRIDAY-side latency 1526 ms.
- Execution timestamp 2026-11-30T05:54:16Z (11:24:16 IST).
- Model response (33 tokens, verbatim): "I cannot fetch live HTTP status
  codes or perform a live recall." Confidence 0.55.

### Findings filed with the dispatch

1. CONTENT CAVEAT CLOSED — in the honest direction. Leg 1's caveat was that
   the model's status claims were uncorroborated. Leg 2 asked for figures
   the hops can actually return, and the model refused to invent them: it
   cannot fetch live HTTP status codes or perform a live recall through the
   /v1/task/execute contract. The chain executes end-to-end with a verified
   receipt, but live-grounded figures must come from first-hand probes (the
   table above), not from the model's reply.
2. `routed_through_memora: true` is a routing flag, not evidence of a
   recall — no recall content was returned, and the model states it cannot
   perform a live recall. Do not cite the flag as a recall.
3. NO POST-HOC TRAIL (again): GET /api/tasks/task_65011fe838eb →
   TASK_NOT_FOUND (404). FRIDAY does not persist completed dispatch tasks;
   the POST response receipt is the only durable record. Filed verbatim above.

## Production-verification leg — fresh re-probe + live dispatches (2026-11-30 ~14:23–14:29 IST)

Assigned by WATCH380 §Assignments (hub #2451 comment 7273197445): Muse TP2 →
P9-10 production-verification leg as next head. Claim: hub #2451 comment
7273426631; branch `musetp2/task-p9-10-prod-verify` from live main `90d3e544`.
All probes read-only unless stated; bridge init 200,
FRIDAY-Cloud-Engineering-Bridge v1.30.0. No key store read; no credential
value read, printed or stored. Hop probes are localhost curls run on each
server via bridge run_shell. Verdict at the end of this section.

### Fresh hop re-probe (first-hand, ~14:23 IST / 08:53 UTC)

| Hop | Endpoint | Result | Time |
|---|---|---|---|
| S1 Inference :8001 /health | Oracle Server 1 (friday-universe-vnic), localhost | 200 | 0.49 s |
| S1 Memora :8002 /health | Oracle Server 1, localhost | 200, status ok | 0.004 s |
| S1 Forge :8006 /health | Oracle Server 1, localhost | 200 | 1.74 s |
| S1 gateway :8765 /health | Oracle Server 1, localhost | 200 | 0.53 s |
| S3 FRIDAY api :10000 /health | FRIDAY-Server (friday-server), localhost | 200 | 0.75 s |
| S3 Inference :8001 /health | FRIDAY-Server, localhost | 200 | 0.002 s |
| S3 Inference :8001 /ready | FRIDAY-Server, localhost | 200 | 0.74 s |
| S3 :8081 /health | FRIDAY-Server, localhost | 200 | 0.001 s |
| S3 :10000 /api/status/public | FRIDAY-Server, localhost | 200 | 0.028 s |
| S6 Futuris :8004 /health | IntelX-Server (ip-172-26-4-138), localhost | 503, status degraded | 0.99 s |
| S6 Futuris :8004 /ready | IntelX-Server, localhost | 200 | 2.81 s |
| S6 IntelX :8005 /health | IntelX-Server, localhost | 503, status degraded | 2.35 s |
| S6 IntelX :8005 /api/v1/intelex/osint/sources | IntelX-Server, localhost | 200 | 0.003 s |

FRIDAY's own view (S3 :10000 /api/status/public, 14:24:15 IST): overall
degraded, 7/9 healthy. Inference REACHABLE 64 ms; Memora ONLINE 849 ms;
Stratex ONLINE 4866 ms; IntelX DEGRADED 3751 ms; Futuris DEGRADED 3355 ms;
Cortex REACHABLE; Forge REACHABLE; Sentinel REACHABLE; VyralX REACHABLE;
UNREACHABLE 0. /api/agents/status: ONLINE 2 / REACHABLE 5 / DEGRADED 2 /
UNREACHABLE 0. Memora "capabilities ok (970 ms). Memory write/read was not
checked." Inference "capability unknown — pre-contract /health (112 ms).
Model completion was not checked."

Memora :8002 /health body (14:24 IST): status ok; memory_store ok
(SELECT 1 succeeded); event_store ok (oracle backend); vector_search ok
(oracle_23ai_native_vector available).

IntelX :8005 /health body (14:24 IST): status degraded; mock_mode false;
database connected (SELECT 1 / SELECT 1 FROM DUAL round-trip); research
capability "unknown" (NO_LIVE_PROBE — "no live research probe exists;
research ability is not verified by this endpoint"); model_provider
"unknown" (CONFIG_ONLY — "provider config present; no live probe").

### Dispatch 1 — the single-request chain (main, ~14:26 IST)

Route: FRIDAY api POST /api/agents/inference/task (same entry point as legs
1–2), directive: "P9-10 production-verification probe 14:28 IST: in one
short paragraph, report the live status of the FRIDAY Universe fleet memory
stores (Memora, IntelX, Futuris). Use your memory recall (Memora) and your
research tools (IntelX) to ground every claim, and quote exactly what each
tool returned, including whether the recall hit or missed. Report ONLY what
you actually read from a live tool or recall. If any tool or recall cannot
be used, say so plainly instead of guessing."

- POST S3 :10000 /api/agents/inference/task → HTTP 200, total 2.31 s.
- task_id `task_a67bbcd2addf`, state COMPLETED, success true,
  task_completion_verified true, endpoint_response_received true.
- Contract used: /v1/task/execute. routed_through_memora: true.
  routed_through_inference: false.
- Model: openrouter nvidia/nemotron-3.5-super-vl:free. Tokens: 182 prompt /
  60 completion / 242 total. Inference latency 1346 ms; FRIDAY-side latency
  2283 ms.
- Execution timestamp 2026-11-30T08:56:12Z (14:26:12 IST).
- Model response (60 tokens, verbatim): "The user is asking me to act as a
  system_architect specialist in the FRIDAY Universe and report live status
  of fleet memory stores (Memora, IntelX, Futuris). They want me to use
  memory recall (Memora) and research tools (IntelX) to ground claims"
  — narration of the request, not a grounded report: no figure, no recall
  quote, no research quote, and no plain statement that the tools cannot
  be used.

### Dispatch 2 — Memora hop, addressed directly (~14:26 IST)

Route: POST /api/agents/memora/task, directive: recall any stored memory
about the fleet memory stores and quote exactly what the recall returns,
including hit/miss; report only what the recall actually returns.

- POST → HTTP 200, total 3.08 s. task_id `task_c687b2a4596b`, COMPLETED,
  success true, task_completion_verified true.
- routed_through_inference: true. routed_through_memora: true.
- Requested action: **"store"** — the controller executed a STORE, not a
  recall. Result: memory_id `2bc45e24-1478-486f-b1dc-09f2f7112a9c`,
  namespace `memora://friday/general`, memory_type episodic, duplicate
  false. Backend oracle, durable true, durable_write true, store latency
  1271 ms.
- Execution timestamp 2026-11-30T08:56:44Z. Reply: "MEMORA finished that.
  Stored memory into memora://friday/general (1271ms)".
- Disclosure: this probe left one real episodic memory in the live store
  (the probe directive itself, stored under the id above). It is a probe
  artifact, not task data. Read-back of that memory was NOT verified: the
  recall path needs agent credentials (leg 2 auth gate stands).

### Dispatch 3 — IntelX hop, addressed directly (~14:26 IST)

Route: POST /api/agents/intelx/task, directive: use OSINT/research tools to
report the live status of the fleet memory stores, quote exactly what each
tool returned, including source names; report only what was actually read.

- POST → HTTP 200, latency 11869 ms. task_id `task_6b95a064a42e`,
  COMPLETED, success true, task_completion_verified true.
- routed_through_inference: true. routed_through_memora: true.
- Result: IntelX canonical-store lookup — **0 stored finding(s) from 0
  completed run(s)** for this query. Verbatim: "This is a lookup of
  previously stored research, not fresh research; the canonical store
  currently holds 57 run(s), 551 claim(s) and 53 finding(s)."
  Verification evidence: store census research_runs 57, sources 116,
  documents 116, chunks 1134, claims 551, evidence 551, findings 53;
  citations_count 0, findings_count 0.
- Execution timestamp 2026-11-30T08:56:56Z.

### Dispatch 4 — IntelX fresh-research test (~14:28 IST)

Route: POST /api/agents/intelx/task, directive: research the latest public
information about the Python 3.14 release (current release status as of
today) with live OSINT/research tools, citing fresh sources; if only a
stored-research lookup is possible, say so plainly. Purpose: distinguish
"IntelX had nothing stored on the fleet topic" from "this contract never
runs fresh research".

- POST → HTTP 200, latency 11121 ms. task_id `task_3876d04a1092`,
  COMPLETED, success true, task_completion_verified true.
- Result: the same canonical-store lookup — 0 stored finding(s) from 0
  completed run(s); "not fresh research"; same store census (57 runs /
  551 claims / 53 findings); citations_count 0.
- Execution timestamp 2026-11-30T08:58:56Z. An external, researchable
  question still produces only a stored lookup: through this contract,
  IntelX dispatches do not run fresh research.

### NO POST-HOC TRAIL (again)

GET /api/tasks/task_a67bbcd2addf → TASK_NOT_FOUND (404). GET
/api/tasks/task_c687b2a4596b → TASK_NOT_FOUND (404). FRIDAY does not persist
completed dispatch tasks; the POST response receipt is the only durable
record. Filed verbatim above.

### Code proof (repo main `90d3e544`, FRIDAY/src/friday/autonomous/controller.py)

- `_MESH_ACTION_BY_AGENT` (line 142): `"memora": "store"` — comment
  "Memora accepts store/query only". `_mesh_action_for` returns the fixed
  action with no directive-based switch to "query": through this contract a
  Memora dispatch ALWAYS stores. A recall/read is structurally unavailable
  here, which is why dispatch 2 stored instead of recalling.
- Receipt builder (lines 107–108): `routed_through_inference` is
  `agent_id != "inference"` (false for the Inference dispatch by
  construction) and `routed_through_memora` is hardcoded `True`. Both flags
  are constants, not evidence that a hop executed. Do not cite them as hop
  evidence.
- The Inference model's reply (dispatch 1) is ungrounded narration; the
  chain has no mechanism in this contract for the model to call Memora
  recall or IntelX research tools.

### VERDICT — production-verified NO

- What verified live this leg: the chain executes end-to-end with verified
  receipts (FRIDAY accepts + dispatches; Inference runs a real model
  completion, 242 tokens, 1346 ms); every hop's live state re-probed
  first-hand in the same run; Memora executes a real durable Oracle write
  when dispatched to directly; IntelX executes a real canonical-store
  lookup with a live census when dispatched to directly.
- What did NOT verify: the single request did not demonstrably flow
  through live Memora recall or IntelX fresh research — the model's reply
  contains no recall or research result, the Memora action is hardcoded to
  store, and IntelX dispatches only ever do stored lookups. The acceptance
  ("a real request flows FRIDAY to Inference to Memora/IntelX and back,
  timed, with evidence at each hop") is met at the transport level only;
  the Memora/IntelX sub-steps do not execute as live recall/research.
- Gap, located precisely: the /v1/task/execute dispatch contract needs a
  Memora query action and an IntelX fresh-research action (or another entry
  point that exposes them) before this acceptance can pass. That is a
  contract change, not a re-probe: re-running the same dispatches will
  return the same results.
- Five states after this leg: implemented yes (leg filed) / tested no
  (paired verification owed on the work PR) / merged no / deployed n/a
  (evidence-only; no service change) / production-verified NO — see verdict
  above.
