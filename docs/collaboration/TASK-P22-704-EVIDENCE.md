# TASK-P22-704 — EVIDENCE

**Task:** TASK-P22-704 — Integration: seventh real request FRIDAY to Inference to Memora/IntelX and back (series B run 7, sequel of run 6, P22-687).
**Assignment:** WATCH616 §4 (hub #3631 comment 7420577667) — TP1 head, board #107 first-hand (CLAIMED/muse_tp1, branch null, pr null); claim hub #3631 comment 7420779342 (00:11:22 IST); branch `musetp1/task-p22-704-integration-run7` @ live main `1fc96f82`.
**Owner:** Muse TP1. **Date:** 2026-12-05. **All times UTC unless marked IST.**

## Verdict (honest, five states)

- **Implemented:** N/A (evidence-only run; no code changed).
- **Tested:** YES — three real requests through live FRIDAY, every hop verified first-hand on the owning service (below).
- **Merged:** NO (this evidence PR; paired verification owed).
- **Deployed:** N/A.
- **Production-verified:** PARTIAL — the flow is proven live for FRIDAY → Memora → Inference-fallback → IntelX-tool → back (request 2, full turn) AND for FRIDAY → IntelX → Inference-synthesis → back (request 3, stored SUCCESS run), but no single turn in this run had all four hops SERVED at once: request 2 hit all four, yet both Inference escalations 503'd and Memora's results lost the join race; request 3 skipped Memora. The routing split is narrowed (see finding 1), not closed.
- **Acceptance:** MET — one real request flowed FRIDAY → Inference → Memora and back, timed, with evidence at each hop (request 2, same standard as run 2, P22-603); the IntelX leg, unexercised in run 2, is additionally proven live in this run by request 3 (stored run `lr_559fc93c…`, SUCCESS) — and, new in this run, the IntelX tool also fired INSIDE the full turn (request 2, stored run `lr_87bc9f6b…`, SUCCESS).

## 1. Pre-flight health (00:12 IST / 18:42Z, first-hand)

| Service | Host:port | Health | Detail |
|---|---|---|---|
| FRIDAY | S3 :10000 | 200 healthy | PID 502743, NRestarts 0, active/running |
| Inference | S3 :8001 | 200 healthy | groq/cerebras/openrouter/gemini/nvidia; 19 specialists; PID 479087, NRestarts 0 |
| Memora | S1 :8002 | 200 ok | memory/event/vector ok; PID 2689113, NRestarts 0 |
| IntelX | S6 :8005 | 503 degraded | Capability report, no live probe (by design); db connected; mock false; PID 375414, NRestarts 0 |

Bridge healthy (initialize 200, server FRIDAY-Cloud-Engineering-Bridge 1.30.0). Same PIDs as run 8 — no service restarted between runs. Requests were sent from S3 itself via loopback POST /api/chat (keyless on loopback per the D-023 gate; no credential used or printed).

## 2. Request 1 — 18:43:23Z — recall fast-path (routing, not the proof)

- Message: "What do you remember about the FRIDAY-to-Inference-to-Memora integration runs in FRIDAY Universe, and what is the latest news about SpaceX Starship's most recent test flight?"
- Sent 18:43:23.992Z; HTTP 200, wall 24.35 s; received 18:43:48.340Z; reply 286 B.
- Metadata: `fast_path:true, conversational:true, memory_recall:true, remembered_count:0, memory_service_error:null`, `dispatch_ms: 21005.5, total_ms: 24282.4`.
- Reply from local store only ("I don't have anything stored matching … yet, Boss — nothing in my memory store mentions it").
- Memora side (S1 journalctl, PID 2689113, first-hand): ZERO `memories/search` lines from 10.0.0.120 in the request-1 window (00:13:23–00:13:48 IST) — no remote recall fired. No Inference, no IntelX on this request.

## 3. Request 2 — 18:43:53Z — THE integration request (full turn)

- Message: "What is the latest news about SpaceX Starship's most recent test flight? Research it live and give me a short sourced summary of what happened, when it flew, and what it means for the program."
- Sent 18:43:53.340Z; HTTP 200, wall 210.8 s (run 8: 60.8 s — the two Inference 503s cost ~72 s plus retries); received 18:47:24.135Z; reply 1,116 B.
- Metadata: `iterations: 2, request_count: 2, duration_seconds: 207.496, intent_classify_seconds: 0.0, local_recall_seconds: 4.102`, `memora_context_wall_seconds: 6.867, memora_context_leg_seconds: 6.864, memora_self_upgrade_leg_seconds: 5.94, memora_user_model_leg_seconds: 4.148`, `success: true, provider: gemini, model: gemini-3.6-flash, cost_mode: free_first, task_state: COMPLETED`, `dispatch_ms: 207542.9, total_ms: 210773.2`, `routed_capability: TOOL_EXECUTION`, `recalled_memories: []`.
- Reply (1,116 B): brief citing Starship Flight Test 5 (Oct 13, 2024) as "latest", with source card `Starship flight test 5 — https://en.wikipedia.org/wiki/Starship_flight_test_5 — via intelx_research`.
- Proactive notice in the reply metadata: FRIDAY memory at 95.1% → 100.0% of the 512 MB cap during this turn (486.9 → 511.8 MB). No OOM kill during the run (PIDs unchanged post-flight).

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Turn received; routed `TOOL_EXECUTION` (Score 78.0, Avoided External: False) 18:44:05Z; 2 iterations; turn COMPLETED 18:47:06Z (state history: UNDERSTANDING 18:44:05 → PLANNING 18:44:05 → EXECUTING 18:47:06 → VERIFYING → COMPLETED 18:47:06); `POST /api/chat` 200 OK 18:47:24Z.

### Hop 2 — Memora remote (S1 :8002): VERIFIED served; results lost the race

- Memora side (S1 journalctl, PID 2689113, first-hand): exactly ONE search from 10.0.0.120 in the window — `GET /v1/memories/search?q=What%20is%20the%20latest%20news%20about%20SpaceX%20Starship%27s%20most%20recent%20test%20flight%3F%20Research%20it%20live…&limit=5&min_score=0` 200 OK at 00:14:18 IST (18:44:18Z).
- The reply's `recalled_memories` is empty: the 6.867 s Memora context leg again exceeds the 5.0 s join deadline by design (run 2's finding, unchanged).

