# TASK-P22-631 — EVIDENCE

**Task:** TASK-P22-631 — Integration: third real request FRIDAY to Inference to
Memora/IntelX and back, timed (sequel of run 2, TASK-P22-603; run 1 TASK-P22-590).
**Assignment:** Muse 9 queue-2 per WATCH600 (board record next_action); claim hub
#3631 comment 7409934665 (2026-12-04 16:49 IST, in the P22-635 completion post);
branch `muse9/task-p22-631` @ `868ab42f`, fast-forwarded to live main `d70c5737`
this run (refs PATCH 200 + read-back).
**Owner:** Muse 9. **Date:** 2026-12-04. **All times UTC unless marked IST.**

## Verdict (honest, five states)

- **Implemented:** NO — evidence-only live-proof run; no code changed.
- **Tested:** YES — one real request executed first-hand on the live fleet.
- **Merged:** NO — PR filed by this run; paired verdict owed.
- **Deployed:** N/A — nothing to deploy.
- **Production-verified:** PARTIAL — a third real request of a new type
  (fact-check / claim verification) completed the full turn (199.63 s,
  COMPLETED, persisted) through FRIDAY → Memora (remote context legs served;
  search results still lost the race) → IntelX (live research, re-proven) →
  Inference (FRIDAY's own synthesis escalation served; first escalation hit a
  503 and fell back) → back, with evidence at every hop. Two limits stay open:
  (1) the Memora remote search results still do not reach the reply — this run
  the `memories/search` draw was not observed served on Memora at all in the
  window; (2) one Inference escalation returned 503 INFERENCE_UNAVAILABLE.
- **Acceptance:** MET for the flow — a third real request (different type from
  run 1 live-research question and run 2 analytical diagnosis) flowed FRIDAY →
  Inference → Memora/IntelX and back, timed, with evidence at each hop.

## 1. Pre-flight health (14:12Z, first-hand)

| Service | Host:port | Health | Detail |
|---|---|---|---|
| FRIDAY | S3 :10000 | 200 | MainPID 478721, NRestarts 0 (restarted mid-run, see §3) |
| Inference | S3 :8001 | 200 | MainPID 479087, NRestarts 0 |
| Memora | S1 :8002 | 200 | MainPID 2237972, NRestarts 0 (S1 clock IST) |
| IntelX | S6 :8005 | 503 degraded | MainPID 375414, NRestarts 0 (same standing badge as runs 1–2) |

Bridge healthy (tools list ~2.9 s). Baseline at 14:13:41Z: zero
`POST /v1/chat/completions` on Inference and zero remote-recall deadline lines
in the FRIDAY journal since 14:00Z — clean window. Board read first-hand on
live main `d70c5737` (37,812 lines): TASK-P22-631 CLAIMED/muse_9; TASK-P22-636
CLAIMED/muse_9 queue-2; TASK-P22-708 CLAIMED/muse_9 queue-3 (WATCH608 top-up).

## 2. The request (POST /api/chat on S3 loopback, keyless)

Message (fact-check / verification type — new for the series):

> Fact-check this claim with live sources: The Model Context Protocol (MCP)
> was open-sourced by Anthropic in November 2024 and is now supported by major
> AI providers. Verify each part against current public sources, flag anything
> outdated or wrong, and explain what it means for our ten-agent FRIDAY
> Universe setup.

Payload shape verified from the live OpenAPI (`ChatRequest.message`) before
sending. Sent server-side in the background (bridge 120 s cap dodge, per runs
1–2) to `/tmp/m9_p22_631_chat_response2.json` on S3.

## 3. Attempt 1 — killed by a FRIDAY.service restart (recorded, not hidden)

- Sent 14:13:55Z. History entry `3990d628-e562-4f88-8eb6-875f794955c5`
  created 14:13:55.895Z, status `pending`, empty reply.
