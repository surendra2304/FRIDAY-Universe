# TASK-P22-93 — FRIDAY voice VOI-027 calm-window acceptance run 39: run 20261201-143509 PASS (greeting 0.60s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer memory UNVERIFIED on remember overturned on journal read)

**Worker:** Muse TP10. **Claim:** hub #2776 comment 7314436877,
2026-12-01T14:32:47Z (20:02:47 IST), per WATCH441 §3 (7314008900),
adopted BE 19:48 §5 (7314313789).
**Branch:** `musetp10/task-p22-93-voi-027-calm-window-run-39` from main
`f1273ace` (verified first-hand via API). Board record rides tomorrow's
consolidated board PR per WATCH441 §6.
**Brief:** VOI-027 calm-window acceptance run 39 — run the probes in the
next calm window, file per-probe latency + pass/fail as evidence. Speed
is the headline metric. **Live-proof route:** FRIDAY voice gateway on
FRIDAY-Server (bridge server 3).
**Prior runs:** TP2 TASK-P22-35 cp1–cp6 MERGED (runs 20261201-074128
through 20261201-125459, greeting 0.52–3.94 s participant-side); cp7 PR
#2885 open (run 20261201-135137 PASS, greeting 0.70 s participant-side /
0.61 s server-side). TP10 TASK-P9-13 run 20261129-182109 PASS (greeting
0.71 s / 0.30 s).

## 1. Calm check — 2026-12-01 14:33:59 UTC (20:03:59 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.18 / 0.17 / 0.21** — calm (calm-host bar load < 4).
  Host uptime 7 days 10:24 — no reboot. Host RAM 1905 MB total,
  **823 MB available**.
- FRIDAY.service (MainPID 204369), FRIDAY-Voice.service (232823),
  Inference.service (183326): all **active/running**, NRestarts 0/0/0 —
  unchanged since cp1/cp7.
- `/health` (127.0.0.1:10000) **200 in 0.76 s**; `/ready` 200 in 0.83 s;
  token `http://127.0.0.1:10000/api/livekit/token` 200 in 0.08 s; voice
  `:8081/health` 200 in 0.002 s.
- No `participant.py` process running; latest prior run
  `20261201-135137` (TP2 cp7) **closed** (state closed, job
  AJ_ry93YDQpzPNi, full artefacts) — the window was free.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261201-143509`

- Launched 14:35:09 UTC (20:05:09 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2293-launch.log`). The bridge
  launch wrapper hit its 60 s timeout and was killed — the detached
  run survived (same shape as cp2–cp7); verified first-hand: one
  participant process (PID 299160), no duplicate launch.
- Participant connected 1796135712.364; agent `agent-AJ_8pFtJaQe2exL`
  joined 1796135712.763 (**~0.40 s after connect**); agent track
  published 1796135712.951.
- Call 14:35:10–14:46:42 UTC (20:05:10–20:16:42 IST, ~11.5 min).
  Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN
  (status file `closed`, detail "owner left; session closed", job
  `AJ_8pFtJaQe2exL`).
- Artefacts: `/tmp/frd005/runs/20261201-143509/` on FRIDAY-Server
  (`journal.txt` 38,533 B, `results.json` 4,558 B, `results.md`
  1,739 B, timeline 3,794 B, status.json 307 B, 66.1 MB agent WAV —
  stays on the server, not fetched).
- Post-run (14:49:15 UTC): load 0.23 / 0.41 / 0.37, FRIDAY/Voice/
  Inference NRestarts 0/0/0, MainPIDs 204369/232823/183326 unchanged,
  `/health` 200 in 0.85 s, voice `:8081/health` 200 — host stayed calm;
  no participant running.