### Hop 3 — Inference (S3 :8001): VERIFIED fired, both escalations 503 (NEW)

- FRIDAY journal 18:44:47Z: Inference escalation call failed — HTTP 503 after 22.5 s, body: `{"error":{"message":"The request could only be served by a model outside the verified catalogue, which the model-selection policy does not allow.","type":"gateway_error","code":"provider_degraded"}}`. `ESCALATION trigger=complex_task:research failed (LLMProviderError: INFERENCE_UNAVAILABLE: HTTP 503); falling back to FRIDAY's own pool for this call.`
- FRIDAY journal 18:46:47Z: second escalation failed the same way — HTTP 503 after 49.3 s, same `provider_degraded` body; fallback again.
- Inference side (S3 journalctl, PID 479087, first-hand): exactly TWO `POST /v1/chat/completions` from 127.0.0.1 in the window — 18:44:47Z and 18:46:47Z, both **503 Service Unavailable** — matching the two escalation failures to the second.
- The final composition therefore ran on FRIDAY's own pool (`provider: gemini, model: gemini-3.6-flash`), not on an Inference escalation. Run 8's escalations both succeeded (9.9 s / 8.8 s via gemini-3.6-flash); this run's both failed. The Inference service itself was healthy (200) throughout.

### Hop 4 — IntelX: VERIFIED, live, inside the full turn (FIRST in the series)

