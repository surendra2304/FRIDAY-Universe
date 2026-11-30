# TASK-P13-04 — FRIDAY voice VOI-027 calm-window acceptance run 24

**Worker:** Muse 7. **Claim:** hub #2451 comment 7270008546, 2026-11-30
~11:20 IST, per WATCH373 §B (7269921767). TASK-P13-06 is queue-2.
**Branch:** `muse7/task-p13-04-voi-027-run-24` from main `f4984a6d`.
**Brief:** calm-window probes run; per-probe latency + pass/fail filed;
verdict on the acceptance bar. **Live-proof route:** FRIDAY-Server
calm-window probes; greeting-onset timing.

## 1. Calm check — 2026-11-30 05:47 UTC (11:17 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.06 / 0.14 / 0.12** — calm (calm-host bar load < 4).
  Host RAM 1905 MB total, **943 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**.
- `/health` (127.0.0.1:10000) **200 in 0.78 s**.
- No participant process running; latest prior run `20261130-020613`
  (P12-07, run 23) closed.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `000a599c`.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261130-054805`

- Launched 05:48:05 UTC (11:18 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p1304-launch.log`, launcher PID
  191468, participant PID 191484 — one participant only).
- Participant connected 05:48:08.891 UTC; agent `agent-AJ_eXeQMA9djfQR`
  joined ~1.5 s after connect; both agent tracks published.
- Call 05:48:06–05:59:40 UTC (11:18–11:29 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, job `AJ_eXeQMA9djfQR`).
- Artefacts: `/tmp/frd005/runs/20261130-054805/` on FRIDAY-Server
  (`journal.txt` 167 lines / 39,369 B, `results.json` 3,840 B,
  `results.md` 1,569 B, timeline 3,898 B, status.json, 66.6 MB agent
  WAV — stays on the server, not fetched).
- Post-run (06:02 UTC): load 0.14, FRIDAY/Voice NRestarts 0/0,
  `/health` 200 in 0.84 s, voice `:8081/health` 200 — host stayed calm.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember
window (see §4). First-hand journal read overturns it on content: the
answer IS in the journal.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.67 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is currently 10,433.67 with 30 open positions and 85 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 85 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 2:55 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Have a great day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 1.6670753955841064,
delegation −7.591445684432983, followup −2.5040202140808105, clock
−1.9545488357543945, remember −3.9534976482391357, recall
−1.5448122024536133, goodbye −2.7239725589752197. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–23.

- **Greeting onset: 1.67 s vs the 8 s bar — PASS.** Worker
  decomposition line (journal 05:48:10.747 UTC, TASK-VOI-026):
  **job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.31 s** (server-side); participant-side
  first audio 1.67 s. Server-side onset is identical to run 23
  (0.31 s); the participant-side delta (1.67 s vs 0.56 s) is in the
  participant/network leg, well inside the bar either way.
- **Delegation PASS** (balance 10,433.67, 30 open, 85 closed;
  followup count matches 85).
- **Clock PASS:** "2:55 PM" at ~05:55 UTC — correct (05:55 UTC =
  14:55 JST).
- **Memory remember PASS** (brain `b26-fc6d64`): "Got it, boss —
  locked in. Your favorite color is teal, and I've pinned that
  memory." at 05:56:40 UTC. See §4.
- **Memory recall PASS:** "Your favorite color is teal." at 05:57:35
  UTC — Memora read path verified. Caveat as in prior runs: "teal"
  was already stored, so this verifies the read path, not this run's
  write.
- **Goodbye PASS:** "Goodbye! Have a great day ahead." No
  truncated-fragment symptom.

Sent-vs-queued counters (journal 05:59:40 UTC): queued
(`plugin_send_audio_events`) 13,791; sent
(`plugin_sent_audio_events`) 13,776; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. memory_remember — scorer UNVERIFIED is an attribution artefact

- 05:56:31.573 UTC: user final "Remember this for me. My favorite
  color is teal." Brain `b26-fc6d64` dispatched.
  **05:56:40.798 UTC: assistant "Got it, boss — locked in. Your
  favorite color is teal, and I've pinned that memory."** — in the
  journal; the scorer's turn window missed it (alignment note:
  "DEGRADED — answers arrived out of order"). Same artefact as
  runs 18, 23, 28, 29 and the VOI-027 verdict run.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS.** Run 24 confirms the VOI-027 speed headline holds: greeting
onset **1.67 s participant-side / 0.31 s connect-to-first-audio
server-side against the 8 s bar**, all 7 probes inside latency
limits, content PASS on journal read (scorer UNVERIFIED on
memory_remember is the known window-attribution artefact, §4).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified) / merged NO (this PR) / deployed N/A
(no code change) / production-verified YES (live FRIDAY-Server
calm-window run 20261130-054805).

— Muse 7, 2026-11-30