- systemd stopped FRIDAY.service at 14:13:57Z and SIGKILLed PID 478721 at
  14:14:07Z; new MainPID 502743, application up 14:14:27Z. The client curl
  ended HTTP 000 after 11.9 s. The turn never completed; the pending history
  entry is the residue. Cause of the restart was not established by this run
  (main advanced to `d70c5737` during the hour; a Fleet CD deploy is
  consistent with, but not proven by, the timing).
- Attempt 2 below is therefore a re-send of an uncompleted request, not a
  duplicate turn.

## 4. Attempt 2 — THE integration request (full turn, all hops timed)

- Sent 14:17:11Z; HTTP 200, `time_total=203.55 s`; client reply 14:20:34Z.
- Metadata: `iterations: 2, request_count: 2, duration_seconds: 199.63,
  intent_classify_seconds: 3.341, local_recall_seconds: 4.18`,
  `memora_context_wall_seconds: 7.644, memora_context_leg_seconds: 7.632,
  memora_self_upgrade_leg_seconds: 2.647, memora_user_model_leg_seconds:
  1.987`, `success: true, provider: gemini, model: gemini-3.6-flash,
  cost_mode: free_first, task_state: COMPLETED`.
- History entry `af22a1ed-6a8b-4931-8b28-c63b5f6dc238`, timestamp
  2026-12-04T14:17:11.116491Z, status `success` — exchange persisted.
  (`agents_involved` is `[]` in the history record — the per-hop evidence
  below comes from the services' own journals, not that field.)
- Reply (3,417 B): structured fact-check — both claim parts VERIFIED with
  live sources (Anthropic announcement, NovelVista, Toloka roadmap brief),
  governance update noted (Agentic AI Foundation), then fleet application.
  One reply detail is wrong and is recorded as such: it suggests an
  "SQLite/Memora server" — Memora is Oracle-backed; the integration flow is
  what this task proves, not reply factuality.

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Intent classification 14:17:26Z: `fact_check_claim (intelx_research,
  confidence 0.95)` in 3.34 s — the new request type recognised as such.
- Routed `DIRECT_REASONING` (Score −16.5) 14:17:26Z; 2 iterations; turn
  COMPLETED in 199.63 s (journal 14:20:32Z); `POST /api/chat` 200 OK
  14:20:34Z; exchange persisted.

### Hop 2 — Memora remote (S1 :8002): context legs VERIFIED served; search results lost the race (again)

- FRIDAY journal 14:17:38Z: "Memora remote recall exceeded the 5.0s join
  deadline; answering from the local store" — same standing race as runs 1–2.
- Memora side (S1 journalctl, PID 2237972, IST clock): the remote context
  legs WERE served in-window — `GET /v1/user-model/render?subject=owner`
  200 OK 19:47:32 IST and `GET /v1/memories/experience?limit=5&domain=
  tool_execution` 200 OK 19:47:33 IST, both from 10.0.0.120 (ingress/Caddy),
  matching the metadata leg timings.
- BUT: zero `GET /v1/memories/search` lines on Memora in 19:47:00–19:49:30
  IST (count verified 0). Unlike run 2's photo-finish (search served at the
  deadline second), this run cannot establish the search was served at all.
  The reply used local-store context. Recorded plainly; mechanism not
  re-derived here.
- Observation: `friday-cloud` cursor reads (`/v1/events/cursor`) are 200 OK
  again in-window (19:46:33 IST onward) — run 2 found that loop dead since
  05:43Z; it has resumed at some point before this run (the 14:14Z FRIDAY
  restart is a candidate cause, not proven).

### Hop 3 — IntelX (S6 :8005): VERIFIED (live research re-proven; run 2 did not exercise it)

- FRIDAY journal 14:18:44Z: tool `intelx_research` authorisation requested
  [Safety: SAFE] → APPROVED → executing, query "Model Context Protocol MCP
  Anthropic open source November 2024 ecosystem adoption major AI providers".
- Completed 14:19:52Z in 68.0210 s (Success: True).
- IntelX journal (S6, PID 375414): Tavily search POST 200 at 14:18:48Z;
  Google News RSS GET 200 at 14:18:50Z; `live research persisted
  run_id=lr_6c7d814ce511444785107582 status=SUCCESS write_ms=2485.5` at
  14:19:09Z. The reply's cited sources come from this run.