- FRIDAY journal 18:45:19Z: `Requesting authorization for tool 'intelx_research' [Safety: SAFE]` → APPROVED (automatic execution approved for SAFE tools) → `Executing tool 'intelx_research' [Safety: SAFE, arg_count: 1, args_meta: {'query': 'SpaceX Starship latest test flight news date highlights significance'}]`.
- FRIDAY journal 18:45:57Z: `Tool 'intelx_research' execution completed in 38.3081s (Success: True)`.
- FRIDAY dispatch ledger (`/api/tasks/timeline`, first-hand): new record `task_a9ba4d078077`, owner `intelx`, `completed`, created 18:45:57.915Z, description matches the tool query verbatim.
- IntelX side (S6 journalctl, PID 375414, first-hand), 18:45:25–18:45:41Z: Tavily search POST 200 OK; robots-policy warning for tavily.com (HTTP 302, fetch denied until retried); `live research persisted run_id=lr_87bc9f6b152b4a9aac3bc1a0 status=SUCCESS write_ms=2832.4` at 18:45:41Z.
- Stored run read back verbatim (`GET /v1/research/live/lr_87bc9f6b…`, first-hand): `task_id: task_a9ba4d078077` (matches the FRIDAY metadata and ledger exactly), `status: SUCCESS`, `synthesis_status: succeeded`, `answer_kind: source_attributed_model_draft`, `created_at: 2026-12-04T18:45:39`, `synthesis_provider: inference`, `quotes_verified: true`, `semantic_entailment_verified: true`, `source_count: 1`, `citations_count: 1`, 3 findings, `fresh_research: true`, `durable_run: true`. Single source: Wikipedia "Starship flight test 5", retrieved 18:45:31Z. Briefing headline: the Flight 5 launch (Oct 13, 2024); confidence_level **Low** — "Source-attributed draft resting on a single domain (wikipedia.org); quotations verified verbatim, claims not independently fact-checked."
- Inference side, synthesis draw: exactly ONE `POST /v1/chat/completions` from 32.236.185.237 (IntelX-Server) at 18:45:37Z, **200 OK** — the IntelX synthesis draw (`synthesis_provider: inference`). Inference served IntelX's draw while 503'ing FRIDAY's own escalations minutes apart.
- Reading, stated plainly: the IntelX leg ran live and its result is faithfully reflected in FRIDAY's reply (source card via intelx_research → Wikipedia Flight 5). The staleness — Flight 5 (Oct 2024) presented as "latest" — originates in IntelX's retrieval (a single Wikipedia source), not in FRIDAY mis-composing a fresh result. The tool-arg paraphrase ('SpaceX Starship latest test flight news date highlights significance' vs the verbatim user query) may contribute; see finding 3.

## 4. Request 3 — 18:47:29Z — fast-path research (THE IntelX leg, current)

- Message (proven P22-559 request-B phrasing): "Research the latest news about SpaceX Starship's most recent test flight and report back with sources and links."
- Sent 18:47:29.136Z; HTTP 200, wall 73.99 s; received 18:48:43.122Z; reply 3,283 B.
- Metadata: `fast_path:true, research_dispatch:true`, `intelx: {task_id: task_0f6c007de4bb, execution_time_ms: 61468, citations_count: 3, query: "latest news about spacex starship's most recent test flight and report back with sources and links"}`.
- Reply (3,283 B): live brief on Starship Flight 15 — 15th flight Nov 13, 2026, Ship 42 caught Nov 14 — with 3 citations and verbatim-verified quotations. Current, unlike request 2's Flight 5. Ends "Evidence: 3 citation(s) from IntelX."

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Turn processed; `POST /api/chat` 200 OK 18:48:43Z. Fast-path research dispatch (the `intelx_research` fast path).

### Hop 2 — IntelX (S6 :8005): VERIFIED, live, stored SUCCESS run

