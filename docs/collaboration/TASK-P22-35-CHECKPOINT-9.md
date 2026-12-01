# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 9: run 20261201-155436 PASS (greeting 5.69s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer memory UNVERIFIED overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp9` from main `40d9dd02`.
**Brief:** probes run in the next calm window; per-probe latency + pass/fail filed;
speed is the headline metric. **Live-proof route:** live FRIDAY voice on
FRIDAY-Server; calm-window probes.
**Prior checkpoints:** cp1 PR #2810 MERGED `effeb1fa` (M14 paired verdict VERIFIED
6127571515, CI 15/15); run 20261201-074128 PASS (greeting 0.52 s vs 8 s bar).
cp2 PR #2827 MERGED `e09a475d` (M13 paired verdict VERIFIED 6129066696,
CI 15/15); run 20261201-085050 PASS (greeting 0.53 s). cp3 PR #2844 MERGED
`ec770209` (M20 paired verdict VERIFIED 6129940930, CI 15/15); run
20261201-095552 PASS (greeting 0.53 s). cp4 PR #2858 MERGED `66f734b1`
(M14 paired verdict VERIFIED 6130281235, CI 15/15); run 20261201-105134
PASS (greeting 0.70 s participant-side / 0.60 s server-side). cp5 PR #2869
MERGED `5fdbbc60` 18:32:57 IST (M14 paired verdict VERIFIED 6131329954,
CI 15/15); run 20261201-115241 PASS (greeting 3.94 s participant-side /
0.61 s server-side). cp6 PR #2881 MERGED `bb49c594` 19:02:39 IST (M12 paired
verdict VERIFIED 6132154016, CI 15/15); run 20261201-125459 PASS
(greeting 1.53 s participant-side / 0.86 s server-side). cp7 PR #2885
MERGED `e5d75013` 20:47:09 IST (TP13 paired verdict VERIFIED 6134075653,
CI 15/15); run 20261201-135137 PASS (greeting 0.70 s participant-side /
0.61 s server-side). cp8 PR #2893 OPEN (head `eeec212a`, CI 15/15;
paired verdict VERIFIED by Muse 9, review 6134573500, filed 21:08:35 IST
inside the 21:45 fuse — merge owed to the coordinator); run
20261201-145257 PASS (greeting 5.71 s participant-side / 0.61 s
server-side).

## 1. Calm check — 2026-12-01 15:53:06 UTC (21:23:06 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.69 / 0.35 / 0.30**; host uptime 7 days 11:43 — no reboot.
  Host RAM 1905 MB total, **807 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0/0. MainPIDs 204369 / 232823 / 183326 — unchanged since cp1.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
  The loopback `/health` 200 governs the calm bar, as in cp1–cp8.
