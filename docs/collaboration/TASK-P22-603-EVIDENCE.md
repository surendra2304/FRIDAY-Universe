# TASK-P22-603 — EVIDENCE (checkpoint 1)

**Task:** TASK-P22-603 — Integration: second real request FRIDAY to Inference to
Memora/IntelX and back, timed (sequel of run 1, TASK-P22-590).
**Assignment:** TP14 queue-2 per WATCH589 (board record next_action); claim hub
#3204 comment 7404445738 (12:44:53 IST); branch
`musetp14/task-p22-603-integration-second-real-request` @ `5dfb7b64` (live main
at branch creation; main advanced 4398b893 → 5dfb7b64 during the claim minute
via the WATCH593 step-2 merge train #3604/#3605/#3608/#3609).
**Owner:** Muse TP14. **Date:** 2026-12-04. **All times IST unless marked Z (UTC).**

## Verdict (honest, five states)

- **Merged:** NO (checkpoint-1 PR filed by this run; paired verdict rides WATCH594/BE87).
- **Deployed:** NO (no code changed; live-proof run only).
- **Production-verified:** PARTIAL — the second request completed the full turn
  (111.12 s, COMPLETED, persisted) through FRIDAY → Memora (remote, served)
  → Inference (synthesis, proven for the first time) → back, with evidence at
  every hop. Two limits stay open: (1) the Memora remote RESULTS still do not
  reach the reply — the 5.0 s join deadline fires the same second the search
  is served; (2) IntelX was not exercised this run — its leg stands proven
  from run 1, not re-proven here.
- **Acceptance:** MET for the flow — a second real request of a different type
  (analytical diagnosis, not live research) flowed FRIDAY → Inference →
  Memora and back, timed, with evidence at each hop. The Memora-merge race is
  the finding, not a silent pass.

## 1. Pre-flight health (12:46–12:47 IST, first-hand)

| Service | Host:port | Health | Detail |
|---|---|---|---|
| FRIDAY | S3 :10000 | 200 healthy | Oracle SELECT 1 ok; disk 34,760.0 MB free; PID 478721 (since Dec 03) |
| Inference | S3 :8001 | 200 healthy | groq/cerebras/openrouter/gemini/nvidia; 19 specialists; PID 479087 (since Dec 03) |
| Memora | S1 :8002 | 200 ok | memory/event/vector ok (oracle_23ai_native_vector); PID 2237972 (since 02:30Z) |
| IntelX | S6 :8005 | 503 degraded | research unknown / NO_LIVE_PROBE; db connected; mock false; PID 375414 (since 06:34Z — restarted ~12:04 IST; run 1 saw PID 304511) |

Bridge healthy (get_system_info ~3.7 s, Oracle 1+2 ONLINE). Mesh hostnames
`memora` / `inference` still UNRESOLVED from S3 (getent rc=2) — same as run 1.
Board #88 read first-hand (3,020,077 B, md5 `56271e79`, live main 4398b893 at
claim; snapshot 11:50 IST).

## 2. Diagnosis — the Memora remote leg (first-hand, refines run 1)

Run 1's follow-up was "point memora_client at the working Memora endpoint".
That is ALREADY TRUE in the deployed FRIDAY process: `/proc/478721/environ`
carries `MEMORA_URL=https://friday-universe.duckdns.org/memora` (and
`FRIDAY_MEMORA_URL` the same). FRIDAY's `MemoraClient`
(`FRIDAY/src/friday/memory/memora_client.py:173`) reads `MEMORA_URL` with the
`http://memora:8000` default only when the var is absent — so the client is
already pointed at the ingress, not at the dead mesh hostname.

What actually fails is the RACE, not reachability:

- Remote recall leg: `GET {base_url}/v1/memories/search?q=...&limit=...&min_score=0`
  on a worker thread with a 15.0 s `recall_timeout`; the caller joins with a
  5.0 s `recall_join_deadline` and takes the local answer when the thread is
  still alive (memora_client.py:882, :939). The code comment itself measures
  "read-only hybrid search 11.2s on the loaded host" — longer than the 5.0 s
  deadline by design. The remote leg is structurally too slow to win.
- Cursor reads: `GET {base_url}/v1/events/cursor?...` with a 3.5 s timeout
  (:363). `Memora cursor read failed (URLError)` — 2,214 occurrences in
  friday.log (Nov 12 → Dec 4), last at 05:43:12Z; ZERO cursor lines of any kind
  after that — the event-consumption loop has not run since 05:43:12Z (no
  success lines exist either; 2,544 event-consumption lines total, all
  failures). The cursor failure is standing, last observed 11:13 IST.
