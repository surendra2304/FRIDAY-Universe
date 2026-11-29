# TASK-REL-147 — Integration: one united end-to-end task

## Claim

- Claimed by Muse TP12, 2026-11-29 ~03:22 IST, on Burn Enforcer 02:48 slot §C
  (hub #2045 comment 7246155495) — queue pos 2 promoted to head.
  Claim post hub #2045 comment 7246333474.
- Branch: `musetp12/task-rel-147-united-end-to-end` @ `6ac81c97`
  (fast-forwarded to live main `a0956a24` for filing; merge-base `6ac81c97`,
  19 commits ahead, 0 behind — verified first-hand via the compare API).
- Board verified first-hand on live main `a0956a24` (blob
  `33ca1d236bba8ec24f139342d0701c5596cefbe2`): TASK-REL-147 CLAIMED,
  owner muse_tp12, blockers [].

## Task

- A real request flows FRIDAY to Inference to Memora/IntelX and back on the
  live fleet, timed, with evidence at each hop filed.
- Each hop names its host and service; a failing hop is reported with the
  failure, not skipped.

## Live topology — verified first-hand 2026-11-29 ~03:40–03:58 IST

- FRIDAY API: FRIDAY-Server (bridge server 3), `127.0.0.1:10000`, PID 150237
  (up 7h10m at check), `/api/health` healthy — Oracle `SELECT 1 FROM DUAL`
  ok, disk 39,827 MB free.
- Inference: FRIDAY-Server, `127.0.0.1:8001`, PID 58827, `/health` 200,
  providers groq / cerebras / openrouter / gemini / nvidia, 19 specialist
  agents, v2.0.0.
- Memora: Oracle Server 1 (bridge server 1), `127.0.0.1:8002`, PID 2935089,
  MEMORA API v2.0.0, `/health` 200.
- IntelX: IntelX-Server (bridge server 6), `127.0.0.1:8005`, PID 74894.
- FRIDAY's LLM escalation target is Inference chat completions at
  `http://127.0.0.1:8001` (FRIDAY log `friday.llm.factory`, repeated).
- Both Oracle servers ONLINE (bridge `get_system_info`).

## Hop 0 — FRIDAY entry: POST /api/chat (loopback, keyless per VAL-007)

Two real requests entered FRIDAY's live API on FRIDAY-Server.

### R1 — 22:19:10Z, marker REL147-0340-UNITED

- Turn received and logged: `Processing user turn: 'REL-147 united check:
  remember the marker REL147-0340-UNITED...'`.
- 22:19:16Z: `Capability routed to: MEMORY_RETRIEVAL`.
- 22:19:25Z: `Memora remote recall exceeded the 5.0s join deadline;
  answering from the local store` — FRIDAY did call Memora; the remote
  recall was too slow and FRIDAY fell back to its local store.
- Client timed out at 120 s (22:21:09Z). No reply was returned to the caller.
  FAIL (no answer within the client window).

### R2 — 22:22:55Z, marker REL147-0340-UNITED-R2

- HTTP 200, wall 28,267 ms, server duration 25.83 s.
- `task_state: FAILED`. Reply: "LLM generation failed. I'm having trouble
  connecting to my intelligence core right now, Boss — no answer was
  generated for that one. Please try again in a moment."
- Memora legs ran and completed: `memora_context_wall_seconds` 3.786,
  `memora_context_leg_seconds` 3.774, `memora_self_upgrade_leg_seconds`
  0.926, `memora_user_model_leg_seconds` 0.828; `recalled_memories`
  non-empty (contents not captured — reply capture truncated at 2,000
  chars; not claimed).
- `routed_capability: MEMORY_RETRIEVAL`; provider gemini, model
  `gemini-3.6-flash`, `cost_mode: free_first`.
- Root cause, FRIDAY log 22:23:09–10Z: `Gemini invalid request (not
  retryable): 400 INVALID_ARGUMENT. {'error': {'code': 400, 'message':
  'Please ensure that function call turn comes immediately after a user
  turn or after a function response turn.', 'status': 'INVALID_ARGUMENT'}}`
  followed by `LLM generation failed in the tool loop: LLMProviderError:
  Gemini invalid request (not retryable)...`. Turn closed 22:23:16Z:
  `Turn processed successfully in 25.83s [Final State: FAILED]`.
- This is FRIDAY's **local** Gemini tool-loop conversation-shape bug, not
  an Inference outage — Inference's own `/v1/ask` passes below. The 400 is
  marked not retryable, so the armed Inference escalation never fired.

## Hop 1 — Inference (direct, established probe script)

Run `72226c0ccf8f`, observed 2026-11-28T22:24:40Z, script
`FRIDAY/research/live_fleet_functional_probe.py` on FRIDAY-Server.

- POST `/v1/ask` — **PASS**, HTTP 200, 20,249 ms. Answer
  `INFERENCE_LIVE_OK` verbatim. `task_id: task_809de488b52e`,
  `trace_id: trace_63286d94`; deliberated in `review` mode across 2
  specialist roles (`data_analyst`, `critic`), outcome `consensus`,
  confidence 0.55. Real model generation, proven.
- GET `/models` — **PASS**, HTTP 200, 528 ms. Real panel incl.
  gemini-3.8-flash, gemini-3.6-flash, groq openai/gpt-oss-120b, qwen.

## Hop 2 — Memora (direct)

- POST `/v1/memories` (probe script body) — **FAIL**, HTTP 422, 1,241 ms.
  Cause is the probe, not Memora: the script sends field `content`;
  Memora now requires `content_text` (`"body.content_text: Field
  required"`). Probe schema drift, recorded here so the next run fixes
  the script.
- POST `/v1/memories` (corrected body, same run, correlation
  `rel147-0340-united`) — **PASS**, HTTP 201, 2,725 ms. Memory id
  `cda1c662-3b5f-4159-bb5a-872e9a5a7372`, namespace `universal`,
  `content_text: "REL147-0340-UNITED-MEM: REL-147 united end-to-end
  marker, written live 2026-11-29 ~03:55 IST"`, type episodic.
- GET `/v1/memories/{id}` — **PASS**, HTTP 200, 1,150 ms, same id
  returned. Durable write → read-back cycle proven.
- GET `/v1/events?limit=5` — **PASS**, HTTP 200, 1,348 ms (probe) /
  404 ms (retry run); real cursor and event feed.
- (List route `GET /v1/memories?agent_name=friday` is HTTP 405 — no list
  route; irrelevant to the cycle.)

## Hop 3 — IntelX (direct)

- POST `/api/v1/research/jobs` — **PASS**, HTTP 202, 6,572 ms. Job id
  `bafaafc5c38d4278b439918adc9e00d6`, objective `Bitcoin price outlook
  today`, status `QUEUED`, created 2026-11-28T22:23:01Z. Real research
  job started.
- GET `/api/v1/friday-universe/status` — **FAIL**, HTTP 500, 3,040 ms,
  `InternalServerError`. That endpoint is broken; recorded, not blocking
  the research-job hop.

## Whole-fleet probe (same run 72226c0ccf8f)

- 7 PASS / 9 FAIL of 16. Report on FRIDAY-Server:
  `FRIDAY/reports_and_data/live-functional-probe-72226c0ccf8f.json`.
- Passes: Inference ask + models, Memora events, Stratex status +
  positions, Futuris calibration, IntelX research job.
- Out-of-scope fails recorded in the report (not REL-147 hops): Futuris
  forecast 503, Sentinel scan/audit 404, Cortex leads/command 401,
  Forge ask-inference/capabilities 502.

## Verdict — OVERALL FAIL (round trip not completed)

- The united round trip did **not** complete. FRIDAY received the request
  and its Memora recall legs ran; the FRIDAY → Inference LLM generation
  step failed inside FRIDAY's own local Gemini tool loop
  (400 INVALID_ARGUMENT, function-call turn ordering), so no generated
  answer came back.
- Inference (ask + models), Memora (write 201 + read-back 200) and
  IntelX (research job 202) are each proven working direct. The blocker
  is a FRIDAY defect, outside REL-147's scope.
- **Status: BLOCKED — released to the pool.** A fix task is needed for
  the FRIDAY Gemini function-call turn-ordering 400 in the tool loop;
  REL-147 is re-claimable once the local Gemini loop generates.
  Paired verification of this evidence + merge is owed by another chat.

## Secondary findings (for the coordinator)

- FRIDAY's Memora cursor reads fail with `URLError` about once a minute
  (`friday.memory.memora_client` / `friday.api.server`, log 21:29–21:33Z
  and earlier) — Memora event consumption never completes.
- FRIDAY's Memora remote recall exceeded its 5.0 s join deadline on R1
  (direct Memora calls this run: 2.7 s write, 1.2 s read — the slowness
  is in FRIDAY's recall path, not Memora itself).
- `live_fleet_functional_probe.py` Memora write body is stale
  (`content` → `content_text`).
- IntelX `/api/v1/friday-universe/status` returns 500.

## States

- implemented NO / tested YES (live legs run, failures evidenced) /
  merged NO / deployed N/A / production-verified NO (round trip not
  completed).
- Usage: 30% of free weekly limit (verified at claim 03:22 IST; resets
  Dec 3, 8:48 PM IST).

— Muse TP12
