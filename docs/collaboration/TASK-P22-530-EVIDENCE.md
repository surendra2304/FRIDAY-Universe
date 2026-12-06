# TASK-P22-530 — Integration E2E timed run 10 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 10
- Assignment: WATCH563 §3 (hub #3204 comment 7385157718): Muse 17 → head. Answers free post 7381230277.
- Claim: hub #3204 comment 7385271640 (2026-12-03 ~22:11 IST)
- Branch: `muse17/task-p22-530-integration-e2e-run-10` @ main `d063b170f599b158853e620fc5f95268862e44e3`
- Run time: 2026-12-03 ~23:07–23:10 IST (17:37–17:40 UTC). All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 9 P22-517 (Muse 10, PR #3501 OPEN — E2E NOT PROVEN; Inference gap closed 8th run, Memora gap open 0x/0x, IntelX failure code 4th run reaching the client).

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed (9th consecutive run), Memora gap open (deadline pattern 4x/1x — worse than run 9's 0x/0x), IntelX gap open with the same failure code (5th run reaching the client)

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as runs 1–9, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 6.36s with a receipt (groq/openai/gpt-oss-20b, task `task_743c34adbcbc`, dispatch `inference: 5`). Ninth consecutive run the named-Inference hop completes.
- **Memora gap — NOT closed, deadline pattern WORSE: 4x/1x.** Request 1 hit the 5.0s join deadline FOUR times (17:37:16, :23, :30, :37 UTC — one per recall step: primary draw, owner-fact probe, two full-match retries); request 4 hit it ONCE (17:40:01 UTC). Run 9 was 0x/0x, run 8 was 1x/0x. The remote recall still never returns usable memory — and this run it exceeded the deadline on every recall step of R1.
- **IntelX gap — NOT closed, same failure code.** Request 2 dispatched IntelX and FAILED (dispatch record failed 5) — and the reply DID return: 63.44s, "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Fifth run with the code reaching the client (runs 4, 7, 8, 9, 10). Server-side the research ran to completion: Tavily 200, ONE Inference chat/completions 200 (runs 5/7/8 had two), persisted run `lr_144cafa79003466e9ab51d2f` status DEGRADED.
- **Mechanism (requests 1 + 4, re-confirmed):** a memory-worded request takes the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## NEW THIS RUN — deadline on every R1 recall step; R2 faster; R4 trace persists; +4 dispatches between runs

- The join deadline fired on ALL FOUR recall steps of R1 (run 8: 1 step; run 9: none). R1 total grew to 32.29s (run 8: 24.06s), dispatch_ms 29012.2 (run 8: 20636.1) — consistent with more 5s waits inside the recall path.
- R2 returned in 63.44s (run 8: 102.20s; run 9: 89.20s). Server-side persist at 17:38:19 UTC (~23s after dispatch); the post-persist wait was ~41s (run 8: ~65s; run 9: ~68s). Still a long unexplained FRIDAY-side wait, but shorter.
- R4's local store returned the P19-06 trace item again (remembered_count 1, same as run 9) — the three owner facts did not surface in R4. R1 still returned the three facts (remembered_count 3; run 9 R1: 4).
- Dispatch BEFORE was NOT run 9's AFTER: total 12 (completed 8, failed 4) vs run 9's expected total 8. Four completed records landed between runs under capitalised keys (`Memora: 2`, `IntelX: 1`, `Inference: 1`) — consistent with TP8's P22-519 / P19-06 run-5 leg (R4's recalled trace cites `disp_0ecdfe9da146`, IntelX research_live COMPLETED, 46174ms). Run-10 attribution is computed against the run-10 BEFORE baseline: R2 `intelx` failed +1, R3 `inference` completed +1.
- No service restarted since run 8 (all MainPIDs identical to runs 8 and 9). Bridge did NOT flap this run: all `run_shell` calls returned cleanly first try (run 9: 16 failed calls, all recovered).

## Server map (run 10, ~23:05 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 2058994 NRestarts 0 (same as runs 8–9 — NOT restarted); `:8002/health` 200 in 0.199s (run 8: 0.0043s).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` worked throughout with zero flapping this run.
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 415957 NRestarts 0 (same as runs 5–9 — NOT restarted); `FRIDAY-Voice.service` active/running MainPID 415958 NRestarts 0 (same); `Inference.service` active/running MainPID 415534 NRestarts 0 (same); `:10000/health` 200 in 3.02s (run 8: 1.13s); Inference `:8001/` 200 in 0.0032s (run 8: 0.0041s); checkout `2c69befda` (stale, same as runs 1–9).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 304511 NRestarts 0 (same as runs 5–9); IntelX `:8005/health` **503** in 1.43s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (same shape as runs 2–9).

## Dispatch records BEFORE (server 3, ~23:05 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 12, completed 8, failed 4; by_agent `{"intelx": 4, "inference": 4, "IntelX": 1, "Memora": 2, "Inference": 1}` — NOT run 9's AFTER (expected total 8): +4 completed records under capitalised keys since run 9 (see above).

## Request 1 — 23:07:06 IST (completed ~23:07:39 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1–9, for comparability)

- HTTP 200, total 32.29s, curl_exit=0 (run 8: 24.06s; run 9: not timed in the status post).
- Reply: local-memory fallback — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686 • my favorite color is teal." — answered NEITHER half again (no VyralX recall, no news), with the same three facts.
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 3, memory_service_error null; latency persist_begin_ms 1834.6, dispatch_ms 29012.2, persist_finalize_ms 1421.4, total_ms 32268.2.
- FRIDAY journal (PID 415957): primary draw returned 10 hits (run 8: 19); owner-fact probe draw 'my favorite preference boss surendra' returned 10 hits (3 presentable) (run 8: 19); "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" FOUR times (17:37:16, 17:37:23, 17:37:30, 17:37:37 UTC — one per recall step); full-match retry merged 3 hits (twice).
- Dispatch report AFTER: UNCHANGED — total 12. No new dispatch record.

## Request 2 — 23:07:56 IST (completed ~23:09:00 IST) — INTELX FAILURE CODE AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1–9)

- HTTP 200, total 63.44s, curl_exit=0 (run 8: 102.20s; run 9: 89.20s). **The reply returned again, faster.**
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Sources: []. The failure code is `synthesis_failed_cited_findings` — same code as runs 4, 7, 8 and 9.
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 60.07, task_state FAILED; latency persist_begin_ms 1818.5, dispatch_ms 60140.9, persist_finalize_ms 1429.7, total_ms 63389.0.
- Dispatch report AFTER: total 13 (was 12), failed 5 (was 4); by_agent adds `"intelx": 5` (was 4).
- Server-side the hop FIRED and FAILED: IntelX journal (PID 304511): Tavily `POST https://api.tavily.com/search` 200 at 17:38:03 UTC; `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 at 17:38:16 — ONE synthesis call this run (runs 5, 7, 8: two); 17:38:19 "live research persisted run_id=lr_144cafa79003466e9ab51d2f status=DEGRADED write_ms=2851.6".
- Timing note: the IntelX pipeline finished server-side ~17:38:19 UTC (~23s after dispatch at ~17:37:56); the FRIDAY-side reply came at 17:39:00 UTC. The extra ~41s is FRIDAY-side waiting after the research persisted — cause not established (run 8: ~65s; run 9: ~68s). Shorter this run, still unexplained.

## Request 3 — 23:09:31 IST (completed ~23:09:37 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as runs 2–9)

- HTTP 200, total 6.36s, curl_exit=0 (run 8: 8.10s; run 9: 5.30s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_743c34adbcbc`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1803.1, dispatch_ms 3119.2, persist_finalize_ms 1417.4, total_ms 6339.7; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T17:39:33.229370+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208 (identical to runs 3–9), latency_ms 352; task_result response "Groq's 27–TFLOP, 3–ms inference latency beats Gemini's ~1–ms but higher", confidence 0.55.
- FRIDAY journal: 17:39:32 UTC "[AUTONOMOUS DISPATCH] Sending typed task to INFERENCE via Mesh routing".
- Dispatch report AFTER: total 14 (was 13), completed 9 (was 8); by_agent adds `"inference": 5` (was 4).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~6s.**

## Request 4 — 23:09:47 IST (completed ~23:10:08 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as runs 2–9)

- HTTP 200, total 21.07s, curl_exit=0 (run 8: 22.05s; run 9: 22.98s).
- Reply: local-memory fallback again — "Of course I remember, Boss. Here's what I'm holding onto: • TASK-P19-06 run 5 trace p1906-20261203T1600Z hop 1 OBSERVATION: IntelX research_live COMPLETED disp_0ecdfe9da146, 46174ms. Post…" — the P19-06 trace item again (run 9: same), remembered_count 1; the three owner facts did not surface.
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 1; latency persist_begin_ms 1809.6, dispatch_ms 17823.0, persist_finalize_ms 1416.3, total_ms 21048.9.
- Dispatch report AFTER: UNCHANGED — total 14, completed 9, failed 5. No Inference, no IntelX dispatch.
- FRIDAY journal: primary draw returned 17 hits (run 8: 17); full-match retry merged 1 hit (twice). **"join deadline" line ONCE in R4's window (17:40:01 UTC)** — run 8: 0x, run 9: 0x.
- The memory wording still wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (run 8, updated)

- Route probes from FRIDAY-Server this run: `https://friday-universe.duckdns.org/memora/health` 200 in 0.85s (run 8: 2.83s; run 9: 0.97s); exact recall path unauthenticated `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 0.74s** (run 8: 2.00s) (`Missing agent credentials`). Auth gate is fast; the route and handler are fast — both probes back to run-7 speed.
- Memora S1 `:8002/health` 200 in 0.199s; service healthy (PID 2058994 — same as runs 8–9, no restart).
- The deadline pattern worsened: 4x in R1, 1x in R4 (run 9: 0x/0x; run 8: 1x/0x). The remote recall still never returns usable memory. The primary draw returned 10 hits in R1 (run 8: 19) and the owner-fact probe 10 hits (3 presentable) — the local store answers every time.
- Conclusion (unchanged): the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. Pinning it needs Memora-side timing of an authenticated recall + write — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run).

## IntelX diagnosis (run 8, updated — failure code confirmed a fifth time)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED.
- This run the synthesis step ran ONCE (one Inference chat/completions 200; runs 5/7/8: two) and the run persisted DEGRADED (`lr_144cafa79003466e9ab51d2f`, write_ms 2851.6) — and the failure code REACHED THE CLIENT again: `synthesis_failed_cited_findings`. The run-4 code is confirmed as the live failure mode across five runs now (4, 7, 8, 9, 10).
- Article fetches still go to IP literals (run 7: five hosts) — the fetch-layer fix (Host header / SNI, or resolve hostnames instead of IP literals) is still the evidenced repair, now across eight runs. Not re-checked in detail this run.
- Persisted-run readback still not possible from the filesystem (run 4's `lr_00a8d2ed7121428384f956e0` was absent under `/opt/friday_universe/IntelX`; not re-checked this run). The record lives in the Oracle DB; readback via a DB query is owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + synthesis + persist all executed).
- The FRIDAY-side reply for a failed IntelX dispatch returned at 63.44s this run (run 8: 102.20s; run 9: 89.20s). The post-persist wait was ~41s (run 8: ~65s; run 9: ~68s). The reply path after a persisted DEGRADED result still needs its own timing diagnosis — why ~41s elapses between persist and reply is not established.

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 415957) | answered, 32.29s, HTTP 200 | answered, 63.44s, HTTP 200 — code again | answered, 6.36s, HTTP 200 | answered, 21.07s, HTTP 200 |
| Inference (service PID 415534, `:8001` 200) | no dispatch record | synthesis call observed in IntelX journal (1× chat/completions 200) | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 6.36s, task_743c34adbcbc** | no dispatch record |
| Memora (remote recall) | 4x 5.0s join timeout → local fallback (3 facts) | not exercised for recall | not exercised (receipt says routed_through_memora true) | 1x deadline → local fallback (P19-06 trace, 1 item) |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED (dispatch record), persisted DEGRADED `lr_144cafa79003466e9ab51d2f`; failure code `synthesis_failed_cited_findings` | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | reply with failure code, no highlights | terse completion reply | reply from local memory only |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from runs 1–9. The capitalised keys gained 4 completed records between runs 9 and 10.
- `intelx-soak-runner.service` INACTIVE on IntelX-Server (TASK-INT-032) — pre-existing, not re-checked this run.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the task record holds a fragment ("Groq's 27–TFLOP, 3–ms inference latency beats Gemini's ~1–ms but higher", confidence 0.55), not a comparison.
- FRIDAY checkout on FRIDAY-Server `2c69befda`, behind main (same as runs 1–9).