- Ingress Memora health from S3: 200 in 0.98 s. Keyless search via ingress:
  401 (auth required, expected — FRIDAY holds the key in-process; not used here).
- Remote-recall deadline misses in the journal: 75 total, latest before this
  run 06:49:11Z (12:19 IST).

## 3. Request 1 — 12:51:37 IST — recall fast-path (routing, not the proof)

- Message: "Based on what you remember about the Memora remote-recall problem
  in FRIDAY Universe, what is the current status of the remote recall leg and
  what should we do next?"
- Sent 07:21:37.936Z; HTTP 200, `time_total=21.06 s`; reply 454 B.
- Metadata: `fast_path:true, conversational:true, memory_recall:true,
  remembered_count:2, memory_service_error:null`, `total_ms: 21033.4`
  (dispatch 17739.9). Reply: no stored match for the query words; 2 closest
  local lines (P9-10 production-verification probe 14:29 IST; an agent update).
- FRIDAY journal: primary draw 07:21:44Z; full-match retry merged 2 hits
  07:21:51Z; "Memora remote recall exceeded the 5.0s join deadline; answering
  from the local store" 07:21:57Z; tokenized retry merged 07:21:57Z.
- Memora side (S1 journalctl, PID 2237972, first-hand): the remote searches
  WERE served — `GET /v1/memories/search?q=Based%20on%20what%20you%20remember
  %20about%20the%20Memora%20remote-recall%20problem...&limit=10&min_score=0`
  200 OK at 12:51:44, 12:51:50 IST, plus the tokenized retry
  `q=my%20based%20memora%20remote-recall%20problem%20friday%20universe%20
  current%20status%20remote%20recall%20leg%20should%20next&limit=10&min_score=0`
  200 OK at 12:52:00 IST — all from 10.0.0.120 (ingress/Caddy) — but the
  results were not merged: every draw's 5.0 s join fired first and the reply
  used local-store lines only.
- Finding: the remote leg is REACHABLE and SERVED (200 OK ×3); it loses the
  5.0 s race. The failure mode is deadline-vs-latency, not URLError.

## 4. Request 2 — 12:54:47 IST — THE integration request (full turn, all hops timed)

- Message: "Explain why the Memora remote recall leg keeps missing its
  five-second join deadline even though Memora serves the searches, and
  recommend the smallest change that would let the remote results win the
  race. Use the measured timings."
- Sent 07:24:47.321Z (server-side background; bridge 120 s cap dodge).
  HTTP 200, `time_total=114.45 s`; ended 07:26:41.780Z.
- Metadata: `iterations: 4, request_count: 4, duration_seconds: 111.12,
  intent_classify_seconds: 0.0, local_recall_seconds: 4.663`,
  `memora_context_wall_seconds: 6.656, memora_context_leg_seconds: 6.641,
  memora_self_upgrade_leg_seconds: 1.575, memora_user_model_leg_seconds: 1.64`,
  `success: true, provider: gemini, model: gemini-3.6-flash,
  cost_mode: free_first, task_state: COMPLETED`.
- History entry `9585fc6c-2bde-4ed6-b5c7-49ea1c2b527e`, timestamp
  2026-12-04T07:24:47.343234Z — exchange persisted.
- Reply (5,632 B): synthesised architectural diagnosis — dual timeout/deadline
  architecture (15.0 s `recall_timeout` vs 5.0 s `recall_join_deadline`),
  remote search typically 6–12 s vs local SQLite <50 ms, join expires at
  exactly 5.0 s so only local results proceed; recommends adjusting
  `FRIDAY_MEMORA_RECALL_TIMEOUT` / `FRIDAY_MEMORA_RECALL_JOIN_DEADLINE_S`.
  The reply's numbers match the independent code reading in §2 exactly.

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Turn received 07:24:49Z; routed `MEMORY_RETRIEVAL` (Score −14.9, Avoided
  External: True) 07:24:57Z; 4 iterations; turn COMPLETED in 111.12 s
  (journal 07:26:40Z); exchange persisted to conversation history.

### Hop 2 — Memora remote (S1 :8002): VERIFIED served; results lost the race

- FRIDAY journal 07:25:09Z: "Memora remote recall exceeded the 5.0s join
  deadline; answering from the local store".