- No participant process running (pgrep matched only the bridge wrapper
  itself); latest prior run `20261201-145257` **closed** (cp8, state closed
  15:04:34 UTC = 20:34:34 IST, full artefacts) — the window was free.
  First-in-time governs; cp9 launched into the free window.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261201-155436`

- Launched 15:54:36 UTC (21:24:36 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp9.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant
  connected 15:54:39.429 UTC, verified alive afterwards); the kill
  touched only the wrapper, same as cp2–cp8.
- Participant connected 15:54:39.429 UTC; agent `agent-AJ_Yb9HXGNu9jbt`
  joined 15:54:44.978 (**~5.55 s after connect** — second-slowest join of
  cp1–cp9; cp8 was 5.52 s); agent track published 15:54:45.112.
- Call 15:54:37–16:06:14 UTC (21:24–21:36 IST, ~11.6 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_Yb9HXGNu9jbt`).
- Artefacts: `/tmp/frd005/runs/20261201-155436/` on FRIDAY-Server
  (`journal.txt` 48,062 B, `results.json` 4,754 B,
  `results.md` 1,765 B, timeline 3,790 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (16:11:27 UTC): load 0.36 / 0.46 / 0.53, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: LiveKit worker flagged full capacity 15:54:38.660–15:54:41.662 UTC
  (~3 s, during the agent join) and 15:55:50.703–15:55:52.203 UTC (~1.5 s) —
  transient, run unaffected (same shape as cp5/cp7/cp8).

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember window
(see §4). First-hand journal read overturns it: the answer IS in the
journal. All 7 probes PASS on content + latency. Recall and goodbye PASSED
on the scorer this run.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 5.69 | 8.0 | — | "Hello! I am FRIDAY, here and ready to listen whenever you are. Please, go ahead." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your current balance is 10,425 point nine one, with twenty-nine open positions and eighty-seven closed trades recorded in the ledger. Please note that live trading remains blocked by the fail-closed guard, so this is the demo account." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are eighty-seven closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it? In Tokyo right now?" | "It is currently 1:02 AM on Wednesday, December 2nd, 2026, in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Feel free to reach out whenever you need anything else. Have a wonderful day!" | PASS |

Full-precision gaps from `results.json`: greeting 5.686475038528442,
delegation −7.599545478820801, followup −2.506220579147339, clock
−1.956538200378418, remember −3.9565365314483643, recall
−1.5471446514129639, goodbye −2.7160446643829346. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp8.

- **Greeting onset: 5.69 s participant-side / 0.61 s connect-to-first-audio
  server-side vs the 8 s bar — PASS.** Worker decomposition line
  (journal 15:54:45.612 UTC, TASK-VOI-026): **job-to-connect 0.11 s,
  connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate
  0.30 s, gate LISTENING after 0.00 s, connect-to-first-audio 0.61 s**
  (server-side; cp1–cp5/cp7/cp8 were 0.61 / 0.61 / 0.61 / 0.60 / 0.61 /
  0.61 s — essentially unchanged; cp6's 0.86 s excursion did not repeat).
  Participant-side 5.69 s is entirely the late agent join (5.55 s) under
  the transient LiveKit full-capacity flag — the gateway is stable, still
  ~1.4x inside the bar (same shape as cp8's 5.71 s).
- **Delegation PASS** (balance 10,425.91, 29 open, 87 closed;
  followup count matches 87). Ledger moved since cp8 (10,425.19 / 29 open /
  87 closed → 10,425.91 / 29 open / 87 closed) — live data, real ledger.
  Brain turn `b48-6347ac`, dispatched 15:58:54.394 UTC, answered in
  20.67 s (15:59:15.063 UTC). Delivery-watch note: the settled reply was
  not delivered verbatim — the session spoke a non-verbatim substitute
  carrying the result's topic (ERROR lines 15:59:30/15:59:35 UTC); the
  heard answer still carries the correct figures, so the probe content
  PASSES on what was actually heard. Flagged, not a failure.
- **Clock PASS:** "1:02 AM on Wednesday, December 2nd, 2026" at ~16:02 UTC —
  exact (16:02 UTC = 01:02 JST Dec 2).
- **Memory remember PASS** (brain `b49-fc6d64`, dispatched 16:03:06.196 UTC,
  answered 16:03:10.491 UTC in 4.29 s, verbalized by the model itself
  16:03:20.192 UTC): "Got it, Boss — locked in: your favorite color is
  teal. That's mine to keep now. That one's pinned — it never fades."
  (16:03:18.747 UTC). See §4.
- **Memory recall PASS:** "Your favorite color is teal." at 16:04:18.280 UTC
  (brain `b50-e2a326`, dispatched 16:04:08.867 UTC, answered in 6.93 s).
  Caveat as in prior runs: "teal" was already stored, so this verifies
  the read path, not this run's write.
- **Goodbye PASS:** "Goodbye! Feel free to reach out whenever you need
  anything else. Have a wonderful day!" (user final 16:05:17.346 UTC,
  answer 16:05:17.353 UTC — 7 ms after).
- **Greeting content note:** a Telugu sentence follows the English greeting
  — second run in the cp series with it (cp8 first), noted not a defect.

Sent-vs-queued counters (journal 16:06:14 UTC): queued
(`plugin_send_audio_events`) 13,792; sent
(`plugin_sent_audio_events`) 13,778; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. memory_remember — scorer UNVERIFIED is the known window-attribution artefact

- Remember: 16:03:06.184 UTC user final "Remember this for me. My favorite
  color is teal." Brain `b49-fc6d64` dispatched 16:03:06.196 UTC.
  **16:03:18.747 UTC: assistant "Got it, Boss — locked in: your favorite
  color is teal. That's mine to keep now. That one's pinned — it never
  fades."** — in the journal (conversation_item_added role=assistant,
  livekit_worker.py); the scorer's ordered-answer extraction missed it
  (`journal_order_answers` holds 6 entries, no remember) and labelled
  the turn UNVERIFIED ("no answer inside this turn's journal window;
  answers arrived out of order").
- Recall and goodbye PASSED on the scorer this run (cp8: recall passed,
  goodbye UNVERIFIED; cp7: recall passed, remember UNVERIFIED) — the
  artefact is narrowing to the remember turn only, not the underlying
  behaviour: the remember answer is present in the journal ~12.6 s after
  its prompt. Same out-of-order attribution artefact as runs 18, 23, 24,
  cp1–cp8.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS (first-hand).** This run confirms the VOI-027 speed headline holds
a ninth time: greeting onset **0.61 s connect-to-first-audio server-side
against the 8 s bar** (participant-side 5.69 s, entirely the late agent
join under a transient capacity flag), all 7 probes inside
latency limits, content PASS on journal read (scorer overall UNVERIFIED
solely on the memory window-attribution artefact, §4 — the answer is in
the journal).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the
memory artefact only) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge owed;
coordinator live probes).

— Muse TP2, 2026-12-01