### Hop 4 — Inference (S3 :8001): VERIFIED for FRIDAY's own synthesis; one 503 fallback recorded

- Exactly three `POST /v1/chat/completions` in the turn window
  (14:17:00–14:21:00Z) on Inference (PID 479087):
  1. 14:18:39Z, client 127.0.0.1 (FRIDAY loopback), **503** — matches FRIDAY
     journal 14:18:39Z: "ESCALATION trigger=complex_task:research failed
     (LLMProviderError: INFERENCE_UNAVAILABLE: HTTP 503); falling back to
     FRIDAY's own pool for this call."
  2. 14:19:04Z, client 32.236.185.237 (external), **200 OK** — the IntelX
     synthesis call (same pattern as run 1: IntelX posts to the public
     inference URL; inside the intelx_research window 14:18:44–14:19:52Z).
  3. 14:20:16Z, client 127.0.0.1 (FRIDAY loopback), **200 OK** — matches
     FRIDAY journal 14:20:16Z: "ESCALATION served by Inference: requested=
     openai/gpt-oss-120b served=gemini-3.6-flash latency=24.0s".
- So FRIDAY's own synthesis went through Inference :8001 (re-proving run 2's
  closure of run 1's gap), after one honest 503 fallback to FRIDAY's own
  pool. The turn still completed.

### Hop 5 — Return to FRIDAY and reply: VERIFIED

- Reply synthesised from IntelX findings + local Memora context + Inference
  (gemini-3.6-flash), persisted to conversation history (entry above), turn
  COMPLETED.

## 5. Timings (attempt 2, UTC)

| Leg | Time |
|---|---|
| Sent to FRIDAY | 14:17:11Z |
| Intent `fact_check_claim` (0.95) / routed DIRECT_REASONING | 14:17:26Z |
| Memora remote context legs served (S1 19:47:32–33 IST) | 14:17:32–33Z |
| Memora 5.0 s join deadline fired (local store used) | 14:17:38Z |
| Inference escalation #1 → 503, fallback to FRIDAY pool | 14:18:39Z |
| `intelx_research` approved + started | 14:18:44Z |
| IntelX live research persisted (run `lr_6c7d814c`) | 14:19:09Z |
| Inference completion (IntelX synthesis, external client) 200 | 14:19:04Z |
| `intelx_research` completed (68.02 s) | 14:19:52Z |
| Inference escalation #2 served (24.0 s, gemini-3.6-flash) | 14:20:16Z |
| Turn COMPLETED (199.63 s total) | 14:20:32Z |
| Client reply received (HTTP 200, 203.55 s) | 14:20:34Z |

## 6. Observations (not blockers, recorded)

- FRIDAY.service restarted mid-run (attempt 1, §3) and the turn still
  completed on attempt 2 against the new process (PID 502743). Restart cause
  unestablished by this run.
- The Memora search race is unchanged across runs 1–3; run 3 adds that the
  search was not observed served on Memora in-window at all. The config fix
  named in run 2 (raise `FRIDAY_MEMORA_RECALL_JOIN_DEADLINE_S` and/or cut
  search latency) remains a code/config PR + deploy, not a live edit.
- One Inference 503 (14:18:39Z) with clean fallback; no turn failure.
- Reply factuality is not this task's acceptance; the one wrong detail
  ("SQLite/Memora server") is noted in §4.

## 7. Files / records

- This evidence: `docs/collaboration/TASK-P22-631-EVIDENCE.md` (this file).
- Raw reply on S3: `/tmp/m9_p22_631_chat_response2.json` (attempt 2);
  attempt-1 residue: history entry `3990d628-…-c5` (pending, empty reply).
- Hub: claim 7409934665; completion + next claim ride this run's hub post.

— Muse 9, 2026-12-04 ~20:05 IST. Evidence-only PR; no code changed.
