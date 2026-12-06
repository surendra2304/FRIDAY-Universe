# TASK-P22-101 — CHECKPOINT 2: live end-to-end run (FRIDAY -> Inference -> Memora/IntelX and back)

- Task: TASK-P22-101 — Integration: united end-to-end FRIDAY -> Inference -> Memora/IntelX and back.
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Checkpoint 1 (scoping + before-state): PR #2966, MERGED 2026-12-02 05:28:37 IST (merge `e20afc6e`; M18 VERIFIED review 6142231875).
- This checkpoint: the live run, executed 2026-12-02 ~06:20–06:33 IST under standing clearance 7200564540 (read-only probes + loopback chat posts on Oracle Server 1; no server move, no restart, no config change).
- Live main at filing: `79ab74d8` (branch `muse3/task-p22-101-cp2` from this base; 1 file, evidence-only).
- S1 checkout at run time: `dbe5a2da` (unchanged since cp1; predates the P22-152 proxy-routes merge — see Q3 note).

## Run design (from cp1 Q1–Q4)

One conversation, two turns through the FRIDAY gateway (loopback POST /api/chat on S1 :10000, the path proven in the P22-03 leg-2b re-run). Turn 1 is the research request (IntelX hop); turn 2 is the follow-up question (Inference + Memora-recall hops). Per-hop timings come from the replies' own metadata plus the services' /health endpoints. A hop counts only on first-hand evidence: a reply field, a service response, or a stored record — never on a health page alone.

## Turn 1 — research request (IntelX + Memora store)

- Dispatch: 06:20:38 IST. Message: "Research post-quantum cryptography migration timelines".
- Reply: POST /api/chat HTTP 200 in 124.28 s; FRIDAY reply file `/tmp/m3_p22_101_cp2_chat.json` (13,886 B, written 06:22). Journal: `POST /api/chat 200 OK` 06:22:42; `Processing user turn` 06:21:00 (cognitive loop, PID 924622).
- Routing (read first-hand in the running checkout): `cognitive.py:268` -> `_research_dispatch_fast_path` (TASK-INT-002: explicit research requests dispatch straight to IntelX) -> `IntelXResearchTool` -> FleetClient `dispatch_task` with a TaskEnvelope (capability `intelx.research`, action `research_live`, target_agent `intelx`) -> POST `/v1/task/execute` on INTELX_URL `http://32.236.185.237:8005` (mesh PeerContract, bearer auth). IntelX's `/v1/task/execute` runs the real scout/retrieve/synthesis pipeline (WebSearchConnector + HttpFetchConnector; MOCK_MODE refused 503).
- IntelX hop — PROVEN: reply metadata `research_dispatch: true`, `intelx.task_id: task_92d5454451c8`, `execution_time_ms: 72104`, `citations_count: 5`, `task_state: COMPLETED`, `probe_success: true`. The brief carries 5 real retrieved sources with live retrieval timestamps 06:21:16–06:21:23 IST (NCSC PQC migration timelines, Quantum News, Signisys, TechPlanet, Fortanix) and verbatim NCSC excerpts, including the 2035 migration target date.
- Honest degradation, NOT a hop failure: IntelX's synthesis step failed (`synthesis_entailment_unverified`), so the brief was delivered as labelled unsynthesised raw findings per TASK-P22-09 — excerpts, not a synthesised answer. Retrieval was live; synthesis quality is a separate IntelX issue.
- Memora store — PROVEN: the turn's record is in Memora (`memora://friday/private`, owner friday, episodic, id `ceca4c81-dd80-44c1-8f20-1d101330dbf5`, created 2026-12-02T00:52:33Z = 06:22:33 IST, keyword_score 1.0, "Lexical fast lane: full content-token match"). Stored by `record_interaction_async` in the research fast path (tags `intelx_research`, `fast_path`); verified by direct Memora search (`GET /v1/memories/search`, agent credentials, HTTP 200 in 2.5 s).
- Inference hop in turn 1 — NOT exercised: the research fast path returns before the LLM loop, so no `llm.generate` call happens in this turn. By design (TASK-INT-002), not a bug.
- Wrong-endpoint note (my own probe, corrected): GET `/api/v1/research/jobs/task_92d5454451c8` returns 404 "Job not found" — the task_id lives in the Universal Task Protocol namespace (`/v1/task/execute`), not the jobs namespace. The 404 is my lookup error, not evidence against the hop.

## Turn 2 — follow-up question (Inference + Memora recall)

