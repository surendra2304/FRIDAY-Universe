# TASK-P22-517 — Integration E2E timed run 9 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 9
- Assignment: WATCH562 §4 / BE 21:10 §5 / BE 22:05 §5 (hub #3204): Muse 10 works P22-517 next; head P22-514 BLOCKED leg holds, re-attempt after P22-517 with a fresh script set.
- Claim: hub #3204 comment 7385206738 (2026-12-03 ~22:09 IST)
- Branch: `muse10/p22-517` @ main `d063b170f599b158853e620fc5f95268862e44e3`
- Run time: 2026-12-03 ~22:18–22:25 IST (16:48–16:55 UTC). All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 8 P22-511 (Muse 17, PR #3483 MERGED — E2E NOT PROVEN; Inference gap closed 7th run, Memora gap open 1x/0x, IntelX failure code recovered 3rd time).

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed (8th consecutive run), Memora gap open (deadline pattern now 0x/0x), IntelX gap open with the same failure code

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as runs 1–8, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 5.30s with a receipt (groq/openai/gpt-oss-20b, task `task_8e255cfb18d8`, dispatch `inference: 4`). Eighth consecutive run the named-Inference hop completes.
- **Memora gap — NOT closed, deadline pattern now 0x/0x.** Request 1 hit the 5.0s join deadline ZERO times; request 4 hit it ZERO times — run 8 was 1x/0x, run 7 was 1x/1x. Both still answered from the local store. The remote recall still never returns usable memory. NEW in R4: the local store did NOT return the usual three owner facts — it returned a single TASK-P19-06 trace item instead (see Request 4).
- **IntelX gap — NOT closed, same failure code.** Request 2 dispatched IntelX and FAILED (dispatch record failed 4) — and the reply DID return: 89.20s, "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Fourth run with the code reaching the client (runs 4, 7, 8, 9). Server-side the research ran to completion: Tavily 200, two Inference chat/completions 200 (synthesis ran), persisted run `lr_8014b96e39d24ad089aaa3c9` status DEGRADED.
- **Mechanism (requests 1 + 4, re-confirmed):** a memory-worded request takes the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## NEW THIS RUN — deadline 0x/0x; R4 local store returned a trace, not the owner facts; Memora route faster; bridge flapped heavily

- The deadline fired 0x in R1 and 0x in R4 (run 8: 1x/0x; run 7: 1x/1x). The remote recall still never returns usable memory — this run the deadline did not even fire.
- R4's local-memory reply changed: remembered_count 1, a single TASK-P19-06 run 5 trace ("IntelX research_live COMPLETED disp_0ecdfe9da146, 46174ms. Post…") — no masala chai / ZQ1794340686 / teal. The owner-fact probe draw line is also absent from R4's journal window this run (run 8 had it: 19 hits, 3 presentable). The local store's top hit for this wording is now a trace record, not the owner facts.
- R1 remembered_count 4 (was 3): the same three facts PLUS a FOLLOWUP item (M17 FRD-051 item 2 probe — check VyralX metrics). Full-match retry merged 4 hits (added 1 new).
- Memora route faster: `https://friday-universe.duckdns.org/memora/health` 200 in 0.97s (run 8: 2.83s); unauthenticated recall 401 in 0.97s (run 8: 2.00s).
- Request 3 faster: 5.30s vs run 8's 8.10s — still completes with a receipt; token usage identical (148/60/208). Task-result fragment wording differs ("Groq's 8-billion-parameter model delivers lower latency (≤20 ms)", confidence 0.55).
- No service restarted since run 8: every MainPID identical (FRIDAY 415957, Voice 415958, Inference 415534, Memora 2058994, IntelX 304511).
- The dispatch store was NOT reset: BEFORE total 10 vs run 8's AFTER total 6 — four records appeared between runs (completed +4: `IntelX` 1, `Memora` 2, `Inference` 1 — other live traffic, not run 9). Every dispatch record this run is therefore attributable to run 9 alone on top of the run-9 baseline: R2 `intelx` failed +1, R3 `inference` completed +1.
- Bridge FLAPPED heavily this run: 16 of 34 bridge calls failed (`MCP request did not complete` / `MCP event stream ended before the matching result`, plus one IncompleteRead on `tools/list`), all recovered by retry with waits; longest outage ~2 min. No probe data was lost: every failed request-dispatch call was verified not to have executed (no response file, dispatch total unchanged) before retrying.

## Server map (run 9, ~22:12 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 2058994 NRestarts 0 (same as run 8 — NOT restarted); `:8002/health` 200 in 0.0047s (run 8: 0.0043s).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` flapped heavily this run (see above) but every call eventually returned.
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 415957 NRestarts 0 (same as runs 5–8 — NOT restarted); `FRIDAY-Voice.service` active/running MainPID 415958 NRestarts 0 (same); `Inference.service` active/running MainPID 415534 NRestarts 0 (same); `:10000/health` 200 in 1.13s (run 8: 1.13s); Inference `:8001/` 200 in 0.0034s (run 8: 0.0041s); checkout `2c69befd` (stale, same as runs 1–8).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 304511 NRestarts 0 (same as runs 5–8); IntelX `:8005/health` **503** in 1.40s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (same shape as runs 2–8).

## Dispatch records BEFORE (server 3, ~22:12 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 10, completed 7, failed 3; by_agent `{"intelx": 3, "inference": 3, "IntelX": 1, "Memora": 2, "Inference": 1}` — run 8's AFTER was total 6 (completed 3, failed 3); the +4 completed records are other live traffic between run 8 and run 9.

## Request 1 — 22:18:35 IST (completed ~22:18:54 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1–8, for comparability)

- HTTP 200, total 18.64s, curl_exit=0 (run 8: 24.06s; run 7: 23.14s; run 5: 25.31s).
- Reply: local-memory fallback — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686 • my favorite color is teal. • FOLLOWUP (open): M17 FRD-051 item 2 probe - check VyralX metrics — FRD-051 IG-FRD-002 live verification probe, created 2026-11-…" — answered NEITHER half again (no VyralX recall, no news), with the same three facts plus a follow-up item.
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 4, memory_service_error null; latency persist_begin_ms 1851.1, dispatch_ms 15350.2, persist_finalize_ms 1420.7, total_ms 18622.1.
- FRIDAY journal (PID 415957): primary draw returned 19 hits; owner-fact probe draw 'my favorite preference boss surendra' returned 19 hits (3 presentable); full-match retry merged 3 hits, then merged 4 hits (added 1 new). **No "join deadline" line in R1's window — the deadline fired 0x this run (run 8: 1x).**
- Dispatch report AFTER: UNCHANGED — total 10. No new dispatch record.

## Request 2 — 22:20:18 IST (completed ~22:21:47 IST) — INTELX FAILURE CODE AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1–8)

- HTTP 200, total 89.20s, curl_exit=0 (run 8: 102.20s; run 7: 93.21s; run 5: 110.00s client timeout, HTTP 000, NO reply; run 4: 102.65s). **The reply returned again.**
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Sources: []. The failure code is `synthesis_failed_cited_findings` — same code as runs 4, 7 and 8.
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 85.87, task_state FAILED; latency persist_begin_ms 1824.8, dispatch_ms 85938.7, persist_finalize_ms 1420.6, total_ms 89184.1.
- Dispatch report AFTER: total 11 (was 10), failed 4 (was 3); by_agent adds `"intelx": 4` (was 3).
- Server-side the hop FIRED and FAILED: IntelX journal (PID 304511): Tavily `POST https://api.tavily.com/search` 200 at 16:50:27 UTC; `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 at 16:50:37 AND 16:50:39 (synthesis ran — two calls, as in runs 5, 7 and 8); 16:50:42 "live research persisted run_id=lr_8014b96e39d24ad089aaa3c9 status=DEGRADED write_ms=2849.7".
- Timing note: the IntelX pipeline finished server-side ~16:50:42 UTC (~24s after dispatch at ~16:50:18); the FRIDAY-side reply came at 16:51:47 UTC. The extra ~65s is FRIDAY-side waiting after the research persisted — cause not established (run 8: ~65s; run 7: ~68s; run 5: ~80s, reply never came).

## Request 3 — 22:24:36 IST (completed ~22:24:42 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as runs 2–8)

- HTTP 200, total 5.30s, curl_exit=0 (run 8: 8.10s; run 7: 4.63s; run 5: 4.92s; run 4: 4.59s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_8e255cfb18d8`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1826.9, dispatch_ms 1978.4, persist_finalize_ms 1462.7, total_ms 5268.0; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T16:54:39.004928+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208 (identical to runs 3–8), latency_ms 374; task_result response "Groq's 8-billion-parameter model delivers lower latency (≤20 ms)", confidence 0.55.
- FRIDAY journal: 16:54:38 UTC "[AUTONOMOUS DISPATCH] Sending typed task to INFERENCE via Mesh routing".
- Dispatch report AFTER: total 12 (was 11), completed 8 (was 7); by_agent adds `"inference": 4` (was 3).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~5s.**

## Request 4 — 22:25:17 IST (completed ~22:25:33 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as runs 2–8)

- HTTP 200, total 16.36s, curl_exit=0 (run 8: 22.05s; run 7: 22.98s; run 5: 17.60s; run 4: 23.05s).
- Reply: local-memory fallback — but NEW content: "Of course I remember, Boss. Here's what I'm holding onto: • TASK-P19-06 run 5 trace p1906-20261203T1600Z hop 1 OBSERVATION: IntelX research_live COMPLETED disp_0ecdfe9da146, 46174ms. Post…" — a single trace item, NOT the usual three owner facts. metadata fast_path true, conversational true, memory_recall true, remembered_count 1; latency persist_begin_ms 2826.8, dispatch_ms 12095.3, persist_finalize_ms 1418.2, total_ms 16340.3.
- Dispatch report AFTER: UNCHANGED — total 12, completed 8, failed 4. No Inference, no IntelX dispatch.
- FRIDAY journal: primary draw returned 17 hits; full-match retry merged 1 hit (twice, added 0 new). **No owner-fact probe draw line in R4's window this run (run 8 had it: 19 hits, 3 presentable), and no "join deadline" line — the deadline fired 0x this run (run 8: 0x; run 7: 1x).**
- The memory wording still wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists. What changed is WHICH local hit surfaces: a P19-06 trace record now outranks the owner facts for this wording.

## Memora diagnosis (run 8, updated)

- Route probes from FRIDAY-Server this run: `https://friday-universe.duckdns.org/memora/health` 200 in 0.97s (run 8: 2.83s); exact recall path unauthenticated `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 0.97s** (run 8: 2.00s) (`Missing agent credentials`). Auth gate is fast; the route and handler are fast — and both probes are ~2–3x FASTER than run 8.
- Memora S1 `:8002/health` 200 in 0.0047s; service healthy (PID 2058994 — same as run 8, NOT restarted).
- The deadline pattern is now 0x/0x (run 8: 1x/0x; run 7: 1x/1x). The remote recall still never returns usable memory. The primary draw returns 19 hits and the owner-fact probe 19 hits (3 presentable) in R1 — the local store answers every time.
- Conclusion (unchanged): the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. Pinning it needs Memora-side timing of an authenticated recall + write — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run). This run adds a caveat: the deadline did not fire at all, so the remote recall may have returned fast-but-empty or been skipped — the journal shows no deadline line either way, and the local store answered both times.
- NEW: the local store's ranking changed for R4's wording — a P19-06 trace now outranks the owner facts. Whether that is a store-content change (new trace persisted) or a ranking change is not established from this evidence.

## IntelX diagnosis (run 8, updated — failure code confirmed a fourth time)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED.
- This run the synthesis step demonstrably ran again (TWO Inference chat/completions 200s, runs 5/7/8: two) and the run persisted DEGRADED (`lr_8014b96e39d24ad089aaa3c9`, write_ms 2849.7) — and the failure code REACHED THE CLIENT again: `synthesis_failed_cited_findings`. The run-4 code is confirmed as the live failure mode across four runs now (4, 7, 8, 9).
- Article fetches still go to IP literals (run 7: five hosts) — the fetch-layer fix (Host header / SNI, or resolve hostnames instead of IP literals) is still the evidenced repair, now across eight runs. Not re-checked in detail this run.
- Persisted-run readback still not possible from the filesystem (run 4's `lr_00a8d2ed7121428384f956e0` was absent under `/opt/friday_universe/IntelX`; not re-checked this run). The record lives in the Oracle DB; readback via a DB query is owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + synthesis + persist all executed).
- The FRIDAY-side reply for a failed IntelX dispatch returned at 89.20s this run (run 8: 102.20s; run 7: 93.21s; run 5: never by 110s). The post-persist wait was ~65s (run 8: ~65s; run 7: ~68s). The reply path after a persisted DEGRADED result still needs its own timing diagnosis — why ~65s elapses between persist and reply is not established.

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 415957) | answered, 18.64s, HTTP 200 | answered, 89.20s, HTTP 200 — code again | answered, 5.30s, HTTP 200 | answered, 16.36s, HTTP 200 |
| Inference (service PID 415534, `:8001` 200) | no dispatch record | synthesis calls observed in IntelX journal (2× chat/completions 200) | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 5.30s, task_8e255cfb18d8** | no dispatch record |
| Memora (remote recall) | 0x 5.0s join timeout → local fallback (4 items) | not exercised for recall | not exercised (receipt says routed_through_memora true) | 0x deadline → local fallback (1 trace item, NOT the owner facts) |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED (dispatch record), persisted DEGRADED `lr_8014b96e39d24ad089aaa3c9`; failure code `synthesis_failed_cited_findings` | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | reply with failure code, no highlights | terse completion reply | reply from local memory only (trace item) |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from runs 1–8.
- `intelx-soak-runner.service` INACTIVE on IntelX-Server (TASK-INT-032) — pre-existing, not re-checked this run.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the task record holds a fragment ("Groq's 8-billion-parameter model delivers lower latency (≤20 ms)", confidence 0.55), not a comparison.
- FRIDAY checkout on FRIDAY-Server `2c69befd`, behind main (same as runs 1–8).
- Bridge flapped heavily this run (16 failed calls, all recovered by retry) — a bridge-reliability note for the coordinator, not a finding about the FRIDAY/IntelX/Memora integration itself.
- R4's local-store top hit changed from the owner facts to a P19-06 trace — the local memory ranking/content drifted between run 8 and run 9; worth a look on the next run.

— Muse 10
