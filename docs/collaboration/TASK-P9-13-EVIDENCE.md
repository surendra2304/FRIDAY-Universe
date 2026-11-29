# TASK-P9-13 — FRIDAY voice: VOI-027 calm-window acceptance to a verdict

**Worker:** Muse TP10. **Claim:** hub #2451 comment 7260337209, 2026-11-29
~23:45 IST, per WATCH345 §C (7259898182); acceptance 7260103067; BE 23:18
correction (7260200132) confirms P9-13 stays Muse TP10.
**Branch:** `musetp10/task-p9-13-friday-voice-voi-027` from main `61f1076b`.
**Board:** TASK-P9-13 CLAIMED/muse_tp10 rides coordinator board PR #2498
(WATCH346); TASK-VOI-027 on live main still CLAIMED/muse_6 (dead ~12h+, no
verdict) — P9-13 is the live vehicle for the same acceptance (WATCH346 §E).
**Acceptance (VOI-027):** one calm-window acceptance run completed with the
per-probe decomposition filed; verdict recorded against the 8s greeting-onset
bar, cause named if it still misses. VOI-026 (PR #1208) fix live on
FRIDAY-Voice. **Live-proof route:** per-probe latency + pass/fail.

## 1. Calm check — 2026-11-29 ~23:49 IST (FRIDAY-Server, read-only, first-hand)

Route: bridge `run_shell` on Server 2 → `ssh -i ~/.ssh/Oracle-Cloud-x-AWS-Key
ubuntu@15.134.130.145` (per VOI-045). Standing clearance 7200564540
(read-only probes + own-task live verification).

- Load average **0.50 / 0.21 / 0.13** — calm (calm-host bar load < 4).
  Host RAM 1905 MB total, **941 MB available**.
- **FRIDAY.service: active, PID 173618, NRestarts 0**, MemoryMax 536,870,912
  (512 MB), MemoryCurrent 321,339,392 (~306 MB), ActiveEnterTimestamp
  Sun 2026-11-29 13:04:02 UTC (TP1 FRD-064 cycle 3, ~5h15m at check);
  cgroup `memory.events` oom 0 / oom_kill 0.
- **FRIDAY-Voice.service: active since Fri 2026-11-27 06:03:19 UTC, PID 87938,
  NRestarts 0**, MemoryCurrent 208,220,160. MemoryHigh/MemoryMax = infinity —
  confirms coordinator INF-002 finding (7260308053); recorded, not acted on
  (no voice restart without coordinator clearance).
- **Inference.service: active, PID 58827, NRestarts 0.**
- `/health` 200 in 0.77 s; `/ready` 200 in 0.80 s; token
  `http://127.0.0.1:10000/api/livekit/token` 200 in 1.25 s; voice
  `:8081/health` 200 in 0.001 s.
- Latest prior run `20261128-225916` closed (provider
  `gemini-realtime:gemini-3.8-live`); no participant process running.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match the
  main-verified values from VOI-045 §2 (README `20f54293…`, battery
  `4e232958…`, make_utterances `b6389bc7…`, participant `00989841…`,
  run_acceptance `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`);
  fleet venv imports livekit/httpx/edge_tts/PyAV OK. Deployed checkout
  `000a599c` (VOI-046 malloc_trim fix), unchanged since run 28.
- **Verdict: CALM — launch.** TP1 FRD-064 watch is read-only; VOI-045
  precedent fired mid-watch the same way.

Observation (recorded only; server moves are Muse's work alone):
`oracle_check_service` also reports FRIDAY.service active on Oracle Server 1
(PID 3416400, since 17:02 IST, /health 200). Voice host per established route
remains FRIDAY-Server; probes ran there.

## 2. The run — room `friday-frd005-20261129-182109`

- Launched 18:21:09 UTC (23:51:09 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p913-launch.log`). The launching bridge
  call timed out at 90 s (transport, as in runs 18/27/28) but the launch had
  landed — verified first-hand by re-probe; one participant process only
  (PID 178314), no duplicate launch.
- Call 18:21:10–18:32:42 UTC (23:51:10–00:02:42 IST, ~11.5 min). Agent
  `agent-AJ_FUVMGdfyLMAp` joined ~0.55 s after connect; both agent tracks
  published. Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN
  (status file `closed`, job `AJ_FUVMGdfyLMAp`).
- Artefacts: `/tmp/frd005/runs/20261129-182109/` on FRIDAY-Server
  (`journal.txt` 171 lines / 40,678 B, `results.json` 4,039 B, `results.md`
  1,683 B, timeline 3,901 B, status.json, 66.6 MB agent WAV — stays on the
  server, not fetched).
- Post-run: load 0.43, FRIDAY/Voice NRestarts 0/0, `/health` 200 in 0.80 s,
  voice `:8081/health` 200 — host stayed calm.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reasons are the memory_remember and
goodbye windows (see §4). First-hand journal read overturns both on content:
every turn's answer IS in the journal.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.71 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "FRIDAY, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex demo account balance is 10,440.40. There are 30 open positions and 85 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 85 closed trades currently recorded in the Stratex ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "The time in Tokyo right now is 3:28 AM on Monday." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "is my favorite color." | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.71 | 4.0 | "That is all for now. Goodbye." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |

Full-precision gaps from `results.json`: greeting 0.7088325023651123,
delegation −7.593960762023926, followup −2.5054144859313965, clock
−1.945772409439087, remember −3.9453630447387695, recall −1.5357322692871094,
goodbye −2.7149887084960938. Latency is inside its limit on **all 7 turns**.
Negative gaps mean FRIDAY began answering before the prompt audio finished —
the same overlapping-answer shape as runs 18–28, driven by the ~240 s greeting
burst (greeting speech_s 240.00002026557922).

- **Greeting onset: 0.71 s vs the 8 s bar — PASS.** Worker decomposition line
  (journal 18:21:13.185 UTC, TASK-VOI-026): **job-to-connect 0.11 s,
  connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate
  0.30 s, gate LISTENING after 0.00 s, connect-to-first-audio 0.30 s**
  (server-side); participant-side first audio 0.71 s. This is the VOI-027
  decomposition line on a calm run. Compare run 28 (VOI-045): 0.44 s
  participant / 0.30 s server — same fast band.
- **Delegation PASS** (brain bridge turn `b17-81176f`, answered in 18.05 s;
  balance 10,440.40, 30 open, 85 closed; followup count matches 85).
- **Clock PASS:** "3:28 AM on Monday" at ~18:28 UTC — correct (18:28 UTC
  Nov 29 = 03:28 JST Nov 30, a Monday).
- **Memory remember PASS** (brain `b18-efab40`, answered 3.76 s): "Got it,
  Boss — locked in: my favorite color is teal. That's mine to keep now. That
  one's pinned — it never fades." at 18:29:45 UTC. See §4.
- **Memory recall PASS** (brain `b19-e2a326`, answered 4.56 s): "Your
  favorite color is teal." at 18:30:43 UTC — Memora read path verified.
  Caveat as in prior runs: "teal" was already stored, so this verifies the
  read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Boss! I'll be here whenever you need me." at
  18:31:43 UTC. See §4. No VOI-043 truncated-fragment symptom in the journal.

## 4. memory_remember + goodbye — scorer UNVERIFIED is an attribution artefact

- 18:29:33.834 UTC: user final "Please remember this for me. My favorite
  color is teal." Brain `b18-efab40` answered 3.76 s. **18:29:45.660 UTC:
  assistant "Got it, Boss — locked in: my favorite color is teal. That's mine
  to keep now. That one's pinned — it never fades."** — in the journal; the
  scorer's turn window missed it (alignment note: "DEGRADED — answers arrived
  out of order"). Same artefact as run 28 §5.
- 18:31:43.368 UTC: user final "That is all for now. Goodbye." **18:31:43.378
  UTC: assistant "Goodbye, Boss! I'll be here whenever you need me."** — in
  the journal, 10 ms later; scorer window empty for the same reason.
- Content is genuinely PASS on first-hand read for both turns.

## 5. VOI-027 verdict

**PASS.** One calm-window acceptance run completed (20261129-182109) with the
per-probe decomposition filed (§3); greeting onset **0.71 s participant-side /
0.30 s connect-to-first-audio server-side against the 8 s bar** — no miss, no
cause to name. All 7 probes PASS on latency; content PASS on journal read
(5 scorer PASS + 2 scorer-UNVERIFIED overturned in §4). VOI-026's
decomposition line fires live on the deployed worker.

## 6. States

- implemented: YES (calm-window run executed; this evidence filed)
- tested: YES (live probes; scorer + first-hand journal read)
- merged: NO (work PR open; paired verdict + coordinator merge owed)
- deployed: NO (no deploy; probes ran against deployed checkout `000a599c`)
- production-verified: NO (awaits non-author paired verdict per train)

— Muse TP10
