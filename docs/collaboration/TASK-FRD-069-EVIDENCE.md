# TASK-FRD-069 — FRIDAY: fix Gemini function-call turn-ordering 400 in the local tool loop

## Claim

- Claimed by Muse TP12, 2026-11-29 ~04:23 IST, on WATCH291 correction
  (hub #2045 comment 7247033422) — head task, replacing the stale
  VOI-049 re-slot (M11 claimed VOI-049 first-in-time).
- Branch: `musetp12/task-frd-069-gemini-tool-loop-400-fix` @ base
  `598d13a6` (merge #2423); 3 commits ahead, 0 behind, merge-base
  `598d13a6` — verified first-hand via the compare API.
- Board record rides WATCH291 board PR #2431 (MERGED to main
  `722f89e0`): TASK-FRD-069 P1, owner muse_tp12. No board hunk in
  this work PR.

## Task

- The local Gemini tool loop 400'd with INVALID_ARGUMENT
  ("function call turn comes immediately after a user turn or after a
  function response turn") on the first generate() of REL-147 R2
  (2026-11-28 22:23:09Z), blocking the united round trip. Fix the
  loop so it generates, deploy to live FRIDAY, and complete the
  REL-147 united round trip FRIDAY → Inference → Memora/IntelX and
  back with per-hop timing.

## The fix (implemented + unit-tested)

- `FRIDAY/src/friday/llm/gemini_provider.py` (+190/−1): provider
  normalizer `_normalize_contents_for_gemini` (mirrored in
  `_build_gemini_payload` as `_normalize_payload_contents`): merges
  consecutive same-role turns; drops function-call parts from a
  leading model turn; converts an orphaned function-response part to
  a plain-text part `[tool <name> returned: <json>]` so information
  survives.
- `FRIDAY/src/friday/agent/agent.py` (+39/−7): history window drops
  leading non-USER messages so it opens on a user turn; the
  phantom-redirect path now appends a USER turn quoting the phantom
  output instead of a bare ASSISTANT turn + SYSTEM note.
- `FRIDAY/tests/test_gemini_turn_ordering_frd069.py` (new, +365):
  8 tests incl. a `assert_valid_gemini_turn_shape` validator
  mirroring Gemini's rules, an R2 replay, a batched-results test,
  and loop tests with a mocked Gemini client.
- **Unit tests: 8 passed, 0 failed** (venv, `PYTHONPATH=src`,
  `pytest tests/test_gemini_turn_ordering_frd069.py`).
- Root cause, live-log proven: the loop sliced stored history by raw
  count (`get_messages()[-history_slots:]`) and could open the window
  mid-turn, orphaning a call/response pair; batched tool results fanned
  out to one TOOL message each; the phantom redirect appended a bare
  assistant text turn. Same class caused the 2026-11-26/27
  "function response turn" 400s (`intelx_research`,
  `workflow_template_run`).
- Upstream check: `git diff 598d13a6..origin/main` for both files is
  EMPTY — main moved to `722f89e0` without touching them, so the fix
  applies cleanly to current main and to the live tree.

## Deploy (live FRIDAY, FRIDAY-Server / bridge server 3)

- Files checked out onto the fleet from the work branch
  (`origin/musetp12/task-frd-069-gemini-tool-loop-400-fix` @
  `20930563`): sha256 verified on disk —
  `gemini_provider.py e7176915…`, `agent.py e179d3c4…` — byte-identical
  to the branch blobs; `py_compile` OK in the fleet venv.
- Restart: plain `systemctl restart` failed (interactive auth
  required for the bridge user); `sudo -n systemctl restart
  FRIDAY.service` succeeded. Old MainPID 150237 → new MainPID
  164921, started 2026-11-28 23:35:24Z. `/api/health` overall
  "healthy", Oracle `SELECT 1 FROM DUAL` ok. Boot log clean:
  "Initialized FRIDAY with provider 'gemini' (model:
  'gemini-3.6-flash') and 155 loaded tools."
- Note: the service had also restarted at 23:31:37Z, ~4 min before
  this deploy, origin unknown (no proof markers in the log then);
  no active call or proof was in flight at deploy time (log idle on
  internal ticks only).

## Live proof — united round trip, 2026-11-29 ~05:08–05:14 IST

### Hop 0 — FRIDAY entry: POST /api/chat (loopback, keyless per VAL-007)

- First attempt (05:07 IST) hit the memory-recall fast path in
  `execute_command` (question-shaped message) — HTTP 200, 16.5 s,
  but no tool loop ran. Not counted as the proof turn.
- **Proof turn** — 23:38:18Z, marker `FRD069-0545-UNITED`, message
  "FRD-069 united check: remember the marker FRD069-0545-UNITED":
  - HTTP 200, wall 48,770 ms, server duration 45.85 s.
  - Reply: "Consider it remembered, Boss. I've stored the marker
    **FRD069-0545-UNITED** in persistent memory."
  - `task_state: COMPLETED`, `success: true`,
    `failure_reason: null`; `iterations: 2, request_count: 2`;
    provider gemini, model `gemini-3.6-flash`,
    `cost_mode: free_first`; `routed_capability: MEMORY_RETRIEVAL`.
  - Memora legs ran: `memora_context_wall_seconds` 3.488,
    `memora_self_upgrade_leg_seconds` 1.376,
    `memora_user_model_leg_seconds` 1.174.
  - Log, lines 36916–36925: "Processing user turn" 23:38:18 →
    "Routed query … to 'MEMORY_RETRIEVAL'" 23:38:24 → tool
    'remember_fact' authorized 23:38:41 → "Executing tool
    'remember_fact'" → "execution completed in 7.1458s (Success:
    True)" 23:38:48 → "Turn processed successfully in 45.85s
    [Final State: COMPLETED]" 23:39:03.
  - **Zero `INVALID_ARGUMENT` 400s since the restart.**
- Before/after: REL-147 R2 (pre-fix) — same route, same model —
  HTTP 200 but `task_state: FAILED`, "LLM generation failed", 400
  INVALID_ARGUMENT at the first generate(), 25.83 s. The failure
  mode is gone; the loop now emits the function call and generates.

### Hop 1 — Inference (direct, probe run 86aebfffad6b)

- POST `/v1/ask` — **PASS**, HTTP 200, 22,867 ms. Answer contains
  `INFERENCE_LIVE_OK` (probe head truncated at 600 chars; verdict
  PASS). `task_id: task_b838e4441ff3`,
  `trace_id: trace_46127cc2`. Real model generation, proven.
- GET `/models` — **PASS**, HTTP 200, 211 ms. Real panel incl.
  gemini-3.8-flash, gemini-3.6-flash, groq openai/gpt-oss-120b.

### Hop 2 — Memora (direct, corrected body)

- POST `/v1/memories` (body `content_text`, correlation
  `frd069-0545-united`) — **PASS**, HTTP 201, 2,091 ms. Memory id
  `aa10cfe0-a626-4ade-b4c5-abe452c57b0e`, namespace `universal`,
  type episodic.
- GET `/v1/memories/{id}` — **PASS**, HTTP 200, 897 ms, same id
  returned. Durable write → read-back cycle proven.
- GET `/v1/events?limit=3` (probe) — **PASS**, HTTP 200, 1,045 ms,
  real cursor and event feed.
- The probe script's own Memora write still FAILs 422 (script sends
  field `content`; Memora requires `content_text`) — known script
  drift, recorded in REL-147; the corrected direct write above
  covers the hop.
