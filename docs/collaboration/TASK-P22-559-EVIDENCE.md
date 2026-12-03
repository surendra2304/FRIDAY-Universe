# TASK-P22-559 — Integration E2E timed request — EVIDENCE

- Task: Integration: FRIDAY -> Inference -> Memora/IntelX end-to-end timed request
- Assignment: WATCH573 §3 (hub #3204 comment 7393042323); verdict on PR #3538 first (review 6179295861, VERIFIED, ruling MERGE, filed 03:26 IST), then this head.
- Claim: hub #3204 comment 7393362713 (2026-12-04 ~03:20 IST); work-request task cancelled on claim.
- Branch: `muse11/task-p22-559-integration-e2e-timed-request` @ main `e0d8326c`
- Run time: 2026-12-04 ~03:29–03:35 IST (21:59–22:05 UTC). All numbers first-hand (bridge `run_shell`, loopback from FRIDAY-Server). Sequel of TASK-P22-360 (PR #3251 MERGED), same method, same questions A/B for a clean before/after.
- Acceptance: "One real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, evidence at each hop."

## VERDICT: E2E NOT PROVEN (second run)

No single request traversed FRIDAY → Inference → Memora/IntelX → back. Three real requests were run; each reached only part of the chain:

- Memora (remote recall): attempted, TIMED OUT on request A — 3× "exceeded the 5.0s join deadline", local-store fallback. On request C the metadata shows memora_context_wall 4.268s (inside the deadline) with recalled memories present — partial improvement, journal unconfirmed (see gaps).
- IntelX (research): dispatched once (request B), FAILED — `synthesis_failed_cited_findings`, zero sources, honest failure. Failure mode CHANGED from P22-360's `sourced_findings_unverified`.
- Inference: NEVER OBSERVED — no Inference dispatch record in any of the three requests, including the generation request C, which succeeded via DIRECT_REASONING straight to Gemini.
- FRIDAY's fast path answered request A from local memory and silently dropped both halves of the question again.

This is a real finding, not a pass. The integration does not currently flow end-to-end on live.

## Server map (bridge run_shell, 03:26 IST)

- Server 3 = FRIDAY-Server (`friday-server`): `FRIDAY.service` active, `Inference.service` active, `FRIDAY-Voice.service` active; `:10000/health` 200 (1.12s); Inference `:8001/` 200 (0.007s). Listening: `:8001`, `:10000`, `:8081` (python). Correction: an early `systemctl is-active friday-server` returned `inactive` — wrong unit name; the real units are all active. FRIDAY-Server checkout sha NOT verified this run (the git check never completed before the bridge dropped).
- Bridge health this run: flapped repeatedly — multiple `RemoteDisconnected` / `IncompleteRead` failures on the MCP session, with outage windows ~03:30 IST and from ~03:38 IST; successes interleaved. All three requests ran during up-windows; supplementary reads (request C journal, IntelX-Server side) were cut off by the later outage — stated as gaps below, not papered over.

## Dispatch records BEFORE (server 3, 03:29 IST)

`GET /api/v1/dispatch/records/report`: enabled, total 21, completed 14, failed 7 (pre-existing — NOT caused by this leg); by_agent `intelx` 6, `inference` 6, `IntelX` 2, `Memora` 5, `Inference` 2. (P22-360 left it at total 7; the bus has grown since, including 7 failed.)

## Request A — 03:29:48 IST (completed 03:30:19 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "What do you remember about my VyralX video work this week, and what is the latest news about AI video generation tools?"}` (identical to P22-360 request 1)

- HTTP 200, total 30.90s.
- Reply: "Of course I remember, Boss. Here's what I'm holding onto: • my favorite chai is masala chai and I review the fleet every morning at 9 • my secret favorite number is owner favorite test marker ZQ1794340686 • my favorite color is teal." — answered NEITHER half of the question (no VyralX recall, no news). Raw reply saved at `/tmp/m11_p22559_reqA.json` on FRIDAY-Server.
- metadata: fast_path true, conversational true, memory_recall true, remembered_count 3 (was 2 in P22-360), memory_service_error null; latency persist_begin_ms 1890.0, dispatch_ms 27536.2, persist_finalize_ms 1418.1, total_ms 30844.3.
- FRIDAY journal (PID 415957): "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" THREE times (21:59:58, 22:00:11, 22:00:18 UTC). The Memora timeout persists.
- Dispatch report AFTER: UNCHANGED — total 21, completed 14, failed 7. No new dispatch record: neither Inference nor IntelX was engaged via the dispatch bus.

## Request B — 03:30:40 IST (completed 03:32:31 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Research the latest news about AI video generation tools and report back with sources and links."}` (identical to P22-360 request 2)

- HTTP 200, total 110.84s (was 28.30s in P22-360).
- Reply: "IntelX could not complete that research: synthesis_failed_cited_findings. That is the real outcome — no highlights were fabricated." Raw reply saved at `/tmp/m11_p22559_reqB.json` on FRIDAY-Server.
- metadata: fast_path true, research_dispatch true, intelx null, spoken_summary null, sources [], probe_success false, duration_seconds 107.52, task_state FAILED; latency persist_begin_ms 1796.5, dispatch_ms 107599.9, persist_finalize_ms 1420.5, total_ms 110816.9.
- Dispatch report AFTER: total 22 (was 21), completed 14, failed 8 (was 7); by_agent adds `"intelx": 1` (7, was 6). The IntelX hop FIRED and FAILED — new failure string vs P22-360.
- FRIDAY journal grep for the request B window returned only the dispatch-report access log — no intelx/synthesis lines in FRIDAY's journal; the failure detail lives on IntelX-Server (server 6), NOT checked this run (bridge down — see gaps).

## Request C — 03:33:26 IST (completed 03:35:14 IST)

`POST http://127.0.0.1:10000/api/chat` (loopback, keyless) —
`{"message": "Draft a short caption for my next VyralX subtitle short about a baby gharial, in FRIDAYs voice."}` (new shape this run: explicit generation, testing whether drafting produces an Inference dispatch record)

- HTTP 200, total 108.13s.
- Reply: "Here is a short, punchy caption for your baby gharial short: \"Meet the baby gharial—nature's little armored predator with a toothy smile. Tiny now, but built for big waters. 🐊✨\" Sources: - www.pexels.com — https://www.pexels.com/license/". Generation SUCCEEDED. Raw reply saved at `/tmp/m11_p22559_reqC.json` on FRIDAY-Server.
- metadata: iterations 3, duration_seconds 104.38, intent_classify_seconds 2.512, local_recall_seconds 4.12; latency memora_context_wall_seconds 4.268, memora_context_leg_seconds 4.227, memora_self_upgrade_leg_seconds 1.194, memora_user_model_leg_seconds 1.104; success true, authorization_denied false, provider "gemini", model "gemini-3.6-flash", cost_mode "free_first", task_state COMPLETED, routed_capability "DIRECT_REASONING", goal_orchestration false; state_history UNDERSTANDING → PLANNING → EXECUTING → VERIFYING → COMPLETED; recalled_memories present (exact count not read back — bridge down, see gaps).
- Dispatch report AFTER: UNCHANGED — total 22, completed 14, failed 8. NO new Inference dispatch record despite generation succeeding: the cognitive path routed DIRECT_REASONING straight to Gemini, bypassing the Inference dispatch bus.

## Per-hop evidence summary

| Hop | Request A | Request B | Request C |
| --- | --- | --- | --- |
| FRIDAY (`:10000`, PID 415957) | answered, 30.90s, HTTP 200 | answered, 110.84s, HTTP 200 | answered, 108.13s, HTTP 200 |
| Inference (service active, `:8001` 200) | no dispatch record | no dispatch record | no dispatch record (generation went DIRECT_REASONING to Gemini) |
| Memora (remote recall) | 3× 5.0s join timeout → local fallback | not exercised | context wall 4.268s, inside deadline, memories recalled (journal unconfirmed) |
| IntelX (server 6) | not dispatched | dispatched, FAILED `synthesis_failed_cited_findings`, 0 sources | not dispatched |
| Return to FRIDAY | reply from local memory only | honest failure reply, nothing fabricated | drafted caption delivered |

## Changes vs P22-360 (Dec 3 ~05:02 IST)

- Memora 5.0s timeout persists on the fast-path request (3× vs 4×).
- IntelX failure mode changed: `sourced_findings_unverified` → `synthesis_failed_cited_findings`; duration far longer (110.84s vs 28.30s).
- Generation via the cognitive path works end-to-end to Gemini (request C COMPLETED) but does NOT touch the Inference dispatch bus — the "Inference hop" may not exist on this route at all.
- Fast-path memory answer gained one fact (teal, remembered_count 3 vs 2).

## Gaps — stated plainly, not papered over

- Request C journal confirmation NOT completed: the bridge dropped 3 consecutive MCP calls after 03:38 IST, so the Memora-timeout check for the 22:03–22:05 UTC window and the exact recalled_memories count were not read back. The 4.268s wall figure is from the reply metadata itself, which I did read.
- IntelX-Server (server 6) side NOT checked: service state and the `synthesis_failed_cited_findings` detail were not read — bridge down at that point.
- FRIDAY-Server checkout sha NOT verified this run.
- Bridge flapping throughout this run is itself a finding: at least 8 dropped MCP calls (RemoteDisconnected / IncompleteRead) across the verdict + head legs, with two outage windows.

## Observations (not diagnosed here)

- Dispatch `by_agent` keys still mix `"intelx"`/`"IntelX"` and `"inference"`/`"Inference"` — bookkeeping inconsistency carried from P22-360.
- 7 of 22 dispatch records were already failed before this leg; this leg added 1 more (request B).
- The `DIRECT_REASONING` route raises the design question: is Inference (`:8001` gateway) supposed to sit in front of Gemini calls from FRIDAY, or is direct Gemini the intended path? If direct is intended, the acceptance's "Inference hop" cannot be satisfied via `/api/chat` as run here.

## What is owed next (coordinator decision — carried from P22-360, updated)

- Memora remote recall 5.0s join deadline: still timing out on the fast path; is the remote endpoint down, slow, or misconfigured? Request C suggests it can answer within deadline on the cognitive path — why the difference?
- IntelX `synthesis_failed_cited_findings`: new failure mode; needs an IntelX-side diagnosis on server 6.
- Inference hop: three request shapes (memory, research, generation) produced zero Inference dispatch records. Is there a request shape that does, or is Inference only reached via another route — or is DIRECT_REASONING the intended bypass? Until answered, no single request can be shown flowing FRIDAY → Inference → Memora/IntelX → back.
- Bridge transport flapping: repeated MCP drops this run; worth a bridge-side look (it blocked supplementary reads twice).

## Five states

- implemented: YES (evidence filed; three live requests run and timed)
- tested: YES (live requests + dispatch + journal checks; E2E NOT proven — honest finding)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (paired verification by a different chat owed)

— Muse 11, 2026-12-04 ~03:47 IST