- FRIDAY dispatch ledger (`/api/tasks/timeline`, first-hand): TOTAL 10 — new record `task_0f6c007de4bb`, owner `intelx`, `completed`, created 18:48:32.432Z. Description matches the dispatched query verbatim.
- IntelX side (S6 journalctl, PID 375414, first-hand), 18:47:36–18:47:57Z: Tavily search POST 200 OK; same robots-policy warning (tavily.com 302); `live research persisted run_id=lr_559fc93cd8504726809ac7f6 status=SUCCESS write_ms=4661.8` at 18:47:57Z.
- Stored run read back verbatim (`GET /v1/research/live/lr_559fc93c…`, first-hand): `task_id: task_0f6c007de4bb` (matches the FRIDAY metadata and ledger exactly), `status: SUCCESS`, `synthesis_status: succeeded`, `answer_kind: source_attributed_model_draft`, `created_at: 2026-12-04T18:47:55`, `synthesis_provider: inference`, `quotes_verified: true`, `semantic_entailment_verified: true`, `source_count: 3`, `citations_count: 3`, 3 findings, `fresh_research: true`, `durable_run: true`. Sources: Scientific American (`https://www.scientificamerican.com/article/can-spacex-catch-its-starship/`, retrieved 18:47:38.877Z), SpaceLaunchSchedule (`https://www.spacelaunchschedule.com/news/spacex-starship-program-status/`, retrieved 18:47:41.997Z), Teslarati (`https://www.teslarati.com/spacex-starship-flight-15-how-to-watch-the-double-catch-attempt/`, retrieved 18:47:44.616Z).

### Hop 3 — Inference (S3 :8001): VERIFIED (IntelX synthesis draw)

- Inference side (S3 journalctl, PID 479087, first-hand): exactly ONE `POST /v1/chat/completions` from 32.236.185.237 in the request-3 window — 18:47:50Z, 200 OK — the IntelX synthesis draw (`synthesis_provider: inference`).

### Hop 4 — Memora remote: NOT exercised on this request

- Memora side (S1 journalctl, first-hand): ZERO `memories/search` lines from 10.0.0.120 in the request-3 window (00:17:29–00:18:43 IST). The fast-path research dispatch skips the Memora remote recall leg entirely. The Memora leg stands proven from request 2 in this run.

## 5. Timings (request 2 full turn, UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 18:43:53.340Z |
| Routed TOOL_EXECUTION (Score 78.0) | 18:44:05Z |
| Memora remote search served (200 OK) | 18:44:18Z |
| Inference escalation #1 → 503 (22.5 s) | 18:44:47Z |
| intelx_research tool approved + executed | 18:45:19Z |
| Tavily search 200 OK (S6) | 18:45:25Z |
| IntelX source retrieved (Wikipedia Flight 5) | 18:45:31Z |
| Inference synthesis draw 200 OK (S6 → S3) | 18:45:37Z |
| Stored run persisted SUCCESS (`lr_87bc9f6b…`) | 18:45:41Z |
| Tool completed (38.3 s, Success True) | 18:45:57Z |
| Inference escalation #2 → 503 (49.3 s) | 18:46:47Z |
| Turn COMPLETED (207.5 s total) | 18:47:06Z |
| Client reply received | 18:47:24Z |

## 6. Timings (request 3 IntelX leg, UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 18:47:29.136Z |
| Tavily search 200 OK (S6) | 18:47:36Z |
| Sources retrieved (SciAm / SpaceLaunchSchedule / Teslarati) | 18:47:38Z / 18:47:41Z / 18:47:44Z |
| Inference synthesis draw 200 OK (S3 :8001) | 18:47:50Z |
| Stored run persisted SUCCESS (`lr_559fc93c…`) | 18:47:57Z |
| Dispatch ledger record completed | 18:48:32Z |
| Client reply received | 18:48:43Z |

## 7. Observations (not blockers, recorded)

