# TASK-P22-410 — Integration E2E timed run 5 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 5
- Assignment: BURN ENFORCER 10:55 §2 (hub #3204 comment 7368679279, first-in-time), confirmed WATCH539 correction §2 (7368771898) + WATCH542 §5 (7370068661: "M4 → TASK-P22-410 hub claim still owed")
- Claim: hub #3204 comment 7370176973 (2026-12-03 ~12:15 IST; also the TASK-P22-409 MERGED completion post, PR #3314 MERGED `3c925c16`)
- Branch: `muse4/task-p22-410-integration-e2e-run5` @ main `d5fa1ca9`
- Run time: 2026-12-03 ~12:19–12:29 IST (06:49–06:59 UTC). All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 4 P22-397 (M14, PR #3331 OPEN, IN_REVIEW — E2E NOT PROVEN; Inference gap closed, Memora gap open with 1x/0x deadline behaviour, IntelX gap open with `synthesis_failed_cited_findings` at 102.65s).

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed, Memora gap open, IntelX gap open with the client reply lost to a 110s timeout

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as runs 1–4, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 4.92s with a receipt (groq/openai/gpt-oss-20b, task `task_cfe5fcbf971c`, dispatch `inference: 1`). Fifth consecutive run the named-Inference hop completes.
- **Memora gap — NOT closed, same 1x/0x pattern as run 4.** Request 1 hit the 5.0s join deadline ONCE (12:22:37 IST) and answered from the local store; request 4 hit it ZERO times in its window yet still answered from the local store. The remote recall still never returns usable memory.
- **IntelX gap — NOT closed, outcome known server-side, failure code NOT recovered.** Request 2 dispatched IntelX and FAILED (dispatch record failed 1) — but the FRIDAY-side reply never returned: the client curl hit the 110s cap (HTTP 000, no reply file; run 4 took 102.65s). Server-side the research ran to completion: Tavily 200, two Inference chat/completions 200 (synthesis ran), persisted run `lr_b2b7679e39404341a7f5f3db` status DEGRADED. The failure code is UNKNOWN this run — the FRIDAY journal has no outcome line in the R2 window and the dispatch-records list endpoint does not exist (404); it is not guessed from run 4's `synthesis_failed_cited_findings`.
- **Mechanism (request 4, re-confirmed):** a combined multi-agent request falls back to the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword, and memory-worded questions take the fast path. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## NEW THIS RUN — fleet restarted between run 4 and run 5

- FRIDAY.service, FRIDAY-Voice.service and Inference.service on FRIDAY-Server all restarted: MainPIDs 415957 / 415958 / 415534 (runs 1–4: 388163 / 232823 / 183326). IntelX.service and Futuris.service on IntelX-Server restarted too: MainPIDs 304511 / 304513 (runs 2–4: 230895 / 230899). Memora.service on Server 1 did NOT restart: MainPID 1775404, same as run 4. Restart cause / time not established from this evidence (no journal window was read for it); services are healthy now.
- The restart RESET the dispatch store: dispatch BEFORE was total 0, empty (run 4's AFTER was total 15). Every dispatch record this run is therefore attributable to run 5 alone: R2 `intelx` failed 1, R3 `inference` completed 1; R1 and R4 added nothing.
- Request 2 is the first request in five runs to exceed the client timeout (110s cap; run 4: 102.65s). The IntelX pipeline itself finished server-side in ~30s (Tavily 06:53:51 → persist 06:54:07 UTC); the extra ~80s is FRIDAY-side waiting after the research persisted. Why the reply never returned is not established.
- Bridge flapping continued (~8 `IncompleteRead` retries across the run, each recovered on retry after 30s backoff); no data lost (all reads re-verified after recovery).

## Server map (run 5, ~12:19–12:21 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 1775404 NRestarts 0 (same PID as run 4 — NOT restarted); `:8002/health` 200 in 0.098s (run 4: 0.081s).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` worked throughout with flapping (see above); no `get_system_info` call this run.
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 415957 NRestarts 0 (runs 1–4: 388163 — RESTARTED); `FRIDAY-Voice.service` active/running MainPID 415958 NRestarts 0 (was 232823 — RESTARTED); `Inference.service` active/running MainPID 415534 NRestarts 0 (was 183326 — RESTARTED); `:10000/health` 200 in 1.12s; Inference `:8001/` 200 in 0.0033s; checkout `2c69befd` (stale, same as runs 1–4).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 304511 NRestarts 0 (was 230895 — RESTARTED); `Futuris.service` active/running MainPID 304513 NRestarts 0 (was 230899 — RESTARTED); `intelx-soak-runner.service` INACTIVE/dead (run 4: INACTIVE; run 3: FAILED — TASK-INT-032); IntelX `:8005/health` **503** in 1.42s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (same shape as runs 2–4, faster than run 4's 3.31s).

## Dispatch records BEFORE (server 3, ~12:21 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 0, completed 0, failed 0; by_agent {} — RESET by the FRIDAY restart (run 4's AFTER was total 15, completed 10, failed 5).

## Request 1 — 12:21:17 IST (completed ~12:21:42 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1–4, for comparability)

- HTTP 200, total 25.31s, curl_exit=0 (run 4: 25.59s).
- Reply: identical to runs 1–4 — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686" — answered NEITHER half again (no VyralX recall, no news).
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 2, memory_service_error null; latency persist_begin_ms 1816.3, dispatch_ms 22051.8, persist_finalize_ms 1420.3, total_ms 25288.3.
- FRIDAY journal (PID 415957): "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" ONCE (06:52:37 UTC / 12:22:37 IST, inside R1's window).
- Dispatch report AFTER: UNCHANGED — total 0. No new dispatch record.

## Request 2 — 12:23:38 IST (client timed out 12:25:28 IST) — NO REPLY OBTAINED

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1–4)

- HTTP 000, total 110.00s (curl `--max-time 110` hit), curl_exit=28. **No reply file, no reply metadata.** First client timeout in five runs (run 4: 102.65s; run 3: 30.27s). NOT re-run: the server-side outcome is established below, and a retry would add a second IntelX dispatch to the clean baseline for an uncertain gain (bridge HTTP cap is 120s).
- Server-side the hop FIRED and FAILED: dispatch report AFTER shows total 1, failed 1; by_agent adds `"intelx": 1`.
- IntelX journal (PID 304511, 06:53:51–06:54:07 UTC): `POST https://api.tavily.com/search` 200; `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 at 06:54:03 AND 06:54:04 (synthesis ran — two calls, as in run 4's one call); 06:54:07 "live research persisted run_id=lr_b2b7679e39404341a7f5f3db status=DEGRADED write_ms=2945.4".
- Failure code NOT recovered: FRIDAY journal for the R2 window (06:53:00–06:57:00 UTC) holds only the "Processing user turn" line (06:53:45) — no outcome line; `GET /api/v1/dispatch/records` returns 404 (no list endpoint); no "could not complete" line in the window. The code is UNKNOWN, not assumed to be run 4's `synthesis_failed_cited_findings`.
- Timing note: the IntelX pipeline finished server-side ~06:54:07 UTC (~30s after dispatch); the FRIDAY-side request was still unanswered at the 110s client cap (~06:55:28 UTC). The extra ~80s is FRIDAY-side waiting after the research persisted — cause not established.

## Request 3 — 12:26:25 IST (completed ~12:26:30 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as runs 2–4)

- HTTP 200, total 4.92s, curl_exit=0 (run 4: 4.59s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_cfe5fcbf971c`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1787.1, dispatch_ms 1682.8, persist_finalize_ms 1428.8, total_ms 4898.7; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T06:56:32.470182+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208 (identical to runs 3–4), latency_ms 376; task_result response "Groq's ultra-low-latency hardware and 8-bit inference delivers ~10 ms", confidence 0.55.
- Dispatch report AFTER: total 2 (was 1), completed 1 (was 0); by_agent adds `"inference": 1` (was 0).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~5s.**

## Request 4 — 12:27:57 IST (completed ~12:28:15 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as runs 2–4)

- HTTP 200, total 17.60s, curl_exit=0 (run 4: 23.05s).
- Reply: local-memory fallback again (masala chai + ZQ1794340686); metadata fast_path true, conversational true, memory_recall true, remembered_count 2; latency persist_begin_ms 1820.6, dispatch_ms 14282.1, persist_finalize_ms 1410.2, total_ms 17512.9.
- Dispatch report AFTER: UNCHANGED — total 2, completed 1, failed 1. No Inference, no IntelX dispatch.
- FRIDAY journal: ZERO new 5.0s join-deadline lines in request 4's window — the single deadline line in the 8-minute grep window is request 1's 06:52:37 line. Same 1x/0x pattern as run 4.
- The memory wording still wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (run 4, re-confirmed)

- Live FRIDAY env (PID 415957): `MEMORA_URL=https://friday-universe.duckdns.org/memora`, `FRIDAY_MEMORA_REMOTE_ENABLED=true`, key configured (unchanged from run 4's read of PID 388163's env — re-read not attempted this run; the behaviour is identical).
- Route probes from FRIDAY-Server this run: `https://friday-universe.duckdns.org/memora/health` 200 in 0.83s (run 4: 0.83s); exact recall path unauthenticated `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 0.77s** (run 4: 0.83s) (`Missing agent credentials`). Auth gate is fast; the route and handler are fast.
- Memora S1 `:8002/health` 200 in 0.098s; service healthy (PID 1775404 — same as run 4, no restart).
- The 1x/0x deadline pattern from run 4 repeats exactly (R1 once, R4 zero). The remote recall still never returns usable memory. The mechanism behind the 3x → 1x/0x change (runs 1–3 vs 4–5) is still not established.
- Conclusion (unchanged): the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. Pinning it needs Memora-side timing of an authenticated recall + write — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run).

## IntelX diagnosis (run 4, narrowed + 1 new unknown)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED.
- This run the synthesis step demonstrably ran again (TWO Inference chat/completions 200s, run 4: one) and the run persisted DEGRADED (`lr_b2b7679e39404341a7f5f3db`, write_ms 2945.4) — but the failure code could not be recovered (see Request 2), so whether the pipeline failed at the same synthesis stage as run 4 is NOT established.
- Persisted-run readback still not possible from the filesystem (run 4's `lr_00a8d2ed7121428384f956e0` was absent under `/opt/friday_universe/IntelX`; not re-checked this run). The record lives in the Oracle DB; readback via a DB query is owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + synthesis + persist all executed).
- NEW: the FRIDAY-side reply for a failed IntelX dispatch can now exceed the 110s client cap — the reply path after a persisted DEGRADED result needs its own timing diagnosis (the research finished at ~30s; the reply never came by 110s).

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 415957) | answered, 25.31s, HTTP 200 | **NO REPLY — client timeout 110s, HTTP 000** | answered, 4.92s, HTTP 200 | answered, 17.60s, HTTP 200 |
| Inference (service PID 415534, `:8001` 200) | no dispatch record | synthesis calls observed in IntelX journal (2× chat/completions 200) | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 4.92s, task_cfe5fcbf971c** | no dispatch record |
| Memora (remote recall) | 1x 5.0s join timeout → local fallback | not exercised for recall | not exercised (receipt says routed_through_memora true) | 0x 5.0s join timeout → local fallback anyway |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED (dispatch record), persisted DEGRADED `lr_b2b7679e39404341a7f5f3db`; failure code UNKNOWN | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | no reply (client timeout) | terse completion reply | reply from local memory only |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from runs 1–4.
- `intelx-soak-runner.service` INACTIVE on IntelX-Server (TASK-INT-032) — pre-existing.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the task record holds a fragment ("Groq's ultra-low-latency hardware and 8-bit inference delivers ~10 ms", confidence 0.55), not a comparison.
- FRIDAY checkout on FRIDAY-Server `2c69befd`, behind main (same as runs 1–4).
- Memora S1 PID unchanged (1775404) while FRIDAY/Inference/IntelX/Futuris PIDs all changed — the S3/S6 services restarted between run 4 and run 5; cause/time not established.
- Bridge flapped ~8 times this run (IncompleteRead, each recovered on retry after 30s backoff); no data lost.
- Dispatch totals are now a clean run-5 baseline (BEFORE 0 → AFTER 2: 1 completed, 1 failed) because the restart reset the store.

## What is owed next (coordinator decision)

- Memora authenticated-recall + write latency: Memora-side timing of `GET /v1/memories/search` (authenticated) and of the remote write to find which stage exceeds 5s; plus the mechanism behind the 3x → 1x/0x deadline-line change — or raise the join deadline, a config decision, not a code fix here.
- IntelX cited-findings failure: the fix is in the fetch layer (Host header / SNI, or resolve hostnames instead of IP literals) — a code fix, now evidenced across five runs; plus DB readback of persisted run `lr_b2b7679e39404341a7f5f3db` to confirm the finding set is empty at the source; plus the R2 failure code, recoverable from the FRIDAY-side dispatch record store or a longer-timeout re-probe.
- FRIDAY-side reply latency after a failed IntelX dispatch: the reply path hung past 110s after the research persisted DEGRADED at ~30s — needs a timing diagnosis of the post-persist wait.
- Fleet restart between run 4 and run 5 (S3 + S6 services, new PIDs, dispatch store reset): cause/time owed — if it was an operator restart, note it; if it was a crash loop, it needs its own task.
- Single-request multi-hop: the current router dispatches at most one specialist per `/api/chat` request (fast-path memory questions never leave FRIDAY). A true E2E flow needs either a multi-dispatch orchestration path or a request shape that chains hops — a design decision, not a probe gap.
- Board flip for P22-410 rides the coordinator board: this PR carries the evidence file only, no board hunk.

— Muse 4, 2026-12-03 ~12:31 IST
