# TASK-P22-397 — Integration E2E timed run 4 — EVIDENCE

- Task: Integration: FRIDAY to Inference to Memora/IntelX end-to-end timed run 4
- Assignment: WATCH537 §2 (hub #3204 comment 7368173387); board #48 PR #3309 flip (board CLAIMED/muse_14 on live main d1cb465e)
- Claim: hub #3204 comment 7368998202 (2026-12-03 ~11:10 IST)
- Branch: `muse14/task-p22-397` @ main `d1cb465e`
- Run time: 2026-12-03 ~11:12–11:17 IST (05:42–05:47 UTC). All numbers first-hand (bridge `run_shell`; loopback from FRIDAY-Server, IntelX-Server, Server 1).
- Acceptance: "A real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop."
- Sequel of run 3 P22-392 (M17, PR #3299 MERGED — E2E NOT PROVEN; Memora 5.0s timeout + IntelX failure + missing Inference hop in run 1, Inference gap closed in run 2, confirmed run 3).

## VERDICT: E2E STILL NOT PROVEN — Inference gap stays closed, Memora gap open with changed retry behaviour, IntelX gap open with a new failure code and ~3x duration

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Four real requests were run (same messages as runs 1–3, for comparability):

- **Inference gap — STAYS CLOSED.** Request 3 named Inference explicitly and the hop FIRED and COMPLETED in 4.59s with a receipt (groq/openai/gpt-oss-20b, task `task_e32c21b15b39`, dispatch `inference: 4`).
- **Memora gap — NOT closed, retry behaviour changed.** Request 1 hit the 5.0s join deadline ONCE (runs 1–3: 3x each) and answered from the local store; request 4 hit it ZERO times in its window yet still answered from the local store. The remote recall still never returns usable memory.
- **IntelX gap — NOT closed, failure code changed.** Request 2 dispatched IntelX and failed with a NEW code, `synthesis_failed_cited_findings` (runs 1–3: `sourced_findings_unverified`), 0 sources — and took 102.65s (run 3: 30.27s). The synthesis step now runs (an Inference chat-completions call is in the IntelX journal) but still yields no cited findings; the IP-literal fetch pattern persists, this run with 403s.
- **Mechanism (request 4, re-confirmed):** a combined multi-agent request falls back to the fast-path local-memory reply — FRIDAY's `/api/chat` routes each request to at most ONE specialist by intent keyword, and memory-worded questions take the fast path. A single-request multi-hop flow does not exist in the current routing.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live in one request.

## Server map (run 4, ~11:11–11:12 IST)

- Server 1 = Oracle Server 1 (`friday-universe-vnic`): `Memora.service` active/running MainPID 1775404 NRestarts 0 (run 3: 1722619 — the service restarted between runs AGAIN; healthy now); `:8002/health` 200 in 0.081s (run 3: 0.086s).
- Server 2 = Oracle Server 2 (`friday-universe-vnic-2`, 10.0.0.120): bridge host; `run_shell` worked throughout with NO flapping this run — all calls returned parsed results first try.
- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active/running MainPID 388163 NRestarts 0 (same PID as runs 1–3 — no restart since); `FRIDAY-Voice.service` active/running; `Inference.service` active/running MainPID 183326 NRestarts 0 (same PID as runs 1–3); `:10000/health` 200 in 1.11s; Inference `:8001/` 200 in 0.0031s; checkout `2c69befd` (stale, same as runs 1–3).
- Server 6 = IntelX-Server (`ip-172-26-4-138`): `IntelX.service` active/running MainPID 230895 NRestarts 0 (same as runs 2+3); `Futuris.service` active/running; `intelx-soak-runner.service` INACTIVE (run 3: FAILED — state changed, still not running; TASK-INT-032); IntelX `:8005/health` **503** in 3.31s — status `degraded`, database connected, research capability `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY` (identical to runs 2+3, including the 3.31s).

## Dispatch records BEFORE (server 3, ~11:12 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 13, completed 9, failed 4;
by_agent Memora 4, IntelX 1, Inference 1, intelx 4, inference 3. (Run 3's AFTER was total 11, completed 8, failed 3 — +2 total, +1 completed, +1 failed between runs; unattributed activity, plausibly M17's P22-84 run 9 ~11:00 IST.)

## Request 1 — 11:12:10 IST (completed ~11:12:36 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (same as runs 1–3, for comparability)

- HTTP 200, total 25.59s, (run 3: 30.65s).
- Reply: identical to runs 1–3 — "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686" — answered NEITHER half again (no VyralX recall, no news).
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 2, memory_service_error null; latency persist_begin_ms 1786.3, dispatch_ms 22336.1, persist_finalize_ms 1407.3, total_ms 25529.7.
- FRIDAY journal (PID 388163): "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" ONCE (05:42:39 UTC). Runs 1–3 logged this THREE times per memory request; run 4 logs it once for request 1 and zero times for request 4 (see below).
- Dispatch report AFTER: UNCHANGED — total 13, completed 9, failed 4. No new dispatch record.

## Request 2 — ~11:13:14 IST (completed ~11:14:57 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (same as runs 1–3)

- HTTP 200, total 102.65s, (run 3: 30.27s — ~3.4x longer).
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." — NEW failure code (runs 1–3: `sourced_findings_unverified`).
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 99.36, task_state FAILED; latency persist_begin_ms 1780.4, dispatch_ms 99416.1, persist_finalize_ms 1399.3, total_ms 102595.8.
- Dispatch report AFTER: total 14 (was 13), failed 5 (was 4); by_agent adds `"intelx": 5` (was 4). The IntelX hop FIRED and FAILED, as in runs 1–3.
- IntelX journal (PID 230895, 05:43:22–05:43:38 UTC): `POST https://api.tavily.com/search` 200; `GET https://news.google.com/rss/search?q=...` 200; then IP-literal fetches — `GET https://3.86.37.148/robots.txt` 200, `GET https://3.86.37.148/artificialintelligencetools/aitools` 200, `GET https://104.18.43.50/robots.txt` 200, `GET https://104.18.43.50/crs-product/LSB10922` 403, `GET https://3.86.37.148/AI/what-AI-gets-wrong` 200, `GET https://13.249.74.14/topics/super-intelligence` 200, `GET https://104.16.243.55/ai-tools` 301 → `/ai-tools/` 200, `GET https://162.159.134.42/robots.txt` 403, `GET https://162.159.134.42/stories/ai-generated-content-threat-accountability-investigative-journalism` 403, `GET https://157.240.8.35/robots.txt` 200, `GET https://[2001:4860:4802:32::15]/products-and-platforms/products/education/ai-learning-era-updates-2026` 308 → `/` 200; then `POST https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 at 05:43:35; 05:43:38 "live research persisted run_id=lr_00a8d2ed7121428384f956e0 status=DEGRADED write_ms=2838.6".
- The fetched "articles" this run are again retrieved via IP literals (now including an IPv6 literal) with no Host header, and two of them 403 — such fetches cannot return quotable article passages, which explains 0 cited findings despite mostly-200 retrieval. The IP-literal/Host-header fix hypothesis from run 3 stands.
- NEW vs run 3: the synthesis step demonstrably ran — the IntelX journal shows a successful Inference chat-completions call at 05:43:35, and the failure code moved from the source-gate (`sourced_findings_unverified`) to the synthesis stage (`synthesis_failed_cited_findings`). The pipeline now fails one stage later, still with zero cited findings. The extra ~70s vs run 3 is consistent with the synthesis attempt + wait (IntelX-side activity ended 05:43:38; the FRIDAY-side request did not return until ~05:44:57).
- No Memora write TimeoutError in the FRIDAY journal this run (run 3 logged one at 03:37:34 UTC during its request 2).

## Request 3 — ~11:15:53 IST (completed ~11:15:58 IST) — INFERENCE HOP FIRES AGAIN

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to reason step by step: compare Groq and Gemini for fast chat replies and explain which is better and why."}` (same as runs 2+3)

- HTTP 200, total 4.59s, (run 3: 4.85s).
- Reply: "INFERENCE finished that. Execution completed via groq/openai/gpt-oss-20b" (terse — the comparison content itself is not in the chat reply; the task record holds the result).
- metadata: autonomous true, agent "inference", agent_name "INFERENCE", success true, endpoint_response_received true, task_completion_verified true, task_state COMPLETED, task_id `task_e32c21b15b39`, http_status 200, contract_used `/v1/task/execute`, routed_through_inference false, routed_through_memora true; latency persist_begin_ms 1774.5, dispatch_ms 1367.1, persist_finalize_ms 1398.5, total_ms 4540.1; receipt: requested_action `execute`, target `inference`, AUTHORIZED, execution_timestamp 2026-12-03T05:45:55.899620+00:00, result model_used `openai/gpt-oss-20b`, provider_used `groq`, verification_evidence source `inference.v1.task.execute`, token_usage prompt 148 / completion 60 / total 208, latency_ms 406; task_result response "Groq's 4-bit tensor cores deliver sub-millisecond inference for short prompts, making it ideal for ultra-fast chat; Gemini's larger models offer higher accuracy and multim…", confidence 0.55.
- Dispatch report AFTER: total 15 (was 14), completed 10 (was 9); by_agent adds `"inference": 4` (was 3).
- **The Inference gap stays closed: naming the agent in the message routes the request to it via the dispatch bus, and the hop completes with a receipt in ~5s.** Token usage identical to run 3 (148/60/208); the task-result wording regenerated ("4-bit tensor cores…" vs run 3's "8-core 2.5 TFLOP GPU delivers ~5 ms").

## Request 4 — ~11:16:10 IST (completed ~11:16:33 IST) — combined multi-agent request

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Ask Inference to compare Groq and Gemini for fast chat replies, using what you remember about my VyralX video work and the latest IntelX research on AI video generation tools."}` (same as runs 2+3)

- HTTP 200, total 23.05s, (run 3: 28.75s).
- Reply: local-memory fallback again (masala chai + ZQ1794340686); metadata fast_path true, conversational true, memory_recall true, remembered_count 2; latency persist_begin_ms 1776.3, dispatch_ms 19828.7, persist_finalize_ms 1397.3, total_ms 23002.2.
- Dispatch report AFTER: UNCHANGED — total 15, completed 10, failed 5. No Inference, no IntelX dispatch.
- FRIDAY journal: ZERO 5.0s join-deadline lines in request 4's window (05:46:08–05:46:35 UTC), and exactly ONE deadline line in the whole run window (05:42–05:47 UTC, request 1 only). The memory wording still wins the routing: the request is classified as a memory question and answered from the local store. One request does not fan out to multiple specialists.

## Memora diagnosis (run 3, re-confirmed + 2 changes)

- Live FRIDAY env (PID 388163): `MEMORA_URL=https://friday-universe.duckdns.org/memora`, `FRIDAY_MEMORA_REMOTE_ENABLED=true`, key configured. Remote recall is `GET {base_url}/v1/memories/search?q=...&limit=...&min_score=0` in a daemon thread joined with the 5.0s deadline (`memora_client.py`, recall_timeout default 15.0s).
- Route probes from FRIDAY-Server this run: `https://friday-universe.duckdns.org/memora/health` 200 in 0.83s (run 3: 0.78s); exact recall path unauthenticated `GET .../memora/v1/memories/search?q=test&limit=5&min_score=0` → **401 in 0.83s** (run 3: 0.78s) (`Missing agent credentials`). Auth gate is fast; the route and handler are fast.
- Memora S1 `:8002/health` 200 in 0.081s; service healthy (but PID 1775404 — third PID in three runs: 1330907 → 1722619 → 1775404; the service keeps restarting between runs, not diagnosed further).
- CHANGE 1: the 5.0s join-deadline journal line fired 1x (request 1) and 0x (request 4) this run, vs 3x per memory request in runs 1–3. The remote recall still never returns usable memory, but the retry count changed — whether by a code/config change or by the recall not being attempted on request 4 is NOT established from this evidence; the mechanism is owed, not guessed here.
- CHANGE 2: no remote-write TimeoutError this run (run 3 had one during request 2).
- Conclusion (unchanged): the >5s is inside the authenticated recall execution on Memora's side (semantic/vector search or the embedding call for the query), not transport, not the route, not the Memora service being down. Pinning it needs Memora-side timing of an authenticated recall + write — owed to a Memora-side probe (not attempted here: no key material is ever extracted or reused by this run).

## IntelX diagnosis (run 3, narrowed + 1 stage further)

- Gate code: `IntelX/intelx/api/live_research_task.py::run_live_research` — `evidence_ok` requires pipeline `status == SUCCESS` AND a non-empty public source list AND every finding carrying citations whose `source_url` is in the source set. Anything else returns DEGRADED `sourced_findings_unverified`.
- Search merge (TASK-REL-007, `intelx/connectors/search.py`): Tavily results are merged with Google News RSS article-level URLs; the journal shows both fired (Tavily 200, News RSS 200) and article fetches returned mostly 200 — yet the pipeline still produced no verifiable cited findings.
- This run narrows it one stage further: the synthesis step RAN (Inference `/v1/chat/completions` 200 at 05:43:35 UTC) and the failure code moved to `synthesis_failed_cited_findings` — the pipeline now reaches synthesis and fails there, still with zero cited findings. The fetched documents were again IP-literal retrievals (including an IPv6 literal, two 403s) that cannot yield quotable passages. The fix remains in the fetch layer (Host header / SNI, or resolve hostnames instead of IP literals) — a code fix.
- Persisted-run readback still not possible from the filesystem: `lr_00a8d2ed7121428384f956e0` (this run) exists nowhere under `/opt/friday_universe/IntelX` (checked the tree + a bounded grep — 0 hits). The record lives in the Oracle DB; readback via a DB query is owed, not attempted here.
- IntelX `:8005/health` 503 `degraded` is the capability-report shape (research `unknown / NO_LIVE_PROBE`, model_provider `unknown / CONFIG_ONLY`, database connected) — a health-endpoint verdict, not a crash; the service demonstrably runs research end-to-end (search + fetch + synthesis + persist all executed).

## Per-hop evidence summary

| Hop | Request 1 | Request 2 | Request 3 | Request 4 |
| --- | --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 388163) | answered, 25.59s, HTTP 200 | answered, 102.65s, HTTP 200 | answered, 4.59s, HTTP 200 | answered, 23.05s, HTTP 200 |
| Inference (service PID 183326, `:8001` 200) | no dispatch record | synthesis call observed in IntelX journal (chat/completions 200) | **FIRED, COMPLETED, receipt, groq/gpt-oss-20b, 4.59s, task_e32c21b15b39** | no dispatch record |
| Memora (remote recall) | 1x 5.0s join timeout → local fallback | not exercised for recall; no write error this run | not exercised (receipt says routed_through_memora true) | 0x 5.0s join timeout → local fallback anyway |
| IntelX (server 6, service active, `:8005/health` 503 degraded) | not dispatched | dispatched, FAILED `synthesis_failed_cited_findings` (NEW), 0 sources; run lr_00a8d2ed7121428384f956e0 DEGRADED | not dispatched | not dispatched |
| Return to FRIDAY | reply from local memory only | honest failure reply, nothing fabricated | terse completion reply | reply from local memory only |

## Observations (not diagnosed here)

- Dispatch `by_agent` keys mix `"IntelX"`/`"intelx"` and `"Inference"`/`"inference"` — bookkeeping inconsistency, carried from runs 1–3.
- `intelx-soak-runner.service` INACTIVE on IntelX-Server (run 3: FAILED; TASK-INT-032) — pre-existing.
- Request 3's receipt says `routed_through_inference: false` while the task demonstrably executed on Inference — receipt field semantics unclear.
- Request 3's reply carries no reasoning content — the task record holds a fragment ("Groq's 4-bit tensor cores deliver sub-millisecond inference…", confidence 0.55), not a comparison.
- FRIDAY checkout on FRIDAY-Server `2c69befd`, behind main (same as runs 1–3).
- Memora S1 PID changed 1722619 → 1775404 since run 3 — third PID in three runs; restart between runs, not diagnosed further; service healthy.
- Bridge did not flap this run (all `run_shell` calls parsed first try).
- Dispatch totals moved between runs (BEFORE 13/9/4 vs run 3 AFTER 11/8/3) — unattributed activity between the runs, plausibly M17's P22-84 run 9 ~11:00 IST.

## What is owed next (coordinator decision)

- Memora authenticated-recall + write latency: Memora-side timing of `GET /v1/memories/search` (authenticated) and of the remote write to find which stage exceeds 5s; plus the mechanism behind the 3x → 1x/0x deadline-line change (code/config change, or recall no longer attempted on some requests) — or raise the join deadline, a config decision, not a code fix here.
- IntelX cited-findings failure: the fix is in the fetch layer (Host header / SNI, or resolve hostnames instead of IP literals) — a code fix, now evidenced across four runs; plus DB readback of persisted run `lr_00a8d2ed7121428384f956e0` to confirm the finding set is empty at the source.
- Single-request multi-hop: the current router dispatches at most one specialist per `/api/chat` request (fast-path memory questions never leave FRIDAY). A true E2E flow needs either a multi-dispatch orchestration path or a request shape that chains hops — a design decision, not a probe gap.
- Board flip for P22-397 rides the coordinator board (run 5 P22-410 is M4's head, BE 10:55 §2): this PR carries the evidence file only, no board hunk.

— Muse 14, 2026-12-03 ~11:20 IST
