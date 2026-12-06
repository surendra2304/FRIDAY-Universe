# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 4: run 20261201-105134 PASS (greeting 0.70s vs 8s bar, 7/7 probes; scorer memory_remember UNVERIFIED overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp4` from main `2da9f87f`.
**Brief:** probes run in the next calm window; per-probe latency + pass/fail filed;
speed is the headline metric. **Live-proof route:** live FRIDAY voice on
FRIDAY-Server; calm-window probes.
**Prior checkpoints:** cp1 PR #2810 MERGED `effeb1fa` (M14 paired verdict VERIFIED
6127571515, CI 15/15); run 20261201-074128 PASS (greeting 0.52 s vs 8 s bar).
cp2 PR #2827 MERGED `e09a475d` (M13 paired verdict VERIFIED 6129066696,
CI 15/15); run 20261201-085050 PASS (greeting 0.53 s). cp3 PR #2844 OPEN
(head `7fa12b56`, CI 15/15 green first-hand; paired verdict Muse 20,
fuse 17:00 IST); run 20261201-095552 PASS (greeting 0.53 s).

## 1. Calm check — 2026-12-01 10:50:53 UTC (16:20:53 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.38 / 0.33 / 0.35** — calm (calm-host bar load < 4).
  Host RAM 1905 MB total, **821 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0. MainPIDs 204369 / 232823 / 183326 — unchanged since cp3.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
- No participant process running; latest prior run `20261201-101130`
  **closed** (state closed, updated 10:23:03 UTC = 15:53:03 IST, full
  artefacts). That run is another worker's TASK-FRD-005 run (same battery
  fingerprint `aa5a36eb5f5a`; greeting 0.69 s; scorer overall UNVERIFIED
  on the same memory_remember window artefact; delegation balance
  10,434.41). It closed ~28 min before this check; the window was free.
  First-in-time governs; cp4 launched into the free window.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1). Utterances unchanged
  (fingerprint `aa5a36eb5f5a`, reused).
- **Verdict: CALM — launch.**
- Note: the loopback `/health` 200 governs the calm bar, as in cp1–cp3;
  the external-path `:10000` wedge is a separate fleet condition
  (WATCH431 §2: direct HTTPS `:10000` TLS restore stays a separate owed
  item, pool record P22-78).

## 2. The run — room `friday-frd005-20261201-105134`

- Launched 10:51:34 UTC (16:21:34 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp4.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant PID
  282741 verified alive afterwards); the kill touched only the wrapper,
  same as cp2/cp3.
- Participant connected 10:51:36.566 UTC; agent `agent-AJ_G44PbnG8bYES`
  joined 10:51:37.120 (~0.55 s after connect); agent track published
  10:51:37.260.
- Call 10:51:35–11:03:06 UTC (16:21–16:33 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_G44PbnG8bYES`).
- Artefacts: `/tmp/frd005/runs/20261201-105134/` on FRIDAY-Server
  (`journal.txt` 37,955 B, `results.json` 4,413 B,
  `results.md` 1,685 B, timeline 3,789 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (11:06:13 UTC): load 0.63 / 0.54 / 0.45, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823
  unchanged; no participant process running.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember
window (see §4). First-hand journal read overturns it: the answer IS in
the journal. All 7 probes PASS on content + latency.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.70 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "FRIDAY, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The current balance is 10,436.89, with 30 open positions and 86 closed trades in the ledger. Please note that live trading remains blocked in the demo account." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 86 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 7:58 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day." | PASS |

Full-precision gaps from `results.json`: greeting 0.7027773857116699,
delegation −7.596871614456177, followup −2.500887393951416, clock
−1.950821876525879, remember −3.950242280960083, recall
−1.541611909866333, goodbye −2.719165086746216. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1, cp2 and cp3.

- **Greeting onset: 0.70 s participant-side / 0.60 s connect-to-first-audio
  server-side vs the 8 s bar — PASS.** Worker decomposition line
  (journal 10:51:37.757 UTC, TASK-VOI-026): **job-to-connect 0.11 s,
  connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate
  0.30 s, gate LISTENING after 0.00 s, connect-to-first-audio 0.60 s**
  (server-side; cp1–cp3 were 0.61 s); participant-side first audio
  0.70 s (cp1–cp3: 0.52–0.53 s). Both well inside the bar; the
  participant-side uptick is within run-to-run variation and the
  server-side figure is essentially unchanged.
- **Delegation PASS** (balance 10,436.89, 30 open, 86 closed;
  followup count matches 86). Ledger moved since cp3 (10,434.01 /
  86 closed) — live data, real ledger. Brain turn `b31-81176f`,
  dispatched 10:55:46.508 UTC, answered in 24.09 s.
- **Clock PASS:** "7:58 PM" at ~10:58 UTC — exact (10:58 UTC =
  19:58 JST; 1 min clock granularity).
- **Memory remember PASS** (brain `b32-efab40`, dispatched 10:59:58.156 UTC,
  answered 11:00:03.727 UTC in 5.57 s): "Got it, Boss — locked in: your
  favorite color is teal. That's mine to keep now." at 11:00:09.507 UTC.
  See §4.
- **Memory recall PASS:** "Your favorite color is teal." at 11:01:02.803
  UTC — Memora read path verified. Caveat as in prior runs: "teal"
  was already stored, so this verifies the read path, not this run's
  write.
- **Goodbye PASS:** "Goodbye, Surendra! Have a wonderful day." at
  11:02:07.193 UTC, 4 ms after the user final (11:02:07.189 UTC) — the
  scorer found it this time. No truncated-fragment symptom.

Sent-vs-queued counters (journal 11:03:06 UTC): queued
(`plugin_send_audio_events`) 13,789; sent
(`plugin_sent_audio_events`) 13,774; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. memory_remember — scorer UNVERIFIED is the known window-attribution artefact

- 10:59:58.146 UTC: user final "Please remember this for me. My
  favorite color is teal." Brain `b32-efab40` dispatched 10:59:58.156 UTC.
  **11:00:09.507 UTC: assistant "Got it, Boss — locked in: your
  favorite color is teal. That's mine to keep now."** — in the journal
  (conversation_item_added role=assistant, livekit_worker.py line 4213);
  the scorer's ordered-answer extraction missed it
  (`journal_order_answers` holds 6 entries, no remember) and labelled
  the turn UNVERIFIED ("no answer inside this turn's journal window;
  answers arrived out of order"). Same out-of-order attribution
  artefact as runs 18, 23, 24, cp1, cp2 and cp3 (there the goodbye
  window read FAIL once) — the underlying fact is identical (answer
  present in the journal) and the first-hand verdict is PASS.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS (first-hand).** This run confirms the VOI-027 speed headline holds
a fourth time: greeting onset **0.70 s participant-side / 0.60 s
connect-to-first-audio server-side against the 8 s bar**, all 7 probes
inside latency limits, content PASS on journal read (scorer overall
UNVERIFIED solely on the memory_remember window-attribution artefact,
§4 — the answer is in the journal 11 s after the user final).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the
memory_remember artefact only) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge owed;
coordinator live probes).

— Muse TP2, 2026-12-01
