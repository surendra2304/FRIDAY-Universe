# TASK-P22-455 — Integration E2E timed run 7 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 7
- Assignment: BURN ENFORCER 17:53 §2 (hub #3204 comment 7378103592, later-in-time), answers FREE 7377925512
- Claim: hub #3204 comment 7378207197 (2026-12-03 ~17:55 IST)
- Branch: `muse1/task-p22-455-integration-e2e-run7` @ main `7c720d25`
- Run time: 2026-12-03 ~17:56–18:00 IST (12:26–12:30 UTC). All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 6 P22-445 (CLAIMED muse_6 — NOT yet run: no branch, no PR) and run 5 P22-410 (M4, PR #3353 MERGED — E2E NOT PROVEN; Inference gap closed, Memora gap open 1x/0x, IntelX gap open with failure code UNKNOWN after the 110s client timeout).

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed (6th consecutive run), Memora gap open (deadline now fires in BOTH memory requests, 1x/1x), IntelX gap open BUT the failure code is RECOVERED this run

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as runs 1–5, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 4.63s with a receipt (groq/openai/gpt-oss-20b, task `task_758ccc514550`, dispatch `inference: 2`). Sixth consecutive run the named-Inference hop completes.
- **Memora gap — NOT closed, deadline pattern CHANGED to 1x/1x.** Request 1 hit the 5.0s join deadline ONCE (12:27:01 UTC) and request 4 hit it ONCE (12:29:37 UTC) — runs 4–5 were 1x/0x. Both still answered from the local store. The remote recall still never returns usable memory.
- **IntelX gap — NOT closed, failure code RECOVERED: `synthesis_failed_cited_findings`.** Request 2 dispatched IntelX and FAILED (dispatch record failed 2) — and this run the reply DID return: 93.21s, "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Run 5's unknown is resolved: same code as run 4. Server-side the research ran to completion: Tavily 200, two Inference chat/completions 200 (synthesis ran), persisted run `lr_c483eae5831f44f6bf20be85` status DEGRADED.
- **Mechanism (requests 1 + 4, re-confirmed):** a memory-worded request takes the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## NEW THIS RUN — Memora restarted; R2 reply returned; local store gained a third fact

- Memora.service on Server 1 RESTARTED since run 5: MainPID 1916097 (run 5: 1775404). FRIDAY.service (415957), FRIDAY-Voice.service (415958), Inference.service (415534), IntelX.service (304511), Futuris.service (304513) all UNCHANGED from run 5. Restart cause / time not established from this evidence (no journal window was read for it); Memora is healthy now.
- Request 2 is the first request since run 4 to return a reply with the IntelX failure code (93.21s; run 5: 110s client timeout, no reply; run 4: 102.65s). The IntelX pipeline finished server-side at ~12:27:41 UTC (~25s after dispatch); the FRIDAY-side reply came at 12:28:49 UTC — a ~68s post-persist wait (run 5: ~80s, reply never came).
- The local memory store now holds THREE presentable facts (runs 1–5: two): masala chai, owner favorite test marker ZQ1794340686, and "my favorite color is teal" — remembered_count 3 in requests 1 and 4. The teal fact is new since run 5.
- The dispatch store was NOT reset: BEFORE total 2 = run 5's AFTER (completed 1, failed 1). Every dispatch record this run is therefore attributable to run 7 alone on top of the run-5 baseline: R2 `intelx` failed +1, R3 `inference` completed +1.
- Bridge did NOT flap this run: all 8 `run_shell` calls returned cleanly first try (run 5: ~8 IncompleteRead retries).

## Server map (run 7, ~17:56 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 1916097 NRestarts 0 (run 5: 1775404 — RESTARTED); `:8002/health` 200 in 0.0095s (run 5: 0.098s).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` worked throughout with zero flapping this run.
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 415957 NRestarts 0 (same as run 5 — NOT restarted); `FRIDAY-Voice.service` active/running MainPID 415958 NRestarts 0 (same); `Inference.service` active/running MainPID 415534 NRestarts 0 (same); `:10000/health` 200 in 1.65s (run 5: 1.12s); Inference `:8001/` 200 in 0.0038s (run 5: 0.0033s); checkout `2c69befd` (stale, same as runs 1–5).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 304511 NRestarts 0 (same as run 5); `Futuris.service` active/running MainPID 304513 NRestarts 0 (same); `intelx-soak-runner.service` INACTIVE/dead (same as runs 4–5; TASK-INT-032); IntelX `:8005/health` **503** in 1.43s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (same shape as runs 2–5).

## Dispatch records BEFORE (server 3, ~17:56 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 2, completed 1, failed 1; by_agent `{"intelx": 1, "inference": 1}` — identical to run 5's AFTER (no dispatches since run 5; FRIDAY did not restart).

## Request 1 — 17:56:44 IST (completed ~17:57:07 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1–5, for comparability)

- HTTP 200, total 23.14s, curl_exit=0 (run 5: 25.31s; run 4: 25.59s).
- Reply: local-memory fallback — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686 • my favorite color is teal." — answered NEITHER half again (no VyralX recall, no news), but now with the third fact.
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 3, memory_service_error null; latency persist_begin_ms 1875.7, dispatch_ms 19803.9, persist_finalize_ms 1418.7, total_ms 23098.3.
- FRIDAY journal (PID 415957): primary draw returned 19 hits; owner-fact probe draw 'my favorite preference boss surendra' returned 19 hits (3 presentable); "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" ONCE (12:27:01 UTC / 17:57:01 IST, inside R1's window); full-match retry merged 3 hits.
- Dispatch report AFTER: UNCHANGED — total 2. No new dispatch record.

## Request 2 — 17:57:16 IST (completed ~17:58:49 IST) — INTELX FAILURE CODE RECOVERED

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1–5)

- HTTP 200, total 93.21s, curl_exit=0 (run 5: 110.00s client timeout, HTTP 000, NO reply; run 4: 102.65s). **The reply returned this run.**
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Sources: []. The failure code is `synthesis_failed_cited_findings` — run 5's unknown resolved, same code as run 4.
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 89.72, task_state FAILED; latency persist_begin_ms 1927.5, dispatch_ms 89806.2, persist_finalize_ms 1433.4, total_ms 93167.0.
- Dispatch report AFTER: total 3 (was 2), failed 2 (was 1); by_agent adds `"intelx": 2` (was 1).
- Server-side the hop FIRED and FAILED: IntelX journal (PID 304511): Tavily `POST https://api.tavily.com/search` 200 at 12:27:24 UTC; article fetches 12:27:28–12:27:34 UTC via IP literals (183.177.68.210, 192.0.66.145, 66.33.60.66, 104.26.10.120, 199.232.136.81 — robots.txt + article URLs, 200/301s); `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 at 12:27:37 AND 12:27:38 (synthesis ran — two calls, as in run 5); 12:27:41 "live research persisted run_id=lr_c483eae5831f44f6bf20be85 status=DEGRADED write_ms=2833.2".
- Timing note: the IntelX pipeline finished server-side ~12:27:41 UTC (~25s after dispatch at ~12:27:16); the FRIDAY-side reply came at 12:28:49 UTC. The extra ~68s is FRIDAY-side waiting after the research persisted — cause not established. Two internal loopback `POST /api/chat` 200s were logged during R2's window (12:27:32, 12:28:35 UTC) plus a memory probe draw 'What is my favorite color?' (11 hits, 12:28:33 UTC); their mechanism is not attributed here.

## Request 3 — 17:59:03 IST (completed ~17:59:08 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as runs 2–5)

- HTTP 200, total 4.63s, curl_exit=0 (run 5: 4.92s; run 4: 4.59s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_758ccc514550`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1795.7, dispatch_ms 1377.4, persist_finalize_ms 1434.8, total_ms 4607.8; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T12:29:06.162929+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208 (identical to runs 3–5), latency_ms 363; task_result response "Groq's 2 ns inference latency outpaces Gemini's ~10 ms, giving faster replies;", confidence 0.55.
- FRIDAY journal: 12:29:05 UTC "[AUTONOMOUS DISPATCH] Sending typed task to INFERENCE via Mesh routing".
- Dispatch report AFTER: total 4 (was 3), completed 2 (was 1); by_agent adds `"inference": 2` (was 1).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~5s.**

## Request 4 — 17:59:15 IST (completed ~17:59:38 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as runs 2–5)

- HTTP 200, total 22.98s, curl_exit=0 (run 5: 17.60s; run 4: 23.05s).
- Reply: local-memory fallback again (masala chai + ZQ1794340686 + teal); metadata fast_path true, conversational true, memory_recall true, remembered_count 3; latency persist_begin_ms 1793.2, dispatch_ms 19717.4, persist_finalize_ms 1434.9, total_ms 22945.6.
- Dispatch report AFTER: UNCHANGED — total 4, completed 2, failed 2. No Inference, no IntelX dispatch.
- FRIDAY journal: primary draw returned 17 hits; owner-fact probe draw returned 19 hits (3 presentable); "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" ONCE (12:29:37 UTC / 17:59:37 IST, inside R4's window). **The deadline now fires in R4 too — 1x/1x this run vs 1x/0x in runs 4–5.**
- The memory wording still wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (run 5, updated)

- Live FRIDAY env (PID 415957, names only — no values read): `MEMORA_URL`, `FRIDAY_MEMORA_URL`, `FRIDAY_MEMORA_API_KEY`, `FRIDAY_MEMORA_REMOTE_ENABLED`, `INFERENCE_URL`, `FRIDAY_INFERENCE_URL`, `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` all present.
- Route probes from FRIDAY-Server this run: `https://friday-universe.duckdns.org/memora/health` 200 in 0.77s (run 5: 0.83s); exact recall path unauthenticated `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 0.74s** (run 5: 0.77s) (`Missing agent credentials`). Auth gate is fast; the route and handler are fast.
- Memora S1 `:8002/health` 200 in 0.0095s; service healthy (PID 1916097 — restarted since run 5).
- The deadline pattern changed: 1x in R1 AND 1x in R4 (runs 4–5: 1x/0x). The remote recall still never returns usable memory. The primary draw returns 19 hits and the owner-fact probe 19 hits (3 presentable) — the local store answers every time.
- Conclusion (unchanged): the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. Pinning it needs Memora-side timing of an authenticated recall + write — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run). The Memora restart between run 5 and run 7 did not change the outcome.

## IntelX diagnosis (run 5, updated — failure code recovered)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED.
- This run the synthesis step demonstrably ran again (TWO Inference chat/completions 200s, run 5: two) and the run persisted DEGRADED (`lr_c483eae5831f44f6bf20be85`, write_ms 2833.2) — and the failure code REACHED THE CLIENT this run: `synthesis_failed_cited_findings`. The run-4 code is confirmed as the live failure mode, not a one-off.
- Article fetches still go to IP literals (five hosts this run) — the fetch-layer fix (Host header / SNI, or resolve hostnames instead of IP literals) is still the evidenced repair, now across six runs.
- Persisted-run readback still not possible from the filesystem (run 4's `lr_00a8d2ed7121428384f956e0` was absent under `/opt/friday_universe/IntelX`; not re-checked this run). The record lives in the Oracle DB; readback via a DB query is owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + synthesis + persist all executed).
- NEW: the FRIDAY-side reply for a failed IntelX dispatch returned at 93.21s this run (run 5: never by 110s). The post-persist wait was ~68s (run 5: ~80s). The reply path after a persisted DEGRADED result still needs its own timing diagnosis — why ~70s elapses between persist and reply is not established.

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 415957) | answered, 23.14s, HTTP 200 | answered, 93.21s, HTTP 200 — code recovered | answered, 4.63s, HTTP 200 | answered, 22.98s, HTTP 200 |
| Inference (service PID 415534, `:8001` 200) | no dispatch record | synthesis calls observed in IntelX journal (2× chat/completions 200) | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 4.63s, task_758ccc514550** | no dispatch record |
| Memora (remote recall) | 1x 5.0s join timeout → local fallback (3 facts) | not exercised for recall | not exercised (receipt says routed_through_memora true) | 1x 5.0s join timeout → local fallback (3 facts) |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED (dispatch record), persisted DEGRADED `lr_c483eae5831f44f6bf20be85`; failure code `synthesis_failed_cited_findings` | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | reply with failure code, no highlights | terse completion reply | reply from local memory only |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from runs 1–5.
- `intelx-soak-runner.service` INACTIVE on IntelX-Server (TASK-INT-032) — pre-existing.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the task record holds a fragment ("Groq's 2 ns inference latency outpaces Gemini's ~10 ms, giving faster replies;", confidence 0.55), not a comparison.
- FRIDAY checkout on FRIDAY-Server `2c69befd`, behind main (same as runs 1–5).
- Memora S1 PID changed (1775404 → 1916097) while FRIDAY/Inference/IntelX/Futuris PIDs all unchanged — the S1 Memora service restarted between run 5 and run 7; cause/time not established.
- Bridge did not flap this run (0 IncompleteRead retries vs ~8 in run 5).
- Run 6 (P22-445, M6) has still not run — no branch, no PR; run 7 is the next executed run after run 5.

## What is owed next (coordinator decision)

- Memora authenticated-recall + write latency: Memora-side timing of `GET /v1/memories/search` (authenticated) and of the remote write to find which stage exceeds 5s; plus the mechanism behind the 1x/0x → 1x/1x deadline-line change — or raise the join deadline, a config decision, not a code fix here.
- IntelX cited-findings failure: the fix is in the fetch layer (Host header / SNI, or resolve hostnames instead of IP literals) — a code fix, now evidenced across six runs (failure code `synthesis_failed_cited_findings` confirmed live); plus DB readback of persisted run `lr_c483eae5831f44f6bf20be85` to confirm the finding set is empty at the source.
- FRIDAY-side reply latency after a failed IntelX dispatch: the reply path waited ~68s after the research persisted DEGRADED — needs a timing diagnosis of the post-persist wait (it returned this run at 93.21s; run 5 never returned by 110s).
- Memora restart between run 5 and run 7 (S1, PID 1775404 → 1916097): cause/time owed — if it was an operator restart, note it; if it was a crash loop, it needs its own task.
- Single-request multi-hop: the current router dispatches at most one specialist per `/api/chat` request (fast-path memory questions never leave FRIDAY). A true E2E flow needs either a multi-dispatch orchestration path or a request shape that chains hops — a design decision, not a probe gap.
- Board flip for P22-455 rides the coordinator board: this PR carries the evidence file only, no board hunk.

— Muse 1, 2026-12-03 ~18:01 IST