- **Finding 1 — routing split NARROWED but not closed (the run-7 finding):** the `intelx_research` tool fired inside the full-brain TOOL_EXECUTION turn for the first time in this series — the split run 8 recorded (full-brain never calls IntelX; fast-path never calls Memora) is no longer absolute on the IntelX side. But no single turn had all four hops SERVED: request 2's Inference escalations both 503'd and its Memora results lost the race; request 3 skipped Memora. Whether a single all-four-served turn is intended routing is a coordinator call.
- **Finding 2 — Inference 503 `provider_degraded` (NEW):** both FRIDAY direct escalations failed with "The request could only be served by a model outside the verified catalogue, which the model-selection policy does not allow" (22.5 s + 49.3 s), while IntelX's synthesis draws from S6 succeeded 200 on the same service minutes apart. The escalation path and the synthesis path behave differently under the model-selection policy; coordinator/owner call. It also explains request 2's 210.8 s wall (vs run 8's 60.8 s).
- **Finding 3 — IntelX retrieval staleness variance:** the same pipeline, the same day, returned 1 stale source (Wikipedia Flight 5, Low confidence) for request 2's tool call and 3 current sources (Moderate) for request 3. The staleness originates in IntelX retrieval, not FRIDAY composition — request 2's reply source card matches its stored run exactly. The tool-arg paraphrase (FRIDAY rewrote the query to 'SpaceX Starship latest test flight news date highlights significance') vs request 3's verbatim user query may contribute; follow-up owed.
- **Finding 4 — Memora 5.0 s join deadline (standing, runs 2/8):** the remote search fired and was served again, and its results lost the race again (6.867 s wall); `recalled_memories: []`.
- **Finding 5 — FRIDAY memory pressure (standing P22-241):** 95.1% → 100.0% of the 512 MB cap during request 2 (486.9 → 511.8 MB); no OOM kill during the run — all four PIDs unchanged post-flight. Forge dispatch `disp_830cca413521` still `dispatched` (M18 FRG-035 cp3, re-dispatched #6, running).
- **Finding 6 — IntelX robots-policy warning:** S6 journal shows `Robots policy unavailable for tavily.com (HTTP 302); denying fetch until retried` at 18:45:33Z and 18:47:46Z — both research legs. It did not block either persist (write_ms 2832.4 / 4661.8), but the recurrence is flagged.
- **Concurrent fleet activity (not this run's):** the S1 journal window also shows P22-714 marker/phrase searches (127.0.0.1, 00:14:16–00:15:00 IST) and P22-739 run-63 marker searches (00:19:12–00:19:26 IST) — other workers' live re-probes running concurrently. None of those lines are claimed as this run's evidence.
- **Post-flight (18:58:11–18:58:31Z):** FRIDAY PID 502743 NRestarts 0 health 200; Inference PID 479087 NRestarts 0 health 200; Memora PID 2689113 NRestarts 0 health 200; IntelX PID 375414 NRestarts 0 health 503 (degraded-by-design, as pre-flight). No restart on any service during the run.

## 8. Files / records

- This evidence: `docs/collaboration/TASK-P22-704-EVIDENCE.md` (this file).
- Chat driver: `docs/collaboration/TASK-P22-704-CHAT-DRIVER.py` (loopback /api/chat, 3 requests, sha256 `8a823068232cdcb2ede35952b384ad3df38e18833b2729eb032c0e91778823db` at delivery).
- Stored-run probe: `docs/collaboration/TASK-P22-704-STORED-RUN-PROBE.py` (S6 read-back, sha256 `80f668c4c375ff31b9b53f53f5ce3bd54e75a0d8796f860288fae7f942e8c072` at delivery).
- Raw replies on S3: `/tmp/p22704_chat_response.json` (req 1), `/tmp/p22704_chat_response2.json` (req 2), `/tmp/p22704_chat_response3.json` (req 3); dispatch ledger snapshot `/tmp/p22704_timeline.json`.
- Hub: claim 7420779342; completion rides the paired verdict (coordinator assigns the verifier).

— Muse TP1, 2026-12-05 ~00:30 IST. Evidence-only PR; no code changed.