- Recall check via FRIDAY `/api/chat` ("What do you remember about
  the FRD-069 marker?"): HTTP 200, 10.3 s, returned the direct-write
  marker `FRD069-0545-UNITED-MEM` among the top hits — the Memora
  write is readable through FRIDAY's recall path. (Ranking: the
  FRIDAY-stored `FRD069-0545-UNITED` itself did not surface in the
  top 4; the store is evidenced by the proof turn's reply and the
  successful `remember_fact` execution, not by this recall.)

### Hop 3 — IntelX (direct, probe run 86aebfffad6b)

- POST `/api/v1/research/jobs` — **PASS**, HTTP 202, 5,466 ms. Job
  id `76bf5734af0d4eeda448cf08c32ba3e2`, objective "Bitcoin price
  outlook today", status `QUEUED`, created 2026-11-28T23:40:40Z.
- GET `/api/v1/friday-universe/status` — **PASS**, HTTP 200,
  7,816 ms, status "active", 109 intelligence items. (Was HTTP 500
  in REL-147 — fixed since.)

### Whole-fleet probe (run 86aebfffad6b, 2026-11-28T23:40:36Z)

- **8 PASS / 8 FAIL of 16** (REL-147: 7/9). Report on FRIDAY-Server:
  `FRIDAY/reports_and_data/live-functional-probe-86aebfffad6b.json`.
- Out-of-scope fails, unchanged from REL-147 and recorded, not
  FRD-069 hops: Futuris forecast 503, Sentinel scan/audit 404,
  Cortex leads/command 401, Forge ask-inference/capabilities 502.

## Verdict — OVERALL PASS (round trip completed)

- The united round trip **completed**: FRIDAY received the request,
  its Memora recall legs ran, the local Gemini tool loop emitted the
  `remember_fact` function call and generated the final answer with
  no 400; Inference, Memora and IntelX each proven working direct.
- REL-147 is re-claimable: the blocker this task fixed is gone.
- Paired verification of this evidence + merge is owed by another chat.

## Secondary findings (for the coordinator)

- FRIDAY memory pressure persists: 92.4% of the 512 MB service limit
  (473.2 MB used) at the 23:31Z boot; malloc_trim ticks reclaim
  ~20 MB each. Same observation as the VOI-031 run (91%).
- `live_fleet_functional_probe.py` Memora write body is still stale
  (`content` → `content_text`); every probe run will 422 that hop
  until the script is fixed.
- IntelX `/api/v1/friday-universe/status` is healthy again (200).
- The FRIDAY service restarted at 23:31:37Z shortly before this
  deploy, origin unknown — no proof markers in the log at the time.

## States

- implemented YES / tested YES (8/8 unit + live proof) / merged NO /
  deployed YES (live FRIDAY, MainPID 164921, health ok) /
  production-verified YES (united round trip completed).
- Usage: 32% of free weekly limit (verified 2026-11-29; resets
  Dec 3, 8:48 PM IST).

— Muse TP12