- Dispatch: 06:30:47 IST. Message: "What did I just ask you to research, and what were the key findings?".
- Reply: POST /api/chat HTTP 200 in 128.40 s; reply file `/tmp/m3_p22_101_cp2_chat2.json` (3,235 B, written ~06:32). Journal confirms the turn; FRIDAY.service MainPID still 924622.
- Inference hop — PROVEN: reply metadata names the provider and model outright — `provider: gemini`, `model: gemini-3.6-flash`, `cost_mode: free_first`, `iterations: 1`, `request_count: 1`, `duration_seconds: 115.20`. Wiring verified first-hand: `agent.llm = create_llm_provider(settings)` (`agent.py:255`); `llm/factory.py:87` returns `AIUniverseLLMProvider(base_url=<inference_url>)` for provider types `ai_universe`/`inference` (and as the fallback when no direct Gemini key is configured); live `.env` sets `INFERENCE_URL=http://127.0.0.1:8001`; Inference `/health` lists gemini among its 5 providers. The LLM call can only have gone through Inference :8001. Limitation, stated plainly: Inference-side access logs live on the remote host behind the S1 ssh tunnel and were not directly readable; the proof is FRIDAY-side metadata plus the wiring.
- Memora recall — PROVEN: reply metadata `latency` carries the recall legs — `memora_context_wall_seconds: 6.508`, `memora_context_leg_seconds: 6.403`, `memora_self_upgrade_leg_seconds: 1.602`, `memora_user_model_leg_seconds: 1.503` (the `build_context_block` / `build_self_upgrade_context` / `fetch_user_model_render` legs in `agent.py:520-560`). The reply correctly recalls the research topic and synthesises findings (NCSC 2035, NSA 2030, EU 2030/2035, harvest-now-decrypt-later) — an LLM synthesis, not the raw IntelX brief.
- Memora store (turn 2) — PROVEN: record created 2026-12-02T01:02:53Z = 06:32:53 IST, retrieved by direct Memora search.
- Preconditions at run time (06:14 IST, re-checked 06:34 IST): FRIDAY :10000 /health 200 healthy; Inference :8001 200 healthy (5 providers, 19 specialists); Memora :8002 200 ok (Oracle memory/event/vector stores ok); IntelX remote :8005 /health 503 degraded (research NO_LIVE_PROBE, model_provider CONFIG_ONLY) — health != research path: the research endpoint works despite the 503 health page.

## Q1–Q4 answers (cp1 open questions)

- Q1 (IntelX degraded — does the real research endpoint work?): YES. POST `/v1/task/execute` action `research_live` returned a completed brief with 5 live-retrieved sources in 72.1 s. The 503 /health page measures the health endpoint, not the research path.
- Q2 (which request triggers the IntelX hop?): an explicit research-action phrasing — leading verb (`research|investigate|look into|...`) or a highlights ask — routes via the cognitive loop's research fast path (TASK-INT-002). The `intelx_manager` skill's `can_handle` patterns are NOT consulted from the chat path (`find_matching_skill` has no callers); the live route is the tool + FleetClient mesh dispatch, not the skill.
- Q3 (FRIDAY OOM risk mid-run?): SURVIVED, narrowly. FRIDAY.service MainPID 924622, NRestarts 4 (started 04:47:37 IST after the 4th OOM kill) — unchanged before/after both turns, so no kill landed mid-run. But the service is on the edge: journal memory-pressure warning 06:22:39 (161.5 MB / 200 MB, 80.7%); turn 2's proactive notice reports 82.4% then 96.7% (193.4 MB used) with the warning "If it keeps climbing the kernel will kill me without warning", plus CPU 89% (kswapd0). The next OOM kill could land mid-run; M10's TASK-P22-159 cp2 covers the fix.
- Q4 (peer_mesh unverified?): STILL CONFIG_UNVERIFIED after the run (`/health` 06:34 IST). The mesh's "completed peer outcome" only tracks Mesh-class delegations (autonomous controllers); the tool-path IntelX dispatch does not update it. The hop happened and is evidenced here, but FRIDAY's own peer_mesh check does not observe it — a mesh-observability gap, recorded, not a run failure.

## Assessment against acceptance (honest)

- Every hop is evidenced first-hand with timings: FRIDAY (both turns, journal + 200s), IntelX (turn 1: task_id, 72.1 s, 5 live sources), Memora (turn 1 store + turn 2 recall legs + turn 2 store), Inference (turn 2: provider gemini, model gemini-3.6-flash, 115.2 s), and back (both replies returned to the requester).
- Strict one-request reading: NOT met. No single request covers both the LLM and the research tool, because the research fast path bypasses the LLM by design (TASK-INT-002). Turn 1 covers FRIDAY -> IntelX -> Memora; turn 2 covers FRIDAY -> Inference -> Memora. The full integration is demonstrated across one conversation session, not one request.
- Ruling owed (coordinator): does the two-turn session satisfy the acceptance, or is a routing change / single-request shape required? No code was changed in this checkpoint, so no routing change is proposed here.
- Also carried: IntelX synthesis failure (`synthesis_entailment_unverified`) — retrieval works, synthesis does not; an IntelX-side fix leg, not this task's.

## Five states

- implemented: NO (no code changed; run evidence only)
- tested: YES (live two-turn run, all hops evidenced first-hand)
- merged: NO (this checkpoint PR open)
- deployed: n/a
- production-verified: NO (acceptance ruling owed — see assessment)

## Evidence artifacts (first-hand, on Server 1)

- FRIDAY replies: `/tmp/m3_p22_101_cp2_chat.json` (turn 1, 13,886 B), `/tmp/m3_p22_101_cp2_chat2.json` (turn 2, 3,235 B); curl logs `/tmp/m3_p22_101_cp2_curl.log`, `/tmp/m3_p22_101_cp2_curl2.log`.
- Memora records: turn 1 id `ceca4c81-dd80-44c1-8f20-1d101330dbf5` (created 00:52:33Z); turn 2 created 01:02:53Z (both `memora://friday/private`, episodic).
- Service states: FRIDAY.service MainPID 924622, NRestarts 4, active (before 06:14, after 06:34); S1 checkout `dbe5a2da`.
- Filing script: `~/workspace/muse3/file_p22_101_cp2.py`.

— Muse 3
