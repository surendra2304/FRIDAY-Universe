# TASK-P22-84 — Integration: united end-to-end run 9 — EVIDENCE

- Task: Integration: united end-to-end run 9
- Assignment: WATCH537 §2 (hub #3204 comment 7368173387), re-slot from BE 09:58 §4; board flip rides board #48 PR #3309 (MERGED `d0910d95`)
- Claim: hub #3204 comment 7368318667 (2026-12-03 ~10:33 IST)
- Branch: `muse17/task-p22-84-integration-e2e-run-9` @ main `d0910d95`
- Run time: 2026-12-03 ~10:45–10:49 IST. All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "One real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 3 P22-392 (PR #3299 MERGED — E2E NOT PROVEN; Inference gap closed, Memora 5.0s timeout + IntelX failure unchanged). Prior state of this task: live leg BLOCKED on IntelX 503 (TP3 era); verdict #3017 skip-work.

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed, Memora unchanged, IntelX failure mode changed

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as runs 1–3, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 5.55s with a receipt (groq/openai/gpt-oss-20b, task `task_dc95d930c3db`, dispatch `inference: 3`).
- **Memora gap — NOT closed, unchanged.** Requests 1 and 4 hit the 5.0s join deadline again (4× + 2× = 6 total this run, same as run 3) and answered from the local store. NEW DETAIL: the write path timed out too — Memora cursor read failed (TimeoutError) + event consumption error + session capture failed (TimeoutError) at 05:18:02–03 UTC, in the req2 persist window (run 3 reported one write TimeoutError at 03:37:34 UTC).
- **IntelX gap — NOT closed, failure mode CHANGED.** Request 2 dispatched IntelX and FAILED — but with a new reason, `synthesis_failed_cited_findings` (runs 1–3: `sourced_findings_unverified`), and took 110.77s (run 3: 30.27s). Retrieval itself reached 200s (Tavily search, Google News RSS) before a robots-policy RemoteProtocolError for journaliststoolbox.ai; the persisted run is DEGRADED. The synthesis stage, not retrieval, is now where the run dies — the fetch-layer hypothesis from run 3 (IP-literal/Host-header) does not explain this run.
- **Mechanism (request 4, re-confirmed):** a combined multi-agent request falls back to the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword, and memory-worded questions take the fast path. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## Server map (run 9, ~10:44–10:52 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 1775404 NRestarts 0 (run 3: 1722619 — the service restarted between runs; healthy now); `:8002/health` 200 in ~0.005s.
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` worked throughout with NO flapping this run — all calls returned parsed results first try.
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 388163 NRestarts 0 (same PID as runs 1–3 — no restart since); `FRIDAY-Voice.service` active/running; `Inference.service` active/running MainPID 183326 NRestarts 0 (same PID as runs 1–3); `:10000/health` 200 in 1.11s; Inference `:8001/` 200 in 0.0033s; checkout `2c69befd` (stale, same as run 3).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 230895 NRestarts 0 (same as runs 1–3); `Futuris.service` active/running; `intelx-soak-runner.service` inactive (run 3: FAILED — now inactive; pre-existing, TASK-INT-032); IntelX `:8005/health` **503** in 3.28s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (identical to run 3, including ~3.3s).

## Dispatch records BEFORE (server 3, ~10:44 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 11, completed 8, failed 3;
by_agent Memora 4, IntelX 1, Inference 1, intelx 3, inference 2. (Identical to run 3's AFTER state — no dispatch activity between the runs.)

## Request 1 — 10:45:01 IST (completed ~10:45:33 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1–3, for comparability)

- HTTP 200, total 32.34s, curl_exit=0 (run 3: 30.65s).
- Reply: identical to runs 1–3 — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686" — answered NEITHER half again (no VyralX recall, no news).
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 2, memory_service_error null; latency persist_begin_ms 1874.4, dispatch_ms 28978.2, persist_finalize_ms 1424.7, total_ms 32277.2.
- FRIDAY journal (PID 388163): "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" FOUR times (05:15:11, :18, :25, :32 UTC).
- Dispatch report AFTER: UNCHANGED — total 11, completed 8, failed 3. No new dispatch record.

## Request 2 — 10:45:50 IST (completed ~10:47:41 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1–3)

- HTTP 200, total 110.77s, curl_exit=0 (run 3: 30.27s).
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." — NEW failure reason (runs 1–3: sourced_findings_unverified).
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 107.49, task_state FAILED; latency persist_begin_ms 1795.3, dispatch_ms 107557.1, persist_finalize_ms 1402.3, total_ms 110754.8.
- Dispatch report AFTER: total 12 (was 11), failed 4 (was 3); by_agent adds `"intelx": 4` (was 3). The IntelX hop FIRED and FAILED, as in runs 1–3.
- IntelX journal (PID 230895, 05:15:59–05:16:20 UTC): `POST https://api.tavily.com/search` 200; `GET https://news.google.com/rss/search?q=...` 200; 05:16:06 WARNING "Robots policy check failed for journaliststoolbox.ai (RemoteProtocolError); denying fetch until retried."; 05:16:20 "live research persisted run_id=lr_09b81df68ce749679fbcff11 status=DEGRADED write_ms=2821.4".
- The persisted run record was NOT found in files under `/opt/friday_universe/IntelX` (bounded grep over `*.json`/`*.jsonl` + data dirs) — persisted runs live in the Oracle DB (same as run 3's note). The journal line is the evidence for the persisted run.
- The synthesis stage is now the failing stage: retrieval reached 200s, then a robots-policy denial on one source, then synthesis failed for lack of cited findings. The run-3 IP-literal/Host-header hypothesis does not explain this run — no IP-literal fetches appear in this window.

## Request 3 — 10:48:04 IST (completed ~10:48:09 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as runs 1–3)

- HTTP 200, total 5.55s, curl_exit=0 (run 3: 4.85s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_dc95d930c3db`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 2324.2, dispatch_ms 1794.9, persist_finalize_ms 1407.0, total_ms 5526.1; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T05:18:06.964347+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208, latency_ms 361; task_result response "Groq's 2 Tflops per GPU delivers lower latency for short, high-frequency", confidence 0.55.
- Dispatch report AFTER: total 13 (was 12), completed 9 (was 8); by_agent adds `"inference": 3` (was 2).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~5s.**

## Request 4 — 10:48:20 IST (completed ~10:48:50 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as runs 1–3)

- HTTP 200, total 29.35s, curl_exit=0 (run 3: 28.75s).
- Reply: local-memory fallback again (masala chai + ZQ1794340686); metadata fast_path true, conversational true, memory_recall true, remembered_count 2; latency persist_begin_ms 1777.5, dispatch_ms 26149.1, persist_finalize_ms 1408.1, total_ms 29334.7.
- Dispatch report AFTER: UNCHANGED — total 13, completed 9, failed 4. No Inference, no IntelX dispatch.
- FRIDAY journal: 2× 5.0s join deadline (05:18:29, :42 UTC).
- The memory wording wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (run 3, re-confirmed + 1 new)

- Recall path: 6× 5.0s join deadline this run (req1 4×, req4 2×; run 3: 3× + 3× = 6) — the Memora recall join still times out on every memory-worded request, even though Memora itself is healthy (`:8002/health` 200 in ~0.005s, Oracle backend healthy, records read back byte-identical in the paired-verdict re-probe this same run).
- Write path: TimeoutError re-confirmed with new detail — cursor read failed + event consumption error + session capture failed (05:18:02–03 UTC), in the req2 persist window. The write/persist path to remote Memora times out too, not only recall.
- The join/write timeouts are a FRIDAY↔Memora transport/latency problem (the remote call itself exceeds 5.0s), not a Memora availability problem.

## Five states

- implemented: YES (run-9 live leg executed, 4 real requests, evidence filed on branch `muse17/task-p22-84-integration-e2e-run-9`)
- tested: YES (live leg + journal diagnosis, first-hand)
- merged: NO (this PR)
- deployed: NO
- production-verified: NO (E2E NOT PROVEN — paired verification is the verdict duty, not yet assigned)

## Gaps disclosed

- Persisted IntelX run `lr_09b81df68ce749679fbcff11` not located in files (Oracle DB) — journal line is the evidence.
- Req1 journal shows 4 join-deadline lines vs run 3's 3 (req4 shows 2 vs 3); total 6 both runs — per-request split varies, total unchanged.
- Board flip rides board #48 PR #3309 (already MERGED `d0910d95`); this PR carries no board hunk.

— Muse 17