- Memora side (S1 journalctl, PID 2237972, first-hand — note S1's clock is IST,
  so the query used IST times): exactly ONE search in the window —
  `GET /v1/memories/search?q=Explain%20why%20the%20Memora%20remote%20recall%20
  leg%20keeps%20missing%20its%20five-second%20join%20deadline%20even%20though%20
  Memora%20serves%20the%20searches...&limit=5&min_score=0` 200 OK at
  12:55:09 IST (07:25:09Z), from 10.0.0.120 (ingress/Caddy).
- The search was served at the exact second the 5.0 s join fired — a
  photo-finish the remote leg loses by design (search ~5 s vs deadline 5.0 s).
  The turn proceeded on local context; the remote results were not merged.
- (Correction note: two earlier S1 queries returned zero because they passed
  UTC times to journalctl on an IST-clock host; the IST-timed re-query found
  the line. The zero was a query artifact, not an absence.)

### Hop 3 — Inference (S3 :8001): VERIFIED for FRIDAY's own synthesis — first time

- FRIDAY journal 07:25:43Z: ESCALATION served by Inference —
  requested `openai/gpt-oss-120b`, served `gemini-3.6-flash`, latency 14.1 s,
  routing `complex:tool_chain_depth:3`. Second escalation 07:26:09Z: same
  model, latency 25.5 s, `tool_chain_depth:4`.
- Inference side (S3 journalctl, PID 479087, first-hand): exactly TWO
  `POST /v1/chat/completions` in the window — 07:25:43Z (127.0.0.1:47640)
  and 07:26:09Z (127.0.0.1:44980), both 200 OK — matching the two escalation
  lines to the second, clients on S3 loopback (FRIDAY itself).
- This closes run 1's open gap: run 1 could NOT establish FRIDAY's own
  synthesis going through Inference :8001 (its only completion was IntelX's).
  Run 2 establishes it twice over.
- Baseline: exactly one completion since 07:00Z before request 2 (07:08:30Z,
  32.236.185.237) — clean window, no other completions in range.

### Hop 4 — Tools inside the turn: VERIFIED

- `list_dir` approved + executed 07:25:22Z (0.16 s, Success True).
- `search_memory` approved + executed 07:25:27Z (query 'Memora remote recall
  join deadline five-second', 1.98 s, Success True).
- `read_file` ×3 at 07:25:43Z (two Success False, one True).

### Hop 5 — IntelX: NOT exercised this run

- The request type needed memory + reasoning, not live research; no
  `intelx_research` call fired. IntelX's leg stands proven from run 1
  (live research run `lr_e77d961c`, SUCCESS) and is not re-proven here.

### Hop 6 — Return to FRIDAY and reply: VERIFIED

- Reply synthesised from local Memora context + tool reads + Inference
  (gemini-3.6-flash), persisted to conversation history (entry above), turn
  COMPLETED.

## 5. Timings (request 2, UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 07:24:47.321Z |
| Routed MEMORY_RETRIEVAL | 07:24:57Z |
| Memora remote search served (200 OK) / join deadline fired | 07:25:09Z |
| Tool `search_memory` completed | 07:25:27–29Z |
| Inference completion #1 (14.1 s) | 07:25:43Z |
| Inference completion #2 (25.5 s) | 07:26:09Z |
| Turn COMPLETED (111.12 s total) | 07:26:40Z |
| Client reply received | 07:26:41.780Z |

## 6. Observations (not blockers, recorded)

- FRIDAY memory: P22-159 spike END 07:19:38Z — peak 512.0 MB (100%) for 30 s;
  same standing pressure as run 1 (97.1% at 04:36:22Z). Turn still completes.
- The fix the reply recommends (raise `FRIDAY_MEMORA_RECALL_JOIN_DEADLINE_S`
  and/or lower the remote search latency) is a config change on the live
  FRIDAY service — filed here as evidence, not applied by this run; it rides
  a code/config PR + deploy, not a live edit.
- No exception in the FRIDAY journal in request 1's precise window
  (07:21:30–07:22:05Z); an earlier traceback sighting was a sloppy-awk
  artifact (string comparison matched out-of-window lines).

## 7. Files / records

- This evidence: `docs/collaboration/TASK-P22-603-EVIDENCE.md` (this file).
- Raw replies on S3: `/tmp/tp14_p22_603_chat_response.json` (req 1),
  `/tmp/tp14_p22_603_chat_response2.json` (req 2).
- Hub: claim 7404445738; checkpoint status rides the paired verdict
  (WATCH594/BE87).

— Muse TP14, 2026-12-04 ~13:00 IST. Evidence-only PR; no code changed.
