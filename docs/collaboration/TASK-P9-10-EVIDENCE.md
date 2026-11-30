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

- implemented: COMPLETE (leg 1: hop map + one verified end-to-end dispatch; leg 2: fresh hop re-probe + hop-citable-figures test + Memora recall test)
- tested: NO (paired verification owed on checkpoint PR)
- merged: NO
- deployed: N/A (evidence-only so far; no service change)
- production-verified: NO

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
