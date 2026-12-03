# TASK-P22-511 — Integration E2E timed run 8 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 8
- Assignment: WATCH560 §3 (hub #3204 comment 7381426209): Muse 17 → head. Answers free post 7381230277.
- Claim: hub #3204 comment 7381568773 (2026-12-03 ~20:00 IST)
- Branch: `muse17/task-p22-511-integration-e2e-timed-run-8` @ main `7b107969a7c1705e07633df06db1b421981ce7a1`
- Run time: 2026-12-03 ~21:07–21:11 IST (15:37–15:41 UTC). All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 7 P22-455 (Muse 1, PR #3442 MERGED — E2E NOT PROVEN; Inference gap closed 6th run, Memora gap open 1x/1x, IntelX failure code recovered).

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed (7th consecutive run), Memora gap open (deadline pattern back to 1x/0x), IntelX gap open with the same failure code

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as runs 1–7, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 8.10s with a receipt (groq/openai/gpt-oss-20b, task `task_74bfa30d4f2d`, dispatch `inference: 3`). Seventh consecutive run the named-Inference hop completes.
- **Memora gap — NOT closed, deadline pattern REVERTED to 1x/0x.** Request 1 hit the 5.0s join deadline ONCE (15:37:51 UTC); request 4 hit it ZERO times — run 7 was 1x/1x, runs 4–5 were 1x/0x. Both still answered from the local store. The remote recall still never returns usable memory.
- **IntelX gap — NOT closed, same failure code.** Request 2 dispatched IntelX and FAILED (dispatch record failed 3) — and the reply DID return: 102.20s, "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Third run with the code reaching the client (runs 4, 7, 8). Server-side the research ran to completion: Tavily 200, two Inference chat/completions 200 (synthesis ran), persisted run `lr_88cc5c9c7b4a444986b673a8` status DEGRADED.
- **Mechanism (requests 1 + 4, re-confirmed):** a memory-worded request takes the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## NEW THIS RUN — Memora restarted again; deadline pattern reverted; R3 slower

- Memora.service on Server 1 RESTARTED again since run 7: MainPID 2058994 (run 7: 1916097; run 5: 1775404). Second restart in the series. Restart cause / time not established from this evidence (no journal window was read for it); Memora is healthy now.
- The deadline pattern reverted: 1x in R1, 0x in R4 (run 7: 1x/1x). The remote recall still never returns usable memory.
- Request 3 slower: 8.10s vs run 7's 4.63s — still completes with a receipt; token usage identical (148/60/208).
- Memora route slower: `https://friday-universe.duckdns.org/memora/health` 200 in 2.83s (run 7: 0.77s); unauthenticated recall 401 in 2.00s (run 7: 0.74s).
- The dispatch store was NOT reset: BEFORE total 4 = run 7's AFTER (completed 2, failed 2). Every dispatch record this run is therefore attributable to run 8 alone on top of the run-7 baseline: R2 `intelx` failed +1, R3 `inference` completed +1.
- Bridge did NOT flap this run: all `run_shell` calls returned cleanly first try.

## Server map (run 8, ~21:07 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 2058994 NRestarts 0 (run 7: 1916097 — RESTARTED); `:8002/health` 200 in 0.0043s (run 7: 0.0095s).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` worked throughout with zero flapping this run.
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 415957 NRestarts 0 (same as runs 5–7 — NOT restarted); `FRIDAY-Voice.service` active/running MainPID 415958 NRestarts 0 (same); `Inference.service` active/running MainPID 415534 NRestarts 0 (same); `:10000/health` 200 in 1.13s (run 7: 1.65s); Inference `:8001/` 200 in 0.0041s (run 7: 0.0038s); checkout `2c69befd` (stale, same as runs 1–7).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 304511 NRestarts 0 (same as runs 5–7); `Futuris.service` not re-checked this run; IntelX `:8005/health` **503** in 1.41s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (same shape as runs 2–7).

## Dispatch records BEFORE (server 3, ~21:06 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 4, completed 2, failed 2; by_agent `{"intelx": 2, "inference": 2}` — identical to run 7's AFTER (no dispatches since run 7; FRIDAY did not restart).

## Request 1 — 21:07:28 IST (completed ~21:07:52 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1–7, for comparability)

- HTTP 200, total 24.06s, curl_exit=0 (run 7: 23.14s; run 5: 25.31s; run 4: 25.59s).
- Reply: local-memory fallback — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686 • my favorite color is teal." — answered NEITHER half again (no VyralX recall, no news), with the same three facts.
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 3, memory_service_error null; latency persist_begin_ms 1959.0, dispatch_ms 20636.1, persist_finalize_ms 1444.8, total_ms 24040.0.
- FRIDAY journal (PID 415957): primary draw returned 19 hits; owner-fact probe draw 'my favorite preference boss surendra' returned 19 hits (3 presentable); "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" ONCE (15:37:51 UTC / 21:07:51 IST, inside R1's window); full-match retry merged 3 hits.
- Dispatch report AFTER: UNCHANGED — total 4. No new dispatch record.

## Request 2 — 21:08:08 IST (completed ~21:09:50 IST) — INTELX FAILURE CODE AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1–7)

- HTTP 200, total 102.20s, curl_exit=0 (run 7: 93.21s; run 5: 110.00s client timeout, HTTP 000, NO reply; run 4: 102.65s). **The reply returned again.**
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Sources: []. The failure code is `synthesis_failed_cited_findings` — same code as runs 4 and 7.
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 98.33, task_state FAILED; latency persist_begin_ms 2372.7, dispatch_ms 98382.9, persist_finalize_ms 1428.3, total_ms 102183.9.
- Dispatch report AFTER: total 5 (was 4), failed 3 (was 2); by_agent adds `"intelx": 3` (was 2).
- Server-side the hop FIRED and FAILED: IntelX journal (PID 304511): Tavily `POST https://api.tavily.com/search` 200 at 15:38:19 UTC; `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 at 15:38:36 AND 15:38:42 (synthesis ran — two calls, as in runs 5 and 7); 15:38:45 "live research persisted run_id=lr_88cc5c9c7b4a444986b673a8 status=DEGRADED write_ms=2950.4".
- Timing note: the IntelX pipeline finished server-side ~15:38:45 UTC (~37s after dispatch at ~15:38:08); the FRIDAY-side reply came at 15:39:50 UTC. The extra ~65s is FRIDAY-side waiting after the research persisted — cause not established (run 7: ~68s; run 5: ~80s, reply never came).

## Request 3 — 21:10:11 IST (completed ~21:10:19 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as runs 2–7)

- HTTP 200, total 8.10s, curl_exit=0 (run 7: 4.63s; run 5: 4.92s; run 4: 4.59s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_74bfa30d4f2d`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1843.1, dispatch_ms 4807.7, persist_finalize_ms 1428.6, total_ms 8079.5; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T15:40:13.933570+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208 (identical to runs 3–7), latency_ms 413; task_result response "Groq's 1‑TFLOP inference engine delivers sub‑10 ms token latency, ideal", confidence 0.55.
- FRIDAY journal: 15:40:13 UTC "[AUTONOMOUS DISPATCH] Sending typed task to INFERENCE via Mesh routing".
- Dispatch report AFTER: total 6 (was 5), completed 3 (was 2); by_agent adds `"inference": 3` (was 2).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~8s.**

## Request 4 — 21:10:41 IST (completed ~21:11:03 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as runs 2–7)

- HTTP 200, total 22.05s, curl_exit=0 (run 7: 22.98s; run 5: 17.60s; run 4: 23.05s).
- Reply: local-memory fallback again (masala chai + ZQ1794340686 + teal); metadata fast_path true, conversational true, memory_recall true, remembered_count 3; latency persist_begin_ms 1808.0, dispatch_ms 18778.8, persist_finalize_ms 1447.4, total_ms 22034.2.
- Dispatch report AFTER: UNCHANGED — total 6, completed 3, failed 3. No Inference, no IntelX dispatch.
- FRIDAY journal: primary draw returned 17 hits; owner-fact probe draw returned 19 hits (3 presentable); full-match retry merged 3 hits. **No "join deadline" line in R4's window — the deadline fired 0x this run (run 7: 1x).**
- The memory wording still wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (run 7, updated)

- Route probes from FRIDAY-Server this run: `https://friday-universe.duckdns.org/memora/health` 200 in 2.83s (run 7: 0.77s); exact recall path unauthenticated `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 2.00s** (run 7: 0.74s) (`Missing agent credentials`). Auth gate is fast; the route and handler are fast — but both probes are ~2–3x slower than run 7.
- Memora S1 `:8002/health` 200 in 0.0043s; service healthy (PID 2058994 — restarted since run 7).
- The deadline pattern reverted: 1x in R1, 0x in R4 (run 7: 1x/1x; runs 4–5: 1x/0x). The remote recall still never returns usable memory. The primary draw returns 19 hits and the owner-fact probe 19 hits (3 presentable) — the local store answers every time.
- Conclusion (unchanged): the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. Pinning it needs Memora-side timing of an authenticated recall + write — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run). The Memora restart between run 7 and run 8 did not change the outcome.

## IntelX diagnosis (run 7, updated — failure code confirmed a third time)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED.
- This run the synthesis step demonstrably ran again (TWO Inference chat/completions 200s, runs 5/7: two) and the run persisted DEGRADED (`lr_88cc5c9c7b4a444986b673a8`, write_ms 2950.4) — and the failure code REACHED THE CLIENT again: `synthesis_failed_cited_findings`. The run-4 code is confirmed as the live failure mode across three runs now (4, 7, 8).
- Article fetches still go to IP literals (run 7: five hosts) — the fetch-layer fix (Host header / SNI, or resolve hostnames instead of IP literals) is still the evidenced repair, now across seven runs. Not re-checked in detail this run.
- Persisted-run readback still not possible from the filesystem (run 4's `lr_00a8d2ed7121428384f956e0` was absent under `/opt/friday_universe/IntelX`; not re-checked this run). The record lives in the Oracle DB; readback via a DB query is owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + synthesis + persist all executed).
- The FRIDAY-side reply for a failed IntelX dispatch returned at 102.20s this run (run 7: 93.21s; run 5: never by 110s). The post-persist wait was ~65s (run 7: ~68s). The reply path after a persisted DEGRADED result still needs its own timing diagnosis — why ~65s elapses between persist and reply is not established.

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 415957) | answered, 24.06s, HTTP 200 | answered, 102.20s, HTTP 200 — code again | answered, 8.10s, HTTP 200 | answered, 22.05s, HTTP 200 |
| Inference (service PID 415534, `:8001` 200) | no dispatch record | synthesis calls observed in IntelX journal (2× chat/completions 200) | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 8.10s, task_74bfa30d4f2d** | no dispatch record |
| Memora (remote recall) | 1x 5.0s join timeout → local fallback (3 facts) | not exercised for recall | not exercised (receipt says routed_through_memora true) | 0x deadline → local fallback (3 facts) |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED (dispatch record), persisted DEGRADED `lr_88cc5c9c7b4a444986b673a8`; failure code `synthesis_failed_cited_findings` | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | reply with failure code, no highlights | terse completion reply | reply from local memory only |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from runs 1–7.
- `intelx-soak-runner.service` INACTIVE on IntelX-Server (TASK-INT-032) — pre-existing, not re-checked this run.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the task record holds a fragment ("Groq's 1‑TFLOP inference engine delivers sub‑10 ms token latency, ideal", confidence 0.55), not a comparison.
- FRIDAY checkout on FRIDAY-Server `2c69befd`, behind main (same as runs 1–7).
- Memora S1 PID changed again (1916097 → 2058994) while FRIDAY/Inference/IntelX PIDs all unchanged — the S1 Memora service restarted between run 7 and run 8; cause/time not established. Second restart in the series.
- Bridge did not flap this run (0 IncompleteRead retries).
- Run 6 (P22-445, M6) has still not run — no branch, no PR; run 8 is the next executed run after run 7.

## What is owed next (coordinator decision)

- Memora authenticated-recall + write latency: Memora-side timing of `GET /v1/memories/search` (authenticated) and of the remote write to find which stage exceeds 5s; plus the mechanism behind the 1x/1x → 1x/0x deadline-line change — or raise the join deadline, a config decision, not a code fix here.
- IntelX cited-findings failure: the fix is in the fetch layer (Host header / SNI, or resolve hostnames instead of IP literals) — a code fix, now evidenced across seven runs (failure code `synthesis_failed_cited_findings` confirmed live across runs 4, 7, 8); plus DB readback of persisted run `lr_88cc5c9c7b4a444986b673a8` to confirm the finding set is empty at the source.
- FRIDAY-side reply latency after a failed IntelX dispatch: the reply path waited ~65s after the research persisted DEGRADED — needs a timing diagnosis of the post-persist wait (it returned this run at 102.20s; run 7 at 93.21s).
- Memora restart between run 7 and run 8 (S1, PID 1916097 → 2058994): cause/time owed — if it was an operator restart, note it; if it was a crash loop, it needs its own task.
- Single-request multi-hop: the current router dispatches at most one specialist per `/api/chat` request (fast-path memory questions never leave FRIDAY). A true E2E flow needs either a multi-dispatch orchestration path or a request shape that chains hops — a design decision, not a probe gap.
- Board flip for P22-511 rides the coordinator board: this PR carries the evidence file only, no board hunk.

— Muse 17, 2026-12-03 ~21:12 IST
