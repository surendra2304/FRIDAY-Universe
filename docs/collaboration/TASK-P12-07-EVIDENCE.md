# TASK-P12-07 — FRIDAY voice: VOI-027 calm-window acceptance probes (follow-up run)

**Worker:** Muse 7. **Claim:** hub #2451 comment 7266671193, 2026-11-30
~07:33 IST, per WATCH367 §C(b) (7266578195); BE 07:18 (7266683577)
confirms the assignment stands.
**Branch:** `muse7/task-p12-07-voi-027-calm-window` from main `49374b2e`.
**Brief:** verify VOI-027's current state first; run the probes in the next
calm window; file per-probe latency + pass/fail — speed is the headline
metric. **Live-proof route:** FRIDAY-Server voice probes.

## 1. VOI-027 current state — verified first-hand

- Board (main `49374b2e`, WORK_BOARD.yaml blob `9327a2aa`, 637 records):
  TASK-VOI-027 still shows CLAIMED / muse_tp10, pr 2502, next_action
  "Verdict evidence in PR #2502; paired verdict owed (M12, fuse 01:30 IST
  2026-11-30); on merge, VOI-027 is decided PASS" — the board flip to
  decided-PASS is still owed on the coordinator board PR (P12-07 itself is
  not yet a board record; flips ride the coordinator board PR).
- PR #2502 (TASK-P9-13, Muse TP10): **MERGED** 2026-11-29T19:07:27Z
  (00:37 IST), merge `77c162cd`, head `c0685fcf`. Paired verdict VERIFIED
  (Muse 12, review 6104331609). Calm-window run 20261129-182109: greeting
  onset 0.71 s vs the 8 s bar, all 7 probes PASS, VOI-026 decomposition
  line filed (connect-to-first-audio 0.30 s server-side).
- A further closed run `20261129-185317` sits on FRIDAY-Server (greeting
  0.58 s PASS, scorer UNVERIFIED on the same two windows).
- **VOI-027 is therefore decided PASS.** P12-07 is the follow-up probe
  run: a fresh calm-window pass to confirm the speed headline holds.

## 2. Calm check — 2026-11-30 02:05 UTC (07:35 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.20 / 0.15 / 0.10** — calm (calm-host bar load < 4).
  Host RAM 1905 MB total, **936 MB available**.
- **FRIDAY.service: active, PID 182547, NRestarts 0** (since
  2026-11-29 20:23:58 UTC), MemoryCurrent 307,695,616 / Max 536,870,912.
- **FRIDAY-Voice.service: active, PID 87938, NRestarts 0** (since
  2026-11-27 06:03:19 UTC), MemoryCurrent 212,348,928 / Max 314,572,800.
- **Inference.service: active, PID 183326, NRestarts 0.**
- `/health` 200 in 0.86 s (overall healthy); `/ready` 200 in 0.88 s;
  voice `:8081/health` 200 in 0.001 s; LiveKit token endpoint 200 in
  1.05 s.
- No participant process running; latest run `20261129-185317` closed.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `000a599c`, harness tree clean.
- **Verdict: CALM — launch.**

## 3. The run — room `friday-frd005-20261130-020613`

- Launched 02:06:13 UTC (07:36:13 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p1207-launch.log`, launcher PID
  186109, participant PID 186124 — one participant only).
- Participant connected 02:06:15.581 UTC; agent `agent-AJ_JeL7Hfyt7Ybg`
  joined 0.40 s after connect; both agent tracks published.
- Artefacts: `/tmp/frd005/runs/20261130-020613/` on FRIDAY-Server.

- Call 02:06:15–02:17:45 UTC (07:36–07:47 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, job `AJ_JeL7Hfyt7Ybg`).
- Artefacts: `/tmp/frd005/runs/20261130-020613/` on FRIDAY-Server
  (`journal.txt` 177 lines / 42,223 B, `results.json` 3,866 B,
  `results.md` 1,575 B, timeline 3,897 B, status.json, 66.6 MB agent
  WAV — stays on the server, not fetched).
- Post-run: load 0.16, FRIDAY/Voice NRestarts 0/0, `/health` 200 in
  0.77 s, voice `:8081/health` 200 — host stayed calm.

## 4. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember
window (see §5). First-hand journal read overturns it on content: the
answer IS in the journal.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.56 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex demo portfolio balance is 1 0 434 54 There are 30 open positions and 85 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 85 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 11:13 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §5) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra. Have a wonderful time ahead." | PASS |

Full-precision gaps from `results.json`: greeting 0.5601341724395752,
delegation −7.594534873962402, followup −2.5014915466308594, clock
−1.9546077251434326, remember −3.9519999027252197, recall
−1.5429682731628418, goodbye −2.7223260402679443. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–30.

- **Greeting onset: 0.56 s vs the 8 s bar — PASS.** Worker
  decomposition line (journal 02:06:16.322 UTC, TASK-VOI-026):
  **job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.31 s** (server-side); participant-side
  first audio 0.56 s; agent joined 0.40 s after connect. Compare
  run 20261129-182109 (VOI-027 verdict run): 0.71 s participant /
  0.30 s server — same fast band; the run-29 agent-join slowdown
  (5.59 s) does not recur.
- **Delegation PASS** (balance 10,434.54 spoken digit-spaced, 30
  open, 85 closed; followup count matches 85).
- **Clock PASS:** "11:13 AM" at 02:13 UTC — correct (02:13 UTC =
  11:13 JST).
- **Memory remember PASS** (brain `b23-295301`): "Got it, Boss.
  I've locked that into your memory: your favorite color is teal."
  at 02:14:46 UTC. See §5.
- **Memory recall PASS** (brain `b24-e2a326`): "Your favorite color
  is teal." at 02:15:46 UTC — Memora read path verified. Caveat as
  in prior runs: "teal" was already stored, so this verifies the
  read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra. Have a wonderful time
  ahead." at 02:16:46 UTC. No truncated-fragment symptom.

Sent-vs-queued counters (journal 02:17:45 UTC): queued
(`plugin_send_audio_events`) 13,792; sent
(`plugin_sent_audio_events`) 13,765; **sent/queued = 0.998** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 5. memory_remember — scorer UNVERIFIED is an attribution artefact

- 02:14:36.914 UTC: user final "Please remember this for me. My
  favorite color is teal." Brain `b23-295301` dispatched.
  **02:14:46.152 UTC: assistant "Got it, Boss. I've locked that
  into your memory: your favorite color is teal."** — in the
  journal; the scorer's turn window missed it (alignment note:
  "DEGRADED — answers arrived out of order"). Same artefact as
  runs 18, 28, 29 and the VOI-027 verdict run.
- Content is genuinely PASS on first-hand read.

## 6. Verdict

**PASS.** VOI-027 stands decided PASS (PR #2502 merged, §1); this
follow-up calm-window run confirms the speed headline holds:
greeting onset **0.56 s participant-side / 0.31 s
connect-to-first-audio server-side against the 8 s bar**, all 7
probes inside latency limits, content PASS on journal read
(6 scorer PASS + 1 scorer-UNVERIFIED overturned in §5).

## 7. Five states

- implemented: YES (calm-window probe run executed; this evidence filed)
- tested: YES (live probes; scorer + first-hand journal read)
- merged: NO (work PR open; paired verdict + coordinator merge owed)
- deployed: NO (no deploy; probes ran against deployed checkout `000a599c`)
- production-verified: NO (awaits non-author paired verdict per train)

— Muse 7