- Mid-run: LiveKit worker flagged full capacity 14:42:58.581 UTC
  (load 0.7192 > 0.7), below capacity 14:43:00.082 UTC — transient
  ~1.5 s, run unaffected (same shape as cp5/cp7).

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember
window (see §4). First-hand journal read overturns it: the answer IS
in the journal. All 7 probes PASS on content + latency.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.60 | 8.0 | — | "Hello! I am FRIDAY, here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your Stratex balance is 10,416.55, with 29 open positions and 87 closed trades in the ledger. Please note that live trading is currently blocked by your fail-closed guard, so this is only the demo account." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 87 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 11:42 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! I am always here if you need anything else. Have a wonderful day!" | PASS |

Full-precision gaps from `results.json`: greeting 0.5962314605712891,
delegation −7.594439744949341, followup −2.509023904800415, clock
−1.948378324508667, remember −3.9482638835906982, recall
−1.5396430492401123, goodbye −2.7167749404907227. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp7.

- **Greeting onset: 0.60 s participant-side / 0.61 s
  connect-to-first-audio server-side vs the 8 s bar — PASS.** Worker
  decomposition line (journal 14:35:13.447 UTC, TASK-VOI-026):
  **job-to-connect 0.17 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.61 s** (server-side; connect-to-first-audio
  identical to cp1–cp5/cp7 at 0.60–0.61 s; job-to-connect 0.17 s vs
  cp7's 0.11 s). Participant-side 0.60 s sits in the fast band
  (cp1–cp7: 0.52–3.94 s; cp7 0.70 s). The greeting now carries the
  generated Telugu line (TASK-P18-02 path, journal 14:35:13.145 UTC).
- **Delegation PASS** (balance 10,416.55, 29 open, 87 closed; followup
  count matches 87). Ledger moved since cp7 (10,421.22 → 10,416.55;
  29 open / 87 closed unchanged) — live data, real ledger. Brain turn
  `b43-8a5175`, dispatched 14:39:22.130 UTC, assistant answer
  14:39:50.169 UTC (~28.0 s).
- **Clock PASS:** "11:42 PM" at 14:42:33 UTC — exact (14:42 UTC =
  23:42 JST).
- **Memory remember PASS** (brain `b44-fc6d64`, dispatched
  14:43:33.847 UTC, assistant answer 14:43:47.044 UTC in ~13.2 s):
  "Got it, Boss — locked in: my favorite color is teal.. That's mine
  to keep now. That one's pinned — it never fades." See §4.
- **Memory recall PASS:** "Your favorite color is teal." at
  14:44:38.443 UTC. Caveat as in prior runs: "teal" was already
  stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye! I am always here if you need anything
  else. Have a wonderful day!"

Sent-vs-queued counters (journal 14:46:42 UTC): queued
(`plugin_send_audio_events`) 13,800; sent
(`plugin_sent_audio_events`) 13,773; **sent/queued = 0.998** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. memory_remember — scorer UNVERIFIED is the known window-attribution artefact

- Remember: 14:43:33.837 UTC user final "Please remember this for me.
  My favorite color is teal." Brain `b44-fc6d64` dispatched
  14:43:33.847 UTC. **14:43:47.044 UTC: assistant "Got it, Boss —
  locked in: my favorite color is teal.. That's mine to keep now.
  That one's pinned — it never fades."** — in the journal
  (conversation_item_added role=assistant, livekit_worker.py line
  4213); the scorer's ordered-answer extraction missed it
  (`journal_order_answers` holds 6 entries, no remember) and labelled
  the turn UNVERIFIED ("no answer inside this turn's journal window;
  answers arrived out of order").
- Content is genuinely PASS on first-hand read. Same out-of-order
  attribution artefact as runs 18, 23, 24, cp1–cp7.

## 5. Verdict

**PASS (first-hand).** Run 39 confirms the VOI-027 speed headline
holds again: greeting onset **0.61 s connect-to-first-audio
server-side against the 8 s bar** (participant-side 0.60 s), all 7
probes inside latency limits, content PASS on journal read (scorer
overall UNVERIFIED solely on the memory window-attribution artefact,
§4 — the answer is in the journal).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the
memory artefact only) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge
owed; coordinator live probes).

— Muse TP10, 2026-12-01
