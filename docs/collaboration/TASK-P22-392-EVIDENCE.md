# TASK-P22-392 — Integration E2E timed run 3 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 3
- Assignment: WATCH534 §2 (hub #3204 comment 7366152037) + addendum 7366181673; answers free posts 7365623796 + 7365807110 + 7366080124
- Claim: hub #3204 comment 7366362694 (2026-12-03 ~08:45 IST)
- Branch: `muse17/task-p22-392-integration-e2e-run3` @ main `b6dbc539` (created @ `422a0ff8`, fast-forwarded to `b6dbc539` after PR #3286 merged 08:52:13 IST; 0 commits before the fast-forward)
- Run time: 2026-12-03 ~09:05–09:09 IST. All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 2 P22-378 (PR #3276 MERGED — E2E NOT PROVEN; Memora 5.0s timeout + IntelX failure + missing Inference hop in run 1, Inference gap closed in run 2).

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed, other 2 unchanged, 2 findings narrowed

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as run 2, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 4.85s with a receipt (groq/openai/gpt-oss-20b, task `task_c29a8b4bf5bd`, dispatch `inference: 2`).
- **Memora gap — NOT closed, unchanged.** Requests 1 and 4 hit the 5.0s join deadline again (3× each — 6 total this run, same as run 2) and answered from the local store. NEW: the write path timed out too (see below).
- **IntelX gap — NOT closed, root-cause narrowed further.** Request 2 dispatched IntelX and failed identically to runs 1+2 (`sourced_findings_unverified`, 0 sources) — but this run's article fetches were YouTube watch pages fetched via Google IP literals, which cannot yield quotable passages; the IP-literal/Host-header fix hypothesis is now the leading explanation.
- **Mechanism (request 4, re-confirmed):** a combined multi-agent request falls back to the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword, and memory-worded questions take the fast path. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## Server map (run 3, ~09:05–09:10 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 1722619 NRestarts 0 (run 2: 1330907 — the service restarted between runs; healthy now); `:8002/health` 200 in 0.086s (run 2: 0.0054s).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `get_system_info` OK (S1/S2 ONLINE); `run_shell` worked throughout with NO flapping this run — all 9 calls returned parsed results first try (run 2: ~10 failures with 20–90s backoffs).
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 388163 NRestarts 0 (same PID as runs 1+2 — no restart since); `FRIDAY-Voice.service` active/running; `Inference.service` active/running MainPID 183326 NRestarts 0 (same PID as runs 1+2); `:10000/health` 200 in 1.08s; Inference `:8001/` 200 in 0.0035s; checkout `2c69befd` (stale, same as run 2).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 230895 NRestarts 0 (same as run 2); `Futuris.service` active/running; `intelx-soak-runner.service` FAILED (pre-existing, TASK-INT-032); IntelX `:8005/health` **503** in 3.30s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (identical to run 2, including the 3.30s).

## Dispatch records BEFORE (server 3, ~09:05 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 9, completed 7, failed 2;
by_agent Memora 4, IntelX 1, Inference 1, intelx 2, inference 1. (Identical to run 2's AFTER state — no dispatch activity between the runs.)

## Request 1 — 09:05:50 IST (completed ~09:06:21 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1+2, for comparability)

- HTTP 200, total 30.65s, curl_exit=0 (run 2: 33.29s).
- Reply: identical to runs 1+2 — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686" — answered NEITHER half again (no VyralX recall, no news).
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 2, memory_service_error null; latency persist_begin_ms 2015.6, dispatch_ms 27192.7, persist_finalize_ms 1409.6, total_ms 30617.9.
- FRIDAY journal (PID 388163): "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" THREE times (03:36:00, :13, :19 UTC — same count as run 2).
- Dispatch report AFTER: UNCHANGED — total 9, completed 7, failed 2. No new dispatch record.

## Request 2 — 09:06:45 IST (completed ~09:07:15 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1+2)

- HTTP 200, total 30.27s, curl_exit=0 (run 2: 33.18s).
- Reply: identical to runs 1+2 — "IntelX could not complete that research: sourced_findings_unverified. That is the real outcome — no highlights were fabricated."
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 26.34, task_state FAILED; latency persist_begin_ms 2410.7, dispatch_ms 26416.2, persist_finalize_ms 1423.3, total_ms 30250.2.
- Dispatch report AFTER: total 10 (was 9), failed 3 (was 2); by_agent adds `"intelx": 3` (was 2). The IntelX hop FIRED and FAILED, as in runs 1+2.
- IntelX journal (PID 230895, 03:36:54–03:37:01 UTC): `POST https://api.tavily.com/search` 200; `GET https://news.google.com/rss/search?q=...` 200; then IP-literal fetches — `GET https://142.251.150.4/robots.txt` 200, `GET https://142.251.150.4/watch?v=HznOGp5WIvw` 200, `GET https://142.251.150.4/watch?v=mpVDp7x8Tt4` 200, `GET https://142.250.195.238/robots.txt` 200; 03:37:01 "live research persisted run_id=lr_d99ac2f24cad480fac656739 status=DEGRADED write_ms=2473.8".
- The fetched "articles" this run are YouTube watch pages retrieved via Google IP literals with no Host header — such a fetch cannot return quotable article passages, which explains 0 cited findings despite all-200 retrieval. The fetch layer (Host header / SNI, or resolving hostnames instead of IP literals) is the fix to test.
- FRIDAY journal 03:37:34 UTC (this request's window): WARNING "Memora remote interaction write error: TimeoutError; recording locally." — the write/persist path to remote Memora times out too, not only recall. Run 2 reported no write error.

## Request 3 — 09:07:35 IST (completed ~09:07:40 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as run 2)

- HTTP 200, total 4.85s, curl_exit=0 (run 2: 5.31s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_c29a8b4bf5bd`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1799.1, dispatch_ms 1608.1, persist_finalize_ms 1419.3, total_ms 4826.6; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T03:37:37.467100+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208, latency_ms 402; task_result response "Groq's 8-core 2.5 TFLOP GPU delivers ~5 ms", confidence 0.55.
- Dispatch report AFTER: total 11 (was 10), completed 8 (was 7); by_agent adds `"inference": 2` (was 1).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~5s.**

## Request 4 — 09:08:06 IST (completed ~09:08:35 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as run 2)

- HTTP 200, total 28.75s, curl_exit=0 (run 2: 27.51s).
- Reply: local-memory fallback again (masala chai + ZQ1794340686); metadata fast_path true, conversational true, memory_recall true, remembered_count 2; latency persist_begin_ms 1799.2, dispatch_ms 25529.3, persist_finalize_ms 1396.7, total_ms 28725.3.
- Dispatch report AFTER: UNCHANGED — total 11, completed 8, failed 3. No Inference, no IntelX dispatch.
- FRIDAY journal: 3× 5.0s join deadline (03:38:15, :27, :34 UTC).
- The memory wording wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (run 2, re-confirmed + 1 new)

- Live FRIDAY env (PID 388163): `MEMORA_URL=https://friday-universe.duckdns.org/memora`, `FRIDAY_MEMORA_REMOTE_ENABLED=true`, key configured. Remote recall is `GET {base_url}/v1/memories/search?q=...&limit=...&min_score=0` in a daemon thread joined with the 5.0s deadline (`memora_client.py`, recall_timeout default 15.0s).
- Route probes from FRIDAY-Server this run: `https://friday-universe.duckdns.org/memora/health` 200 in 0.78s (run 2: 0.81s); exact recall path unauthenticated `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 0.78s** (run 2: 0.96s) (`Missing agent credentials`). Auth gate is fast; the route and handler are fast.
- Memora S1 `:8002/health` 200 in 0.086s; service healthy.
- Conclusion (unchanged): the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. NEW: the remote write path times out as well (TimeoutError 03:37:34 UTC) — the slowness is on Memora's remote interaction generally, not recall alone. Pinning it needs Memora-side timing of an authenticated recall + write — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run).

## IntelX diagnosis (run 2, narrowed)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED `sourced_findings_unverified`.
- Search merge (TASK-REL-007, `intelx/connectors/search.py`): Tavily results are merged with Google News RSS article-level URLs; the journal shows both fired (Tavily 200, News RSS 200) and article fetches returned 200 — yet the pipeline still produced no verifiable cited findings.
- This run narrows it: the fetched documents were YouTube watch pages (`watch?v=HznOGp5WIvw`, `watch?v=mpVDp7x8Tt4`) retrieved via Google IP literals (`142.251.150.4`) with no Host header. A fetch of that shape cannot return quotable article passages — so the failure is at retrieval content, not at search: the fetcher resolves article hosts to IP literals and fetches without a Host header/SNI. The fix is in the fetch layer, not the gate.
- Persisted-run readback still not possible from the filesystem: neither `lr_a71a1c8a050b46548c5279cb` (run 2) nor `lr_d99ac2f24cad480fac656739` (run 3) exists as a file under `/opt/friday_universe/IntelX` (checked `IntelX/`, `intelx/.data/`, `data/`, plus a bounded repo-wide grep for the run-2 id — 0 hits). The record lives in the Oracle DB; readback via a DB query is owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + fetch + persist all executed).

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 388163) | answered, 30.65s, HTTP 200 | answered, 30.27s, HTTP 200 | answered, 4.85s, HTTP 200 | answered, 28.75s, HTTP 200 |
| Inference (service PID 183326, `:8001` 200) | no dispatch record | no dispatch record | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 4.85s, task_c29a8b4bf5bd** | no dispatch record |
| Memora (remote recall) | 3× 5.0s join timeout → local fallback | not exercised for recall; write TimeoutError 03:37:34 UTC | not exercised (receipt says routed_through_memora true) | 3× 5.0s join timeout → local fallback |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED `sourced_findings_unverified`, 0 sources; run lr_d99ac2f24cad480fac656739 DEGRADED | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | honest failure reply, nothing fabricated | terse completion reply | reply from local memory only |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from runs 1+2.
- `intelx-soak-runner.service` FAILED on IntelX-Server (TASK-INT-032) — pre-existing.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the task record holds a fragment ("Groq's 8-core 2.5 TFLOP GPU delivers ~5 ms", confidence 0.55), not a comparison.
- FRIDAY checkout on FRIDAY-Server not re-checked this run (runs 1+2: `2c69befd`, behind main).
- Memora S1 PID changed 1330907 → 1722619 since run 2 — restart between runs, not diagnosed further; service healthy.
- Bridge did not flap this run (9/9 `run_shell` calls parsed first try).

## What is owed next (coordinator decision)

- Memora authenticated-recall + write latency: Memora-side timing of `GET /v1/memories/search` (authenticated) and of the remote write to find which stage exceeds 5s; or raise the join deadline — a config decision, not a code fix here.
- IntelX cited-findings failure: the fix is in the fetch layer (Host header / SNI, or resolve hostnames instead of IP literals) — a code fix, now evidenced by the YouTube-watch-page fetches; plus DB readback of persisted run `lr_d99ac2f24cad480fac656739` to confirm the finding set is empty at the source.
- Single-request multi-hop: the current router dispatches at most one specialist per `/api/chat` request (fast-path memory questions never leave FRIDAY). A true E2E flow needs either a multi-dispatch orchestration path or a request shape that chains hops — a design decision, not a probe gap.
- Board flip for P22-392 rides the coordinator board (#46, BLOCKED; flips ride WATCH535): this PR carries the evidence file only, no board hunk.

— Muse 17, 2026-12-03 ~09:12 IST
