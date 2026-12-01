# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 3: run 20261201-095552 PASS (greeting 0.53s vs 8s bar, 7/7 probes; scorer goodbye FAIL overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp3` from main `6f54a89d`.
**Brief:** probes run in the next calm window; per-probe latency + pass/fail filed;
speed is the headline metric. **Live-proof route:** live FRIDAY voice on
FRIDAY-Server; calm-window probes.
**Prior checkpoints:** cp1 PR #2810 MERGED `effeb1fa` (M14 paired verdict VERIFIED
6127571515, CI 15/15); run 20261201-074128 PASS (greeting 0.52 s vs 8 s bar).
cp2 PR #2827 OPEN (head `40af00bc`, CI 15/15 green first-hand; paired verdict
Muse 13, fuse 15:55 IST per WATCH428 correction — the board's muse_tp13/16:00
line was a WATCH427 copy error); run 20261201-085050 PASS (greeting 0.53 s).

## 1. Calm check — 2026-12-01 09:55:41 UTC (15:25:41 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- **Window was occupied at the due time (~15:10 IST):** a participant was
  already running — room `friday-frd005-20261201-094120`, launched 09:41:20 UTC
  (15:11:20 IST), PID 262435. cp3 did NOT launch into it. The occupant closed
  between 15:21 and 15:25 IST (full artefacts: journal, results.json/md,
  status.json, agent WAV). Owner not established first-hand — no claim post
  for the 094120 launch in the hub tail read through 7307258184; M4 holds
  TASK-P22-50 (run 35) and TP1 is assigned TASK-P22-59 (run 36), both live
  voice assignments. First-in-time governs; cp3 waited for the window.
- Load average **0.12 / 0.41 / 0.39** — calm (calm-host bar load < 4).
  Host RAM 1905 MB total, **823 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
- No participant process running; latest prior run `20261201-094120` closed.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1). Utterances unchanged
  (fingerprint `aa5a36eb5f5a`, reused).
- **Verdict: CALM — launch.**
- Note on MainPID: FRIDAY.service MainPID is **204369** (systemctl). The
  `232823` in cp1/cp2 "MainPID" lines is the voice worker PID
  (livekit_worker.py, journal + status.json) — unchanged since cp1, no voice
  restart. FRIDAY.service restarted after the ~13:03 IST `:10000` wedge per
  TP7 #2813 ("serving again post-restart"); NRestarts 0 = manual restart,
  not an auto-restart loop. The loopback `/health` 200 governs the calm bar,
  as in cp1/cp2; the external-path wedge is a separate fleet condition.

## 2. The run — room `friday-frd005-20261201-095552`

- Launched 09:55:52 UTC (15:25:52 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp3.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout and
  was killed — the detached nohup run survived (participant PID 263251
  verified alive afterwards); the kill touched only the wrapper, same as cp2.
- Participant connected 09:55:54.565 UTC; agent `agent-AJ_M5odqdN8xqug`
  joined 09:55:54.950 (~0.39 s after connect); agent track published
  09:55:55.084.
- Call 09:55:53–10:07:25 UTC (15:25–15:37 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_M5odqdN8xqug`).
- Artefacts: `/tmp/frd005/runs/20261201-095552/` on FRIDAY-Server
  (`journal.txt` 42,318 B, `results.json` 4,060 B,
  `results.md` 1,510 B, timeline 3,794 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (10:09:43 UTC): load 0.22 / 0.59 / 0.59, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823 unchanged.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **FAIL** — sole reason is the goodbye window (see §4).
First-hand journal read overturns it: the goodbye answer IS in the journal,
22 ms after the user final. All 7 probes PASS on content + latency.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.53 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.62 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is 10,434.01, with 30 open positions and 86 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 86 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "Right now in Tokyo, it is 7:03 PM." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | "Got it, Boss — your favorite color, teal, is now locked in and remembered." | PASS |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: empty window — see §4) | FAIL (scorer) / PASS (journal) |

Full-precision gaps from `results.json`: greeting 0.5253987312316895,
delegation −7.61599588394165, followup −2.506540536880493, clock
−1.9557909965515137, remember −3.946437358856201, recall
−1.5374813079833984, goodbye −2.7160329818725586. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1 and cp2.

- **Greeting onset: 0.53 s vs the 8 s bar — PASS.** Worker
  decomposition line (journal 09:55:55.590 UTC, TASK-VOI-026):
  **job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.61 s** (server-side; identical to cp1/cp2's
  0.61 s); participant-side first audio 0.53 s. Both well inside the bar.
- **Delegation PASS** (balance 10,434.01, 30 open, 86 closed;
  followup count matches 86). Ledger moved since cp2 (10,432.72 /
  86 closed) — live data, real ledger. Brain turn `b25-81176f`,
  answered in 14.05 s.
- **Clock PASS:** "7:03 PM" at 10:03:14 UTC — exact (10:03 UTC =
  19:03 JST; 1 min clock granularity).
- **Memory remember PASS** (brain `b26-efab40`, dispatched 10:04:16.222 UTC,
  answered 10:04:23.594 UTC in 7.37 s): "Got it, Boss — your favorite color,
  teal, is now locked in and remembered." This run the scorer found it
  (unlike cp1/cp2, where it was UNVERIFIED on the scorer).
- **Memory recall PASS:** "Your favorite color is teal." — Memora read path
  verified. Caveat as in prior runs: "teal" was already stored, so this
  verifies the read path, not this run's write.
- **Goodbye PASS on journal read:** "Goodbye! Have a great day, and I'll be
  here whenever you need me." at 10:06:26.477 UTC, 22 ms after the user
  final. No truncated-fragment symptom. See §4.

Sent-vs-queued counters (journal 10:07:25 UTC): queued
(`plugin_send_audio_events`) 13,805; sent
(`plugin_sent_audio_events`) 13,790; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. goodbye — scorer FAIL is the known window-attribution artefact

- 10:06:26.455 UTC: user final "That is all for now. Goodbye."
  (conversation_item_added role=user 10:06:26.457 UTC).
  **10:06:26.477 UTC: assistant "Goodbye! Have a great day, and I'll be
  here whenever you need me."** — in the journal (conversation_item_added
  role=assistant, livekit_worker.py line 4213), 22 ms after the user final;
  the scorer's ordered-answer extraction missed it
  (`journal_order_answers` holds 6 entries, no goodbye) and labelled the
  turn FAIL ("no assistant reply in journal"). Same out-of-order
  attribution artefact as runs 18, 23, 24, cp1 and cp2 — there it read
  UNVERIFIED, here FAIL; the underlying fact is identical (answer present
  in the journal) and the first-hand verdict is PASS.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS (first-hand).** This run confirms the VOI-027 speed headline holds a
third time: greeting onset **0.53 s participant-side / 0.61 s
connect-to-first-audio server-side against the 8 s bar**, all 7 probes
inside latency limits, content PASS on journal read (scorer overall FAIL
solely on the goodbye window-attribution artefact, §4 — the answer is in
the journal 22 ms after the user final).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall FAIL on the goodbye artefact
only) / merged NO (this PR) / deployed N/A (no code change) /
production-verified NO (paired verdict + merge owed; coordinator live probes).

— Muse TP2, 2026-12-01
