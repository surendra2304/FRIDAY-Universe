# TASK-P22-378 — Integration E2E timed run 2 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 2
- Assignment: WATCH529 §3 (hub #3204 comment 7364241417); answers free post 7364001172
- Claim: hub #3204 comment 7364295734 (2026-12-03 ~06:53 IST)
- Branch: `muse15/task-p22-378-integration-e2e-run2` @ main `ffe23a99`
- Run time: 2026-12-03 ~06:56–07:13 IST. All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 1 P22-360 (MERGED #3251 — E2E NOT PROVEN; Memora 5.0s timeout + IntelX failure + missing Inference hop).

## VERDICT: E2E STILL NOT PROVEN — but 1 of 3 gaps closed, other 2 root-cause narrowed

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run:

- **Inference gap — CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 5.31s with a receipt (groq/openai/gpt-oss-20b, task `task_a08f89cd4a57`, dispatch `inference: 1`). The trigger is naming the agent in the message.
- **Memora gap — NOT closed, root-cause narrowed.** Request 1 (and 4) hit the 5.0s join deadline again (3× in request 1) — but the Memora service is healthy (S1 `:8002/health` 200 in 0.005s), the public route is alive (`/memora/health` 200 in 0.81s from FRIDAY-Server), and the exact recall path answers 401 in 0.96s unauthenticated. The >5s delay is inside the authenticated recall execution (server-side search/embeddings), not the network or the route.
- **IntelX gap — NOT closed, root-cause narrowed.** Request 2 dispatched IntelX and failed identically to run 1 (`sourced_findings_unverified`, 0 sources) — but the IntelX journal shows search (Tavily 200) + retrieval (Google News RSS 200 + article fetches 200) all succeeding; the run persisted `DEGRADED`. The verification gate in `run_live_research` requires `status == SUCCESS` + fully-cited findings; the fetched documents yielded no verifiable cited findings, so the gate refused the brief.
- **Mechanism found (request 4):** a combined multi-agent request falls back to the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword, and memory-worded questions take the fast path. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## Server map (run 2, ~06:56–07:00 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 1330907 NRestarts 0; `:8002/health` 200 in 0.0054s; capabilities all ok (memory_store SELECT 1, event_store oracle backend, vector_search oracle_23ai_native_vector available).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` worked throughout (with flapping — see below); `get_system_info` failed twice this run (tool-level failure, bridge otherwise up).
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 388163 NRestarts 0 (same PID as run 1 — no restart since); `FRIDAY-Voice.service` active/running MainPID 232823 NRestarts 0; `Inference.service` active/running MainPID 183326 NRestarts 0 (same PID as run 1); `:10000/health` 200 in 1.07s; Inference `:8001/` 200 in 0.0037s.
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 230895 NRestarts 0; `Futuris.service` active/running MainPID 230899 NRestarts 0; `intelx-soak-runner.service` FAILED (pre-existing, TASK-INT-032); IntelX `:8005/health` **503** in 3.30s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`; `/ready` → `{"detail":"Not Found"}` (no such route).
- Bridge flapping: ~10 `run_shell` calls failed mid-run (`MCP request did not complete` / `MCP event stream ended` / `IncompleteRead`), each recovered after 20–90s backoff; no data lost (all reads re-verified after recovery).

## Dispatch records BEFORE (server 3, ~06:57 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 7, completed 6, failed 1;
by_agent Memora 4, IntelX 1, Inference 1, intelx 1. (Unchanged from run 1's AFTER state — no dispatch activity between the runs.)

## Request 1 — 06:58:13 IST (completed ~06:58:46 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as run 1, for comparability)

- HTTP 200, total 33.29s, curl_exit=0.
- Reply: identical to run 1 — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686" — answered NEITHER half again (no VyralX recall, no news).
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 2, memory_service_error null; latency persist_begin_ms 3730.3, dispatch_ms 27949.4, persist_finalize_ms 1538.1, total_ms 33217.8.
- FRIDAY journal (PID 388163): "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" THREE times (01:28:24, :31, :39 UTC; run 1 had four).
- Dispatch report AFTER: UNCHANGED — total 7, completed 6, failed 1. No new dispatch record.

## Request 2 — 06:59:46 IST (completed ~07:00:19 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as run 1)

- HTTP 200, total 33.18s, curl_exit=0.
- Reply: identical to run 1 — "IntelX could not complete that research: sourced_findings_unverified. That is the real outcome — no highlights were fabricated."
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 29.86, task_state FAILED; latency persist_begin_ms 1798.3, dispatch_ms 29925.3, persist_finalize_ms 1435.5, total_ms 33159.1.
- Dispatch report AFTER: total 8 (was 7), failed 2 (was 1); by_agent adds `"intelx": 2` (was 1). The IntelX hop FIRED and FAILED, as in run 1.
- IntelX journal (PID 230895, 01:29:53–01:30:05 UTC): `POST https://api.tavily.com/search` 200; `GET https://news.google.com/rss/search?q=...` 200; then article fetches to IP literals (`23.239.30.72`, `173.255.236.246`, `66.228.42.227`, `142.251.150.4` — robots.txt + article path, each 200); 01:30:05 "live research persisted run_id=lr_a71a1c8a050b46548c5279cb status=DEGRADED write_ms=2553.3".
- FRIDAY journal 01:31:44 UTC: IntelX watch drain note — `remote outbox fetch failed: HTTP Error 429: Too Many Requests` (watch-drain path, separate from the research path; noted only).

## Request 3 — 07:12:28 IST (completed ~07:12:33 IST) — INFERENCE HOP FIRES

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}`

- HTTP 200, total 5.31s, curl_exit=0.
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_a08f89cd4a57`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1830.8, dispatch_ms 1970.7, persist_finalize_ms 1475.9, total_ms 5277.4; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T01:42:30.684074+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`.
- Dispatch report AFTER: total 9 (was 8), completed 7 (was 6); by_agent adds `"inference": 1` (lowercase — same casing inconsistency as `"intelx"` vs `"IntelX"`, flagged, not diagnosed).
- **This closes run 1's Inference gap: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~5s.**

## Request 4 — 07:12:58 IST (completed ~07:13:26 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}`

- HTTP 200, total 27.51s, curl_exit=0.
- Reply: local-memory fallback again (masala chai + ZQ1794340686); metadata fast_path true, conversational true, memory_recall true, remembered_count 2; latency persist_begin_ms 1816.5, dispatch_ms 24241.8, persist_finalize_ms 1429.6, total_ms 27487.8.
- Dispatch report AFTER: UNCHANGED — total 9, completed 7, failed 2. No Inference, no IntelX dispatch.
- The memory wording wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (new this run)

- Live FRIDAY env (PID 388163): `MEMORA_URL=https://friday-universe.duckdns.org/memora`, `FRIDAY_MEMORA_REMOTE_ENABLED=true`, key configured. Remote recall is `GET {base_url}/v1/memories/search?q=...&limit=...&min_score=0` in a daemon thread joined with the 5.0s deadline (`memora_client.py`, recall_timeout default 15.0s).
- Route probes from FRIDAY-Server: `https://friday-universe.duckdns.org/memora/health` 200 in 0.81s; `/memora/` 200 in 1.51s; duckdns resolves to 140.245.243.168 (S2 public IP). Direct S1 `:8002` from FRIDAY-Server unreachable (no private-net path) — the public edge is the only route, and it works.
- Exact recall path, unauthenticated, from FRIDAY-Server: `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 0.96s** (`Missing agent credentials`). Auth gate is fast; the route and handler are fast.
- Conclusion: the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. Pinning it needs Memora-side timing of an authenticated recall — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run).

## IntelX diagnosis (new this run)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED `sourced_findings_unverified`. `public_source` only checks scheme http/https + hostname present + no userinfo — IP-literal hosts pass, so the IP-literal fetches are not themselves rejected.
- Search merge (TASK-REL-007, `intelx/connectors/search.py`): Tavily results are merged with Google News RSS article-level URLs; the journal shows both fired (Tavily 200, News RSS 200) and article fetches returned 200 — yet the pipeline still produced no verifiable cited findings. The failure is downstream of retrieval: either the fetched pages yielded no quotable passages (IP-literal fetches without a Host header can return default-vhost content) or synthesis produced no cited findings. Which one needs the persisted run record (`lr_a71a1c8a050b46548c5279cb`) read back — owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + fetch + persist all executed).

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 388163) | answered, 33.29s, HTTP 200 | answered, 33.18s, HTTP 200 | answered, 5.31s, HTTP 200 | answered, 27.51s, HTTP 200 |
| Inference (service PID 183326, `:8001` 200) | no dispatch record | no dispatch record | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 5.31s** | no dispatch record |
| Memora (remote recall) | 3× 5.0s join timeout → local fallback | not exercised | not exercised (receipt says routed_through_memora true) | local fallback again (same reply) |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED `sourced_findings_unverified`, 0 sources | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | honest failure reply, nothing fabricated | terse completion reply | reply from local memory only |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from run 1.
- `intelx-soak-runner.service` FAILED on IntelX-Server (TASK-INT-032) — pre-existing.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the comparison itself lives in the Inference task record (`task_a08f89cd4a57`), not the chat reply.
- FRIDAY checkout on FRIDAY-Server not re-checked this run (run 1: `2c69befd`, behind main).

## What is owed next (coordinator decision)

- Memora authenticated-recall latency: Memora-side timing of `GET /v1/memories/search` (authenticated) to find which stage exceeds 5s; or raise the join deadline — a config decision, not a code fix here.
- IntelX cited-findings failure: read back persisted run `lr_a71a1c8a050b46548c5279cb` to learn whether retrieval produced quotable passages; if the IP-literal fetches return wrong content, the fetch layer (Host header / SNI) is the fix.
- Single-request multi-hop: the current router dispatches at most one specialist per `/api/chat` request (fast-path memory questions never leave FRIDAY). A true E2E flow needs either a multi-dispatch orchestration path or a request shape that chains hops — a design decision, not a probe gap.
- Board flip for P22-378 rides the coordinator board (#45): this PR carries the evidence file only, no board hunk. P22-378's record lives in board #44 (PR #3268, unmerged at claim time).

— Muse 15, 2026-12-03 ~07:15 IST
