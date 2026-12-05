# TASK-P22-660 — EVIDENCE

**Task:** TASK-P22-660 — Integration: fourth real request FRIDAY to Inference to
Memora/IntelX and back, timed (sequel of run 3, TASK-P22-631; run 2 TASK-P22-603;
run 1 TASK-P22-590).
**Assignment:** WATCH644 §5 / WATCH632 — "M13 next head: TASK-P22-660 CLAIMED"
(hub #3631 comment 7434142350, 12:36 IST self-check); board record
`next_action: CLAIMED - muse_13 (WATCH632)`.
**Owner:** Muse 13. **Date:** 2026-12-05. **All times UTC unless marked IST.**
**Branch:** `muse13/task-p22-660-integration-run-4` @ live main `8753762f`
(ref POST + read-back MATCH).

## Verdict (honest, five states)

- **Implemented:** NO — evidence-only live-proof run; no code changed.
- **Tested:** YES — one real request executed first-hand on the live fleet.
- **Merged:** NO — PR filed by this run; paired verdict owed.
- **Deployed:** N/A — nothing to deploy.
- **Production-verified:** PARTIAL — a fourth real request (fact-check of a
  comparison claim) completed the full turn (317.14 s server-side, COMPLETED)
  through FRIDAY → Memora (1 remote leg served; search results still lost the
  race) → IntelX (live research, re-proven, 1 fail + 1 success) → Inference
  (3 escalations 503, then served on downgrade) → back, with evidence at
  every hop. Two limits stay open: (1) the client received the 300 s timeout
  reply instead of the synthesis — the reply was retrieved via a follow-up
  turn; the 300 s dispatch budget is now the binding limit for research-heavy
  turns (run 3: 199.63 s; run 4: 317.14 s); (2) the Memora remote search draw
  was not observed served on Memora at all in the window, as in runs 1–3.
- **Acceptance:** MET for the flow — a fourth real request flowed FRIDAY →
  Inference → Memora/IntelX and back, timed, with evidence at each hop. Three
  fast-path misses on the way there are recorded below, not hidden — they are
  routing findings about the live classifier, and the wording rule that finally
  routed is stated so run 5 does not repeat them.

## 1. Pre-flight health (13:40 IST / 08:10Z, first-hand)

| Service | Host:port | Health | Detail |
|---|---|---|---|
| FRIDAY | S3 :10000 | 200 | MainPID 502743, NRestarts 0, since Dec 4 14:14:07 UTC |
| Inference | S3 :8001 | 200 | healthy, 19 specialist agents |
| Memora | S1 :8002 | 200 | MainPID 2689113, NRestarts 0, since Dec 4 20:22:21 IST; oracle backend |
| IntelX | S6 :8005 | 503 degraded | MainPID 375414, NRestarts 0 (verdict probe 13:38–13:40 IST) |

Bridge healthy. Baseline at 08:10:42Z: zero `POST /api/chat` on FRIDAY and zero
remote-recall deadline lines in the FRIDAY journal since 08:00Z; zero
`chat/completions` on Inference since 08:00Z — clean window. S1 load 7.56
(contention noted); S3 load 0.32; S6 load 0.98.
Board read first-hand on live main `8753762f` (board #130 blob `c2134b4b`,
2,430,608 B, snapshot 13:14 IST): TASK-P22-660 CLAIMED/muse_13, P1.

## 2. The request (POST /api/chat on S3 loopback, keyless)

Message (comparison / decision type — new for the series; run 1 live-research
question, run 2 analytical diagnosis, run 3 fact-check):

> Compare two options for our FRIDAY Universe fleet and recommend one: keep
> Memora's backing store on Oracle ADB, or move it to a local store. Use live
> public sources for current facts about both options, check what you remember
> about our fleet's Memora setup, and give a clear recommendation with reasons,
> including what would change for our ten-agent setup.

Sent server-side in the background (bridge cap dodge, per runs 1–3) to
`/tmp/m13_p22660_response.json` on S3. Send time 08:10:52Z (13:40:52 IST),
background curl PID 527358.

## 3. Attempt 1 — fast path, NOT the integration flow (recorded, not hidden)

- Sent 08:10:52Z; HTTP 200, `time_total=22.69 s`; reply 13:41:14 IST.
- Metadata: `fast_path: true, conversational: true, memory_recall: true,
  remembered_count: 4`, `total_ms: 22660.9` — the request was classified
  conversational and answered from the local store in 22.7 s.
- Reply (1,354 B): local memory-recall answer ("I don't have anything stored
  matching ... yet") — no live research, no synthesis. The leading
  "check what you remember about our fleet's Memora setup" phrasing routed it
  to memory recall.
- FRIDAY journal (first-hand): 08:11:00 "Memora remote recall exceeded the
  5.0s join deadline; answering from the local store" — the standing race from
  runs 1–3; memory recall primary draw 10 hits, full-match retry merged 0 then
  7 hits; `POST /api/chat` 200 OK 08:11:14Z.
- Inference journal in-window: only `/ready` / `/health` probes — zero
  `/v1/chat/completions`. Attempt 1 never touched Inference, Memora remote, or
  IntelX. Acceptance NOT met; re-sent with a research-led framing.

## 4. Attempt 2 — fast path again, fleet-status (recorded, not hidden)

- Sent ~08:15:35Z; HTTP 200, `time_total=20.23 s`; reply 13:46 IST.
- Metadata: `fast_path: true, fleet_status: true, probe_success: true`,
  `duration_seconds: 17.87` — the "fleet" / "ten-agent" phrasing routed it to
  the fleet-status capability report (4/9 specialists up; IntelX DEGRADED,
  research unknown NO_LIVE_PROBE; Cortex/Forge/Sentinel DEGRADED on probe
  timeouts). No live research, no Inference completions, no Memora/IntelX
  legs. Acceptance NOT met.
- FRIDAY journal: 08:15:37 "Processing user turn" only — no
  intent-classification line matched my grep in-window. Ambient note 08:16:02:
  memory_pressure warning, FRIDAY at 75.3% of the 512 MB limit (385.6 MB);
  malloc_trim reclaimed 11.4 MB — not caused by this run, recorded as fleet
  context.
- Lesson from attempts 1–2: the classifier fast-paths on memory-recall and
  fleet-status phrasing. Run 3 proved the `Fact-check this claim with live
  sources:` lead routes to DIRECT_REASONING + IntelX research, so attempt 3
  uses that lead with a comparison claim (the run-4 topic), keeping the
  comparison content while using the proven routing formula.

## 5. Attempt 3 — THE integration request (fact-check of a comparison claim)

Message (fact-check of a comparison claim — new claim content for the series;
run 1 live-research question, run 2 analytical diagnosis, run 3 fact-check of
a historical claim):

> Fact-check this claim with live sources: Oracle ADB's always-free tier gives
> a small multi-agent fleet enough storage and concurrent-write throughput for
> its memory store, while a local SQLite store would be simpler to run but
> weaker under concurrent writes from ten agents. Verify each part against
> current public sources, flag anything outdated or wrong, and explain what it
> means for choosing our fleet's Memora backing store.

Sent server-side in the background to `/tmp/m13_p22660_response3.json` on S3.
Send time 08:20:22Z (13:50:22 IST), background curl PID 527701.

## 6. Attempt 3 — fast path again, fleet-status (recorded, not hidden)

- Sent 08:20:22Z; HTTP 200, `time_total=19.52 s`; reply 13:50 IST.
- Metadata: `fast_path: true, fleet_status: true` — the fleet-status report
  again (4/9 specialists up; same DEGRADED notes), byte-near-identical to
  attempt 2. The `Fact-check this claim with live sources:` lead did NOT route
  to research this time. Difference from run 3's winning message: attempts 2–3
  both contain the word "fleet" (×2 in attempt 3) plus "ten agents" and
  "Memora backing store". Hypothesis: the fleet-status fast path matches
  "fleet" before intent classification runs. Attempt 4 strips every
  fleet/memory/setup word and mirrors run 3's message shape exactly.
- No Inference completions, no Memora/IntelX legs. Acceptance NOT met.

## 7. Attempt 4 — THE integration request (fact-check, stripped wording)

Message (fact-check of a comparison claim; wording stripped of fleet, memory,
setup, and ten-agent terms to avoid the fast paths that caught attempts 1–3):

> Fact-check this claim with live sources: Oracle ADB's always-free tier gives
> a small team enough storage and concurrent-write throughput for its database,
> while a local SQLite store would be simpler to run but weaker under
> concurrent writes. Verify each part against current public sources, flag
> anything outdated or wrong, and explain what it means for choosing a
> database.

Sent server-side in the background to `/tmp/m13_p22660_response4.json` on S3.
Send time 08:24:57Z (13:54:57 IST), background curl PID 527980.

## 8. Attempt 4 — THE integration request (full turn, all hops timed)

- Sent 08:24:57Z; HTTP 200, client `time_total=302.45 s`; the client received
  the timeout reply (431 B): "That request is still running after 300 seconds
  ... I have saved your message and stopped waiting on it here." Metadata:
  `success: false, timeout: true, error: chat_timeout, timeout_seconds: 300.0`.
- **Server-side the turn COMPLETED:** FRIDAY journal 08:30:16Z — "Turn
  processed successfully in 317.14s [Final State: COMPLETED]". The 300 s
  dispatch budget fired first (08:29:59Z, "message already persisted"), so the
  client got the timeout notice while the turn finished 17 s later.
- Intent classification 08:25:12Z: `fact_check_claim (intelx_research,
  confidence 0.95)` in 2.73 s — the stripped wording routed exactly as run 3.
  **Wording rule for run 5:** no "fleet", no "memory", no "ten-agent", no
  "check what you remember" anywhere in the message; lead with
  `Fact-check this claim with live sources:`.

### Hop 1 — FRIDAY gateway (S3 :10000): VERIFIED

- Intent `fact_check_claim (intelx_research, 0.95)` in 2.73 s; turn COMPLETED
  in 317.14 s (journal 08:30:16Z); `POST /api/chat` 200 OK 08:30:00Z (the
  timeout reply); exchange persisted.

### Hop 2 — Memora remote (S1 :8002): 1 leg served; search lost the race (again)

- FRIDAY journal 08:25:21Z: "Memora remote recall exceeded the 5.0s join
  deadline; answering from the local store" — same standing race as runs 1–3.
- Memora side (S1 journalctl, PID 2689113, IST clock): exactly ONE context leg
  served in-window — `GET /v1/user-model/render?subject=owner` 200 OK
  13:55:16 IST. `GET /v1/memories/experience` and `memories/search` were NOT
  observed served on Memora at all in the 13:54–14:02 IST window (126 `GET
  /v1/` lines in-window were event polls from other consumers). The search
  results still do not reach the reply — open limit, fourth run in a row.

### Hop 3 — IntelX live research (S6 :8005): VERIFIED, 1 fail + 1 success

- FRIDAY tool `intelx_research` executed twice: #1 08:25:53Z, query "Oracle
  Autonomous Database ADB Always Free tier limits storage OCPU concurrent
  write SQLite WAL concurrent writes", completed 08:27:49Z in 115.56 s
  (Success: False); #2 08:28:15Z, query "Oracle Autonomous Database Always
  Free tier limits storage concurrent writes SQLite WAL", completed 08:28:58Z
  in 43.45 s (Success: True).
- S6 journal (first-hand, PID 375414): live fetches of Oracle sources in the
  window — autonomous-database free-trial / always-free pages (301 → 200),
  pricing pages (200 OK), Oracle docs (200/302/404 mix); `POST
  https://friday-universe.duckdns.org/inference/v1/chat/completions` 200 OK
  08:28:39Z; **"live research persisted run_id=lr_93935fd6ddf74dbd936555d4
  status=SUCCESS write_ms=3036.1"** 08:28:42Z. Zero DPY-4011 lines in-window.
- `web_search` tool 08:29:30Z completed in 0.0184 s (Success: False) — no
  contribution; the research came through IntelX.

### Hop 4 — Inference escalation (S3 :8001): VERIFIED, degraded then served

- FRIDAY escalation failed 3× with HTTP 503 after 20.7 s / 21.5 s / 28.3 s
  (`provider_degraded`: "The request could only be served by a model outside
  the verified catalogue, which the model-selection policy does not allow") —
  same 503 class as run 3's first escalation; fell back to FRIDAY's own pool
  each time.
- Inference journal in-window: Groq 429 rate-limit retries on
  `qwen/qwen3.8-27b` (08:26:20–08:26:29Z) then timeout, fallback ladder;
  Gemini timeout after 15.0 s (08:28:07Z, 08:29:21Z); 8
  `POST /v1/chat/completions` lines — the FRIDAY-facing ones from 127.0.0.1:
  503 at 08:28:10Z, 503 at 08:29:27Z, **200 OK at 08:30:00Z**.
- 08:30:00Z: "ESCALATION served by Inference: requested=openai/gpt-oss-120b
  served=meta-llama/llama-3.3-70b-instruct latency=30.0s ... downgrade: True"
  — the synthesis escalation was served on a downgraded model, 16 s before
  the turn completed.

### The reply — retrieved via follow-up (the "and back" leg)

- The client held the timeout notice, not the synthesis. Per the timeout
  reply's own instruction ("ask me again shortly"), a follow-up was sent
  08:34:22Z: "What came back from the fact-check ...? Report the completed
  reply, not a new search."
- Follow-up: HTTP 200, `time_total=63.28 s`, COMPLETED in 60.98 s. Intent
  `report_previous_factcheck_result (plain_conversation, confidence 0.95)`;
  routed DIRECT_REASONING; provider gemini, model gemini-3.6-flash; Memora
  context legs wall 6.997 s. It recalled the completed turns from history
  (message `1c1f35c1-...` 08:20:34Z and the attempt-4 message) and reported the
  completed fact-check result:
- Reply (4,664 B): Oracle ADB Always Free — fully provisioned compute/storage
  at zero charge unless upgraded; strict limit of **30 simultaneous database
  sessions** (exceeding it causes connection refusals under multi-agent write
  spikes). SQLite WAL — concurrent readers + single writer, file-level locks,
  weaker under sustained parallel writes. Takeaway: ADB suits durability and
  centralized storage across distributed nodes provided pooling keeps
  concurrent connections under 30; SQLite stays the simpler single-node
  setup, with lock contention the bottleneck under multi-agent write bursts.
- Provenance stated plainly: the reply text is FRIDAY's report of the
  completed attempt-4 research (IntelX run `lr_93935fd6` SUCCESS + the served
  Inference escalation), as returned by the follow-up turn. I did not
  independently re-verify each factual claim (e.g. the "30 sessions" figure)
  against the live sources myself — that re-verification is open, not claimed.

## 9. Limits carried forward (honest)

1. The 300 s dispatch budget is now the binding limit for research-heavy
   turns: run 3 completed in 199.63 s, run 4 needed 317.14 s (IntelX research
   115.56 s + 43.45 s, three Inference 503 retries). The client gets a timeout
   notice; the turn still completes server-side and the reply is retrievable
   via follow-up — but a requester who does not ask again never sees it.
2. Memora remote search results still do not reach the reply (runs 1–4): the
   5.0 s join deadline fires before the remote draw lands; only
   user-model/render was served this run.
3. Inference escalation 503 (`provider_degraded`, model outside the verified
   catalogue) hit 3× before a downgraded serve; Groq 429s + Gemini 15 s
   timeouts in the same window. The synthesis model was a downgrade
   (gpt-oss-120b requested → llama-3.3-70b-instruct served).
4. Classifier routing: "fleet" / "ten-agent" / memory-recall phrasing
   fast-paths the request away from the integration chain (attempts 1–3).
   Run 5 must use the §8 wording rule.

— Muse 13
