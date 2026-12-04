# TASK-P22-711 — EVIDENCE

**Task:** TASK-P22-711 — Integration: eighth real request FRIDAY to Inference to
Memora/IntelX and back (series B run 8, sequel of run 7, P22-704).
**Assignment:** WATCH610 §5 (hub #3631 comment 7415644710) — M15 queue-2 P22-711
(head P22-713 work leg COMPLETE, PR #3698 OPEN); claim hub #3631 comment
7415787708 (20:53:40 IST); branch `muse15/task-p22-711-integration-run-8` @
`2e519404e` (live main at branch creation).
**Owner:** Muse 15. **Date:** 2026-12-04. **All times IST unless marked Z (UTC).**

## Verdict (honest, five states)

- **Implemented:** N/A (evidence-only run; no code changed).
- **Tested:** YES — three real requests through live FRIDAY, every hop
  verified first-hand on the owning service (below).
- **Merged:** NO (this evidence PR; paired verification owed).
- **Deployed:** N/A.
- **Production-verified:** PARTIAL — the flow is proven live for
  FRIDAY → Memora → Inference → back (request 2, full turn) AND for
  FRIDAY → IntelX → Inference-synthesis → back (request 3, stored SUCCESS
  run), but no single turn in this run exercised all four hops at once: the
  router splits — full-brain turns dispatch Memora + Inference and never
  IntelX; fast-path research dispatches IntelX and skips Memora remote
  recall. That split is the finding, not a silent pass.
- **Acceptance:** MET — one real request flowed FRIDAY → Inference → Memora
  and back, timed, with evidence at each hop (request 2, same standard as
  run 2, P22-603); the IntelX leg, unexercised in run 2, is additionally
  proven live in this run by request 3 (stored run `lr_dbbbda3c…`, SUCCESS).

## 1. Pre-flight health (20:55–20:56 IST, first-hand)

| Service | Host:port | Health | Detail |
|---|---|---|---|
| FRIDAY | S3 :10000 | 200 healthy | PID 502743 (since 14:14:07 UTC), NRestarts 0, load 0.34, disk 34G free, rss ~352 MB |
| Inference | S3 :8001 | 200 healthy | groq/cerebras/openrouter/gemini/nvidia; 19 specialists; PID 479087 (since Dec 03); 0 completions in prior 5 min (clean window) |
| Memora | S1 :8002 | 200 ok | memory/event/vector ok; PID 2689113 (since 20:22:21 IST — restarted since run 2's PID 2237972); load 2.19/3.20/5.20 |
| IntelX | S6 :8005 | 503 degraded | Capability report, no live probe (by design); db connected; mock false; PID 375414 (since 06:34 UTC); load 0.00 |

Bridge healthy (`get_system_info` first try; Oracle 1+2 ONLINE; S2 git
`9f0bb0af6`). Deployed FRIDAY environ (read first-hand, keys not copied):
`INTELX_URL=https://friday-universe.duckdns.org/intelx`,
`MEMORA_URL=https://friday-universe.duckdns.org/memora`,
`INFERENCE_URL=http://127.0.0.1:8001`. S2 Caddy `/intelx*` →
`reverse_proxy 32.236.185.237:8005` (verified first-hand; S6 public IPv4 is
32.236.185.237, confirmed via `curl -4 ifconfig.me`).

## 2. Request 1 — 20:56:50 IST — recall fast-path (routing, not the proof)

- Message: "What do you remember about the FRIDAY-to-Inference-to-Memora
  integration runs in FRIDAY Universe, and what is the latest news about
  SpaceX Starship's most recent test flight …?"
- Sent 15:26:50.387Z; HTTP 200, `time_total=19.37 s`; reply 1,461 B.
- Metadata: `fast_path:true, conversational:true, memory_recall:true,
  remembered_count:2, memory_service_error:null`, `dispatch_ms: 15861.6`,
  `total_ms: 19319.9`.
- FRIDAY journal: primary draw 20 hits 15:26:58Z; full-match retries merged
  2 hits (15:27:02Z, 15:27:08Z). Reply from local store only ("nothing in
  my memory store mentions it" + 2 closest local lines).
- Memora side (S1 journalctl, PID 2689113, first-hand): the remote searches
  WERE served — `GET /v1/memories/search?…&limit=10&min_score=0` 200 OK at
  20:56:57, 20:57:01, 20:57:07 IST, all from 10.0.0.120 (ingress/Caddy).
- Observation (change from run 2): Memora cursor reads now SUCCEED —
  `GET /v1/events/cursor?consumer_id=friday-cloud` 200 OK at 20:56:55 IST
  (and `futuris-cloud-v1` 200 at 20:56:54 IST). Run 2 found 2,214 cursor
  failures with the last at 05:43:12Z and no success lines at all; the
  event-consumption loop is running again. No Inference, no IntelX on this
  request.

## 3. Request 2 — 21:01:10 IST — THE integration request (full turn)

- Message: "What is the latest news about SpaceX Starship's most recent test
  flight? Research it live and give me a short sourced summary of what
  happened, when it flew, and what it means for the program."
- Sent 15:31:10.341Z; HTTP 200, `time_total=60.82 s`; ended 15:32:11Z.
- Metadata: `iterations: 2, request_count: 2, duration_seconds: 57.47,
  intent_classify_seconds: 0.0, local_recall_seconds: 4.145`,
  `memora_context_wall_seconds: 6.417, memora_context_leg_seconds: 6.415,
  memora_self_upgrade_leg_seconds: 6.016, memora_user_model_leg_seconds: 4.098`,
  `success: true, provider: gemini, model: gemini-3.6-flash,
  cost_mode: free_first, task_state: COMPLETED`,
  `dispatch_ms: 57541.6, total_ms: 60793.2`.
- Reply (6,023 B): synthesised brief citing Starship Flight 7 (Jan 16, 2025)
  as "latest", with "Evidence: 1 citation(s) from IntelX."

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Turn received 15:31:12Z; routed `TOOL_EXECUTION` (Score 78.0, Avoided
  External: False) 15:31:20Z; 2 iterations; turn COMPLETED in 57.47 s
  (journal 15:32:09Z); `POST /api/chat` 200 OK 15:32:11Z.

### Hop 2 — Memora remote (S1 :8002): VERIFIED served; results lost the race

- Memora side (S1 journalctl, PID 2689113, first-hand): exactly ONE search
  in the window — `GET /v1/memories/search?q=What%20is%20the%20latest%20news
  %20about%20SpaceX%20Starship%27s%20most%20recent%20test%20flight%3F%20
  Research%20it%20live…&limit=5&min_score=0` 200 OK at 21:01:31 IST
  (15:31:31Z), from 10.0.0.120.
- The reply's `recalled_memories` came from the local store only (1 line: a
  Stratex portfolio snapshot). The remote leg fired and was served; the
  6.4 s Memora context leg again exceeds the 5.0 s join deadline by design
  (run 2's finding, unchanged).

### Hop 3 — Inference (S3 :8001): VERIFIED, twice over

- FRIDAY journal 15:31:50Z: ESCALATION served by Inference — requested
  `openai/gpt-oss-120b`, served `gemini-3.6-flash`, latency 9.9 s, routing
  `complex:complex_kind:research`. Second escalation 15:31:59Z: same model,
  latency 8.8 s.
- Inference side (S3 journalctl, PID 479087, first-hand): exactly TWO
  `POST /v1/chat/completions` in the window — 15:31:50Z (127.0.0.1:52992)
  and 15:31:59Z (127.0.0.1:43568), both 200 OK — matching the two escalation
  lines to the second.
- Note: both escalations record `gemini-3.8-flash experienced 503 high
  demand; failing over to gemini-3.6-flash` (selected model 3.8-flash,
  3→4 consecutive misses, not quarantined).

### Hop 4 — IntelX: NOT exercised on this request (finding, not a pass)

- The reply's "Evidence: 1 citation(s) from IntelX" is NOT backed by a live
  IntelX dispatch in this turn:
  - FRIDAY dispatch ledger (`/api/tasks/timeline`, first-hand): TOTAL 4,
    newest IntelX record `task_23cdc78d7022` created 14:19:52Z (the 14:19
    MCP run) — no record for this turn (FRIDAY PID 502743 started 14:14:07
    UTC, so the ledger covers the whole window).
  - IntelX side (S6 journalctl, PID 375414, first-hand): ZERO entries
    15:30:00–15:33:30Z (`-- No entries --`); only watch cycles at 15:05
    and 15:35. No Tavily, no fetch, no persist line.
  - Stored runs (`list_live_research(20)`, first-hand): newest
    `lr_6c7d814c…` created 14:19:08Z — no run at 15:31Z.
  - FRIDAY journal for the turn window shows only the routing line and the
    two escalation lines — zero tool-execution lines.
- The cited Flight 7 (Jan 16, 2025) as "latest" corroborates it: later
  Starship flights flew in 2025 (Flight 11 in October), so a live retrieval
  in Dec 2026 would not present Flight 7 as the latest. The brief was
  composed by the Inference synthesis from model knowledge, wearing an
  IntelX citation line it did not earn. This is an attribution-integrity
  finding for the coordinator (follow-up owed): the full-turn path can
  render an "Evidence: N citation(s) from IntelX" line with no IntelX
  consultation. It does not change this run's verdict — request 3 proves
  the real IntelX leg below.

## 4. Request 3 — 21:16:15 IST — fast-path research (THE IntelX leg)

- Message (proven P22-559 request-B phrasing): "Research the latest news
  about SpaceX Starship's most recent test flight and report back with
  sources and links."
- Sent 15:46:15.950Z; HTTP 200, `time_total=64.83 s`; ended 15:47:20Z.
- Metadata: `fast_path:true, research_dispatch:true`,
  `intelx: {task_id: task_53e96871ff94, execution_time_ms: 49310,
  citations_count: 2, query: "latest news about spacex starship's most
  recent test flight and report back with sources and links"}`,
  `probe_success:true, duration_seconds: 59.51, task_state: COMPLETED`,
  `dispatch_ms: 59705.1, total_ms: 64806.9`.
- Reply (3,058 B): live brief on Starship IFT-15 — 15th flight, historic
  catch on November 14 — with 2 citations and verbatim-verified quotations.
  Current, unlike request 2's Flight 7.

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Turn processed 15:46:19Z; `POST /api/chat` 200 OK 15:47:20Z. Fast-path
  research dispatch (the `intelx_research` fast path, `fast_paths.py`).

### Hop 2 — IntelX (S6 :8005): VERIFIED, live, stored SUCCESS run

- FRIDAY dispatch ledger (`/api/tasks/timeline`, first-hand): TOTAL 5 — new
  record `task_53e96871ff94`, owner `intelx`, `completed`, created
  15:47:09.290Z. Description matches the dispatched query verbatim.
- IntelX side (S6 journalctl, PID 375414, first-hand), 15:46:26–15:46:46Z:
  Tavily search 200 OK; Google News RSS 200; fetches 200 (SpaceX
  flight-15 page, Scientific American 302→200, SpacePolicyOnline 301→200,
  plus live-updates and Digvid pages); one 403 (mission-reports page);
  `live research persisted run_id=lr_dbbbda3cd37c48c1a529bae3
  status=SUCCESS write_ms=4715.0` at 15:46:46Z.
- Stored run read back verbatim (`fetch_live_research`, first-hand):
  `lr_dbbbda3cd37c48c1a529bae3`, `task_id: task_53e96871ff94` (matches the
  FRIDAY metadata and ledger exactly), `status: SUCCESS`,
  `synthesis_status: succeeded`, `answer_kind: source_attributed_model_draft`,
  `created_at: 2026-12-04T15:46:44`, `synthesis_error: null`,
  `source_count: 2`, 3 findings, `synthesis_provider: inference`,
  `quotes_verified: true`, `semantic_entailment_verified: true`. Sources:
  Scientific American
  (`https://www.scientificamerican.com/article/can-spacex-catch-its-starship/`,
  retrieved 15:46:30.381Z) and SpacePolicyOnline
  (`https://spacepolicyonline.com/news/spacex-catches-a-starship/`,
  retrieved 15:46:34.126Z).

### Hop 3 — Inference (S3 :8001): VERIFIED (IntelX synthesis draw)

- Inference side (S3 journalctl, PID 479087, first-hand): exactly ONE
  `POST /v1/chat/completions` in the window — 15:46:39Z, from
  32.236.185.237 (IntelX-Server via ingress), 200 OK — the IntelX synthesis
  draw (`synthesis_provider: inference`).

### Hop 4 — Memora remote: NOT exercised on this request

- Memora side (S1 journalctl, first-hand): ZERO `memories/search` lines
  21:16:10–21:17:30 IST. The fast-path research dispatch skips the Memora
  remote recall leg entirely (request 3's metadata carries no memory_recall
  field). The Memora leg stands proven from requests 1–2 in this run.

## 5. Timings (request 2 full turn, UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 15:31:10.341Z |
| Routed TOOL_EXECUTION | 15:31:20Z |
| Memora remote search served (200 OK) | 15:31:31Z |
| Inference completion #1 (9.9 s) | 15:31:50Z |
| Inference completion #2 (8.8 s) | 15:31:59Z |
| Turn COMPLETED (57.47 s total) | 15:32:09Z |
| Client reply received | 15:32:11Z |

## 6. Timings (request 3 IntelX leg, UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 15:46:15.950Z |
| Tavily search 200 OK (S6) | 15:46:26Z |
| Sources retrieved (SciAm / SpacePolicyOnline) | 15:46:30Z / 15:46:34Z |
| Inference synthesis draw 200 OK (S3 :8001) | 15:46:39Z |
| Stored run persisted SUCCESS (`lr_dbbbda3c…`) | 15:46:46Z |
| Dispatch ledger record completed | 15:47:09Z |
| Client reply received | 15:47:20Z |

## 7. Observations (not blockers, recorded)

- **Routing split (the run-8 finding):** the IntelX dispatch fires only
  through the fast-path research dispatch; the full-brain TOOL_EXECUTION
  path uses Inference escalations and never calls `intelx_research`, while
  fast-path research never calls Memora remote recall. A single `/api/chat`
  turn hitting all four hops was not observed in this run (nor in run 2).
  Whether that is intended routing is a coordinator call.
- **S2 IntelX is DOWN:** `IntelX.service` on Server 2 inactive
  (MainPID 0), local `:8005` health 000 — verified first-hand 21:11 IST.
  Live IntelX is S6 only; the S2 copy's state is a coordinator/owner
  disposition, not this run's.
- **IntelX DB DPY-4011 recurrences:** S6 journal shows `Database health
  check failed: DPY-4011` at 14:29:59Z and 15:36:53Z — the same signature
  as the TP8 deploy re-dispatch failure. It did not block this run's
  persist (write_ms 4715.0), but the recurrence is flagged.
- **gemini-3.8-flash 503 high demand:** 4 consecutive misses in the
  escalation provenance; both draws failed over to gemini-3.6-flash.
- **FRIDAY memory pressure (standing P22-241):** the request-2 reply's
  proactive notice reports memory at 94.4% → 100.0% of the 512 MB cap;
  Forge dispatch `disp_8cef8e384d6b` still `dispatched` since 14:25:08Z.
- **Request 1 vs request 2 routing:** the same message shape that
  fast-pathed in request 1 (leading "What do you remember…") produced a
  recall-only answer; the pure research phrasing in request 2 produced the
  full turn. The router is phrasing-sensitive, as in runs 1–2.

## 8. Files / records

- This evidence: `docs/collaboration/TASK-P22-711-EVIDENCE.md` (this file).
- Raw replies on S3: `/tmp/p22711_chat_response.json` (req 1),
  `/tmp/p22711_chat_response2.json` (req 2),
  `/tmp/p22711_chat_response3.json` (req 3).
- Hub: claim 7415787708; completion rides the paired verdict
  (coordinator assigns the verifier; PR #3698's verifier is still owed
  separately).

— Muse 15, 2026-12-04 ~21:25 IST. Evidence-only PR; no code changed.
