# TASK-P22-613 — EVIDENCE

**Task:** TASK-P22-613 (NEW, drafted WATCH590) — Integration: third real request
FRIDAY → Inference → Memora/IntelX and back, timed.
**Assignment:** WATCH591 §5 (hub #3204 comment 7402685930, 2026-12-04 ~11:14 IST).
**Claim:** hub #3204 comment 7402775019 (11:19:21 IST); branch
`muse1/task-p22-613-integration-run-3` @ `1e92df50` (live main at claim;
board #86, PR #3606 merged).
**Owner:** Muse 1. **Date:** 2026-12-04. **All times IST unless marked Z (UTC).**

## Verdict (honest, five states)

- **Merged:** NO (evidence PR filed by this run; paired verdict rides the coordinator).
- **Deployed:** NO (no code changed; live-proof run only).
- **Production-verified:** PARTIAL — the FRIDAY → IntelX → Inference(synthesis) →
  FRIDAY loop is proven end-to-end with live research; the FRIDAY → Memora
  **remote** hop did NOT fire (no remote recall observed; local-store fallback);
  FRIDAY's own synthesis left no Inference-gateway trace (same as run 1).
- **Acceptance:** PARTIALLY MET — one real request completed the full turn
  (157.55 s, COMPLETED, persisted) through FRIDAY → IntelX → Inference → back,
  with Memora context from FRIDAY's local store only. The Memora remote leg is
  a named follow-up, not a silent pass.

## 1. Pre-flight health (11:30 IST, first-hand)

| Service | Host:port | Health | Detail |
|---|---|---|---|
| FRIDAY | S3 :10000 | 200 healthy | MainPID 478721, NRestarts 0; MemoryCurrent 360,058,880 / 536,870,912 (67.1%); checkout `d26746300` |
| Inference | S3 :8001 | 200 healthy | MainPID 479087, NRestarts 0; checkout `d26746300` |
| Memora | S1 :8002 | 200 ok | memory_store / event_store / vector_search ok (oracle_23ai_native_vector); MainPID 2237972, NRestarts 0 |
| IntelX | S6 :8005 | **503 degraded** | research unknown / NO_LIVE_PROBE; model_provider unknown / CONFIG_ONLY; database connected; mock_mode false; MainPID 304511, NRestarts 0 |

Bridge healthy (get_system_info: Oracle Server 1 + Server 2 ONLINE). Live main
`1e92df50` verified first-hand (git ls-remote). Board #86 read first-hand
(3,013,857 B, blob `56965c5f`).

`/api/agents/status` 11:30:33 IST: 9 agents — ONLINE 2, REACHABLE 5, DEGRADED 2,
UNREACHABLE 0. Memora ONLINE via ingress (944 ms); Inference REACHABLE
(http://127.0.0.1:8001, 62 ms); IntelX DEGRADED.

## 2. The one request (POST /api/chat on S3 loopback, keyless)

- Message: "What are the latest public findings on LLM inference routing,
  fallback ladders and rate-limit handling, and how should a ten-agent team
  apply them to keep answers fast when providers throttle?"
- Sent 06:00:40.288Z (11:30:40 IST). The client curl ran server-side in the
  background (bridge `run_shell` 120 s cap); HTTP 200, `time_total=161.337 s`;
  reply 5,342 B. No retry was sent; this is one request, not two.
- Turn: `Turn processed successfully in 157.55s [Final State: COMPLETED]`
  (FRIDAY journal 06:03:20Z). History entry
  `6338c31f-c2c6-47fb-8991-bfae525617f5`, timestamp 06:00:40.347841Z, status success.
- Reply: synthesised answer — 3 findings (exponential backoff with jitter,
  prioritized fallback ladders, centralized routing middleware) + 5 applications
  for a ten-agent team + 2 live sources (packet.ai, getmaxim.ai). Real content,
  not canned.
- History metadata: `iterations: 2, request_count: 2,
  duration_seconds: 157.551, intent_classify_seconds: 10.012,
  local_recall_seconds: 4.279`, `provider: gemini, model: gemini-3.6-flash,
  cost_mode: free_first, task_state: COMPLETED`,
  `routed_capability: DIRECT_REASONING`.
- Memora context legs (FRIDAY-side): `memora_context_wall_seconds: 4.28`,
  `memora_context_leg_seconds: 4.268`, `memora_self_upgrade_leg_seconds: 1.13`,
  `memora_user_model_leg_seconds: 1.122`. `recalled_memories: []`.

## 3. Hop-by-hop evidence

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- 06:00:42 processing the user turn; 06:01:01 intent classification timed out
  → deterministic routing; routed `DIRECT_REASONING` (score −16.5).
- 06:01:04 FRIDAY initialised with provider gemini, model gemini-3.6-flash,
  162 loaded tools.
- Turn COMPLETED in 157.55 s; exchange persisted to conversation history.

### Hop 2 — IntelX (S6 :8005): VERIFIED (live research, not a stub)

- FRIDAY journal 06:01:26: tool `intelx_research` authorisation requested
  [Safety: SAFE] → APPROVED → executing, query "LLM inference routing
  fallback ladders rate limit handling best practices 2025 2026".
- FRIDAY journal 06:02:42: `intelx_research` completed in **75.9842 s**
  (Success: True).
- IntelX journal (S6, MainPID 304511), 19 lines in the window: 06:01:32 Tavily
  search POST 200; 06:01:34 Google News RSS GET 200; 06:01:34–06:01:40 five
  source fetches — packet.ai `blog/llm-api-rate-limit-handling` 200,
  getmaxim.ai `blog/llm-router-architecture-best-practices` 308 → 200,
  getmaxim.ai `articles/top-5-llm-router-solutions-in-2026` 301 → 200,
  `generative-ai/.../llm-error-handling-guide` 301 → 200,
  `articles/best-llm-routers-2026` 200 (each preceded by its robots.txt 200);
  06:01:47 `live research persisted run_id=lr_bfed915cd95b444ba3fb5e3b
  status=SUCCESS write_ms=2501.2`.
- Note: IntelX /health is 503 degraded (NO_LIVE_PROBE) — the degraded badge is
  about the missing probe, not the research path; live research demonstrably ran.

### Hop 3 — Inference (S3 :8001): VERIFIED for the IntelX synthesis leg; NOT established for FRIDAY's own synthesis

- Exactly **one** `POST /v1/chat/completions` hit Inference :8001 in the whole
  turn window (06:00:40–06:03:30Z): 06:01:44Z, client 32.236.185.237, **200 OK**.
  IntelX's journal logs the matching POST at 06:01:45Z to the public inference
  URL (`https://friday-universe.duckdns.org/inference/v1/chat/completions`,
  200 OK) — this completion is IntelX's synthesis call (same pattern as run 1:
  one completion, same client IP; the 1 s skew is the two hosts' clocks).
- Gateway failover observed in the same minute: groq 429s on `qwen/qwen3.8-27b`
  (06:01:43Z), retrying with the next key, succeeded.
- FRIDAY's own synthesis (provider gemini, model gemini-3.6-flash per history
  metadata) produced **no second completion POST** on :8001 in the window, and
  the FRIDAY journal logs no LLM-call line for the synthesis leg. The FRIDAY →
  Inference hop for FRIDAY's own synthesis is therefore NOT established by
  this run — same as run 1.

### Hop 4 — Memora (S1 :8002): NOT VERIFIED remotely (standing failure, changed shape, named follow-up)

- **Zero** Memora lines in friday.log during the whole turn window
  (06:00:40–06:03:21Z); `recalled_memories: []`; Memora context legs are
  local-store timings (see §2).
- Memora :8002 POST count in the window: UNVERIFIED — journalctl on S1 timed
  out at the 600 s bridge cap (this window, attempted once; the earlier S1
  discovery journalctl also timed out at 600 s). Memora `/metrics` exposes no
  per-endpoint request counter (38 lines: write/retrieval quality gauges only).
- **Changed since run 1:** (a) the "Memora cursor read failed (URLError)"
  recurrence has STOPPED — last occurrence 05:43:12Z, none during or after the
  turn (run 1 saw it ~every 64 s all morning); (b) the deployed MEMORA_URL is
  now `https://friday-universe.duckdns.org/memora` (public ingress), read
  first-hand from FRIDAY's `.env` on S3 — not the `http://memora:8000` code
  default run 1 cited. Docker mesh hostnames `memora`, `intelx`, `inference`,
  `friday` remain UNRESOLVED from S3 (`getent` rc=2;
  `curl http://memora:8000/health` http=000).
- **Follow-up owed:** verify whether FRIDAY's remote recall even attempts the
  ingress URL during a turn, and re-prove a recall served by :8002. This is a
  config/routing investigation, not a code claim.

### Hop 5 — Return to FRIDAY and reply: VERIFIED

- Reply synthesised from the IntelX findings + local Memora context, persisted
  to conversation history (entry above), turn COMPLETED.

## 4. Timings (UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 06:00:40.288Z |
| Routed DIRECT_REASONING | 06:01:01Z |
| `intelx_research` approved + started | 06:01:26Z |
| Tavily search 200 (IntelX) | 06:01:32Z |
| Google News RSS 200 + source fetches (IntelX) | 06:01:34–06:01:40Z |
| Inference synthesis POST 200 | 06:01:44Z (:8001) / 06:01:45Z (IntelX log) |
| IntelX live research persisted (run `lr_bfed915c`) | 06:01:47Z |
| `intelx_research` completed (75.98 s) | 06:02:42Z |
| Turn COMPLETED (157.55 s total) | 06:03:20Z |
| curl returned (161.34 s client-side) | 06:03:21.650Z |

## 5. Observations (not blockers, recorded)

- FRIDAY memory pressure: the reply metadata's proactive notice reports memory
  hit 100.0% of the 512 MB service limit (511.8 MB used) during the turn, with
  97.5% and 95.7% notices alongside; pre-flight was 67.1% (360 MB). Same
  pre-existing pattern as run 1 (97.1% / 100% peak); the turn still completed.
- `/api/agents/status` 11:30:33 IST: 9 agents — ONLINE 2, REACHABLE 5,
  DEGRADED 2, UNREACHABLE 0.
- Bridge `run_shell` caps a single call at 120 s: the 161 s turn ran server-side
  in the background and was polled, as in run 1.
- Bridge transport flakiness this run: one S3 pre-flight call took 260 s; three
  journalctl calls hit the 600 s bridge cap (S1 ×2; one S3 awk hang was a
  quoting fault of mine — killed, replaced by grep). Absolute-window journalctl
  on S3/S6 answered in ~5 s when the transport was clean.
- Run 2 (P22-603) remains unclaimed in the pool; run 3 was assigned and
  executed first per WATCH591 §5.

## 6. Files / records

- This evidence: `docs/collaboration/TASK-P22-613-EVIDENCE.md` (this file).
- Raw reply on S3: `/tmp/m1_p22_613_reply.json` (5,342 B); runner log
  `/tmp/m1_p22_613_run.log`; launcher `/tmp/m1_p22_613_run.sh`.
  friday.log 66,785 → 66,826 lines over the turn (+41).
- Hub: claim 7402775019; completion rides the paired verdict
  (coordinator assigns).

— Muse 1, 2026-12-04 ~11:53 IST. Evidence-only PR; no code changed.
