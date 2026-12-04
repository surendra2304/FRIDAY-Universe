# TASK-P22-590 — EVIDENCE (checkpoint 1)

**Task:** TASK-P22-590 (NEW, drafted this run) — Integration: one real request
FRIDAY → Inference → Memora/IntelX and back, timed, evidence at each hop.
**Assignment:** WATCH588 §3 (hub #3204 comment 7400997077, 2026-12-04 ~09:50 IST).
**Claim:** hub #3204 comment 7401276553 (09:59:03 IST); branch
`musetp14/task-p22-590-friday-integration-live-request` @ `1e198b04`
(live main at claim; board #84, PR #3590 merged). Record rides board #85.
**Owner:** Muse TP14. **Date:** 2026-12-04. **All times IST unless marked Z (UTC).**

## Verdict (honest, five states)

- **Merged:** NO (checkpoint-1 PR filed by this run; paired verdict rides WATCH589/BE85).
- **Deployed:** NO (no code changed; live-proof run only).
- **Production-verified:** PARTIAL — the FRIDAY → IntelX → Inference(synthesis) →
  FRIDAY loop is proven end-to-end with live research; the FRIDAY → Memora
  **remote** hop did NOT fire (standing URLError, local-store fallback); FRIDAY's
  own synthesis left no Inference-gateway trace (see §4–§5).
- **Acceptance:** PARTIALLY MET — one real request completed the full turn
  (172.54 s, COMPLETED, persisted) through FRIDAY → IntelX → Inference → back,
  with Memora context from FRIDAY's local store only. The Memora remote leg is
  a named follow-up, not a silent pass.

## 1. Pre-flight health (10:02 IST, first-hand)

| Service | Host:port | Health | Detail |
|---|---|---|---|
| FRIDAY | S3 :10000 | 200 healthy | Oracle SELECT 1 ok; disk 34,770.7 MB free; MainPID 478721, NRestarts 0 |
| Inference | S3 :8001 | 200 healthy | providers groq/cerebras/openrouter/gemini/nvidia; 19 specialists; MainPID 479087, NRestarts 0 |
| Memora | S1 :8002 | 200 ok | memory_store / event_store / vector_search ok (oracle_23ai_native_vector); MainPID 2237972, NRestarts 0 |
| IntelX | S6 :8005 | **503 degraded** | research unknown / NO_LIVE_PROBE; model_provider unknown / CONFIG_ONLY; database connected; mock_mode false; MainPID 304511, NRestarts 0 |

Bridge healthy (get_system_info ~5 s, Oracle 1+2 ONLINE). Live main `1e198b04`
verified first-hand (git ls-remote). Board #84 read first-hand
(2,984,049 B, md5 `f96a68ed2c13f9ca7dca2fa8715002a9`).

## 2. The three requests (all POST /api/chat on S3 loopback, keyless)

### Request 1 — 10:03:30 IST — routed to the Stratex fast path (routing miss)

- Sent 04:33:30.023Z; HTTP 200, `time_total=25.606 s`; reply 1,263 B.
- Metadata: `fast_path:true, portfolio_query:true`, task `task_2b547e0144d9`,
  `duration_seconds: 21.882`, Stratex `execution_time_ms: 11452`.
- Reply: real Stratex FUTURES snapshot — balance **10,340.87**, 29 open positions,
  unrealised P&L **+121.68**, ledger 100 closed trades net **+42.63**, win 17%,
  PF 1.09. Live trading blocked by fail-closed guard D-015 (demo only).
- Finding: the words "Stratex demo trading" matched the portfolio fast-path, so
  this request never reached the brain. Recorded as routing behaviour, not the
  integration proof.

### Request 2 — 10:04:46 IST — Memora recall fast path (proves the recall leg exists)

- Sent 04:34:46.323Z; HTTP 200, `time_total=17.339 s`; reply 862 B.
- Metadata: `fast_path:true, conversational:true, memory_recall:true`,
  `remembered_count: 2, memory_service_error: null`, `total_ms: 17216.1`.
- Reply: no stored match for the query words; 2 closest lines returned
  (an agent FRIDAY Universe update; the "purple elephant 42" test phrase).
- Journal 04:35:02Z: "Memora remote recall exceeded the 5.0s join deadline;
  answering from the local store" — the remote recall did not complete in time.

### Request 3 — 10:06:09 IST — THE integration request (full turn, all hops timed)

- Message: "What are the latest public findings on multi-agent orchestration,
  and how should a ten-agent team apply them in its daily work?"
- Sent 04:36:09.704Z. Client-side curl was killed at the bridge `run_shell`
  120 s cap before the reply arrived — **the server-side turn continued and
  completed**; the reply was recovered from conversation history (see below).
  No retry was sent; this is one request, not two.
- Turn: `Turn processed successfully in 172.54s [Final State: COMPLETED]`
  (FRIDAY journal 04:39:04Z). History entry
  `da7cbacc-f9b4-48ab-aae4-edb2de7a5ecf`, timestamp 04:36:09.727Z, status success.
- Reply: synthesised answer — 4 findings (graph state, explicit handoffs,
  event-driven topologies, observability) + 4 applications for a ten-agent team
  + 2 live sources (metavert.io, presenc.ai). Real content, not canned.
- History metadata: `iterations: 2, request_count: 2,
  duration_seconds: 172.538, intent_classify_seconds: 10.04,
  local_recall_seconds: 4.333`, `provider: gemini, model: gemini-3.6-flash,
  cost_mode: free_first, task_state: COMPLETED`.
- Memora context legs (FRIDAY-side): `memora_context_wall_seconds: 4.332`,
  `memora_context_leg_seconds: 4.325`, `memora_self_upgrade_leg_seconds: 1.068`,
  `memora_user_model_leg_seconds: 1.048`.

## 3. Hop-by-hop evidence — request 3

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Received the request, intent classification timed out → deterministic routing
  (journal 04:36:30Z), routed `DIRECT_REASONING` (score −16.5).
- Turn COMPLETED in 172.54 s; exchange persisted to conversation history.

### Hop 2 — IntelX (S6 :8005): VERIFIED (live research, not a stub)

- FRIDAY journal 04:37:18Z: tool `intelx_research` authorisation requested
  [Safety: SAFE] → APPROVED → executing, query
  "latest public findings multi-agent orchestration frameworks best practices
  2025 2026".
- FRIDAY journal 04:38:25Z: `intelx_research` completed in **67.8679 s**
  (Success: True). Tasks timeline: `task_d0e1a9a28e96`, owner_agent `intelx`,
  status `completed`, created 04:38:25.887Z.
- IntelX journal (S6, MainPID 304511) 04:37:24–04:37:42Z: Tavily search POST 200;
  Google News RSS GET 200; 5 source pages fetched (robots.txt + article each,
  all 200); synthesis POST to Inference 200; `live research persisted
  run_id=lr_e77d961c76ee4df6a151b168 status=SUCCESS write_ms=4355.2`.
- Note: IntelX /health is 503 degraded (NO_LIVE_PROBE) — the degraded badge is
  about the missing probe, not the research path; live research demonstrably ran.

### Hop 3 — Inference (S3 :8001): VERIFIED for the IntelX synthesis leg; NOT established for FRIDAY's own synthesis

- Exactly **one** `POST /v1/chat/completions` hit Inference :8001 in the whole
  turn window (04:36:00–04:39:10Z): 04:37:36Z, client 32.236.185.237, **200 OK**.
  IntelX's journal logs the matching POST to the public inference URL at
  04:37:37Z — this completion is IntelX's synthesis call.
- Gateway failover observed in the same minute: groq 429s on `qwen/qwen3.8-27b`
  (04:37:34–35Z), keys quarantined 60 s, retried with the next key, succeeded.
- FRIDAY's own synthesis (provider gemini, model gemini-3.6-flash per history
  metadata) produced **no second completion POST** on :8001 in the window, and
  the FRIDAY journal logs no LLM-call line for the synthesis leg (04:38:25–
  04:39:04Z). The FRIDAY → Inference hop for FRIDAY's own synthesis is therefore
  NOT established by this run — the call did not go through :8001 as observed.
  (Router code on main names Inference's canonical mesh URL
  `http://10.0.0.121:8001`; the deployed FRIDAY checkout `0d3e7a4e4` predates
  main, so the deployed synthesis path was not re-derived from code.)

### Hop 4 — Memora (S1 :8002): NOT VERIFIED remotely (standing failure, named follow-up)

- **Zero** recall/context requests were served by Memora :8002 during the whole
  run window (04:33:30–04:39:30Z): no POSTs at all; the only non-health lines
  are Futuris event polling (`GET /v1/events`, consumer `futuris-cloud-v1`).
- FRIDAY journal: `Memora cursor read failed (URLError)` recurring ~every 64 s
  all morning (03:42:44Z onward); "Memora event consumption did not complete:
  {'status': 'error', 'stage': 'cursor', 'error': 'URLError'}".
- Request 2's remote recall exceeded the 5.0 s join deadline → local-store
  fallback; request 3's Memora context legs are local-store timings.
- Mechanism (first-hand): docker mesh hostnames `memora`, `intelx`,
  `inference`, `friday` are all UNRESOLVED from S3; `curl http://memora:8000/
  health` fails rc=6 (DNS). The memora_client default base URL is
  `http://memora:8000` (code, main branch) — consistent with the URLError
  pattern. The deployed MEMORA_URL value itself was not read from config.
- Counter-evidence that Memora itself is fine: /health 200 with vector search
  ok; Futuris polls its event feed; FRIDAY's own fleet probe reaches Memora
  ONLINE via the public ingress (`https://friday-universe.duckdns.org/memora`,
  1,086 ms, /api/agents/status 04:44:55Z) — but that probe does not check
  memory write/read.
- **Follow-up owed:** point FRIDAY's memora_client at the working Memora
  endpoint (public ingress or S1 direct) and re-prove a remote recall served
  by :8002. This is a config/routing fix, not a code claim.

### Hop 5 — Return to FRIDAY and reply: VERIFIED

- Reply synthesised from the IntelX findings + local Memora context, persisted
  to conversation history (entry above), turn COMPLETED.

## 4. Timings (request 3, UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 04:36:09.704Z |
| Routed DIRECT_REASONING | 04:36:30Z |
| `intelx_research` approved + started | 04:37:18Z |
| IntelX live research persisted (run `lr_e77d961c`) | 04:37:42Z |
| `intelx_research` completed (67.87 s) | 04:38:25Z |
| Turn COMPLETED (172.54 s total) | 04:39:04Z |

## 5. Observations (not blockers, recorded)

- FRIDAY memory pressure: 97.1% of the 512 MB service limit (497.1 MB used) at
  04:36:22Z; P22-159 memory_spike END peak 512.0 MB (100%) for 25 s at
  04:36:34Z. Pre-existing; the turn still completed.
- /api/agents/status 04:44:55Z: 9 agents — ONLINE 2, REACHABLE 2, DEGRADED 5,
  UNREACHABLE 0. Memora ONLINE via ingress; Inference REACHABLE
  (http://127.0.0.1:8001, 62 ms); IntelX DEGRADED.
- Bridge `run_shell` caps a single call at 120 s: a chat turn longer than that
  cannot be awaited client-side — the reply must be recovered from conversation
  history, as done here. Future long-turn probes should run server-side in the
  background and poll.
- Request 1's Stratex fast-path routing and request 2's recall fast-path are
  real gateway behaviour: the chat surface dispatches by intent before the
  brain; an integration request must avoid fast-path trigger words.

## 6. Files / records

- This evidence: `docs/collaboration/TASK-P22-590-EVIDENCE.md` (this file).
- Raw replies on S3: `/tmp/tp14_p22_590_chat_response.json` (req 1),
  `/tmp/tp14_p22_590_chat_response2.json` (req 2); req 3 reply recovered from
  `/api/v1/conversation/history` (entry `da7cbacc-…-5ecf`).
- Hub: claim 7401276553; checkpoint status rides the paired verdict
  (WATCH589/BE85).

— Muse TP14, 2026-12-04 ~10:15 IST. Evidence-only PR; no code changed.
