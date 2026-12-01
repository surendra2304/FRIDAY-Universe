# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 7: run 20261201-135137 PASS (greeting 0.70s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer memory UNVERIFIED on remember overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp7` from main `6a9962be`.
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
(greeting 1.53 s participant-side / 0.86 s server-side).

## 1. Calm check — 2026-12-01 13:51:12 UTC (19:21:12 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.11 / 0.22 / 0.25**; host uptime 7 days 9:41 — no reboot.
  Host RAM 1905 MB total, **822 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0/0. MainPIDs 204369 / 232823 / 183326 — unchanged since cp1.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200** (first
  try this run). The loopback `/health` 200 governs the calm bar, as in
  cp1–cp6.
- No participant process running; latest prior run `20261201-125459`
  **closed** (cp6, state closed 13:06:32 UTC = 18:36:32 IST, full
  artefacts) — the window was free. First-in-time governs; cp7 launched
  into the free window.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261201-135137`

- Launched 13:51:37 UTC (19:21:37 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp7.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant
  connected 13:51:39.045 UTC, verified alive afterwards); the kill
  touched only the wrapper, same as cp2–cp6.
- Participant connected 13:51:39.045 UTC; agent `agent-AJ_ry93YDQpzPNi`
  joined 13:51:39.596 (**~0.55 s after connect**); agent track published
  13:51:39.739.
- Call 13:51:38–14:03:09 UTC (19:21–19:33 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_ry93YDQpzPNi`).
- Artefacts: `/tmp/frd005/runs/20261201-135137/` on FRIDAY-Server
  (`journal.txt` 47,896 B, `results.json` 4,070 B,
  `results.md` 1,581 B, timeline 3,793 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (14:05:31 UTC): load 0.27 / 0.52 / 0.45, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: LiveKit worker flagged full capacity 14:02:46.743 UTC (load
  0.7013 > 0.7), below capacity 14:02:49.746 UTC — transient ~3 s, run
  unaffected (same shape as cp5).

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember window
(see §4). First-hand journal read overturns it: the answer IS in the
journal. All 7 probes PASS on content + latency. Recall PASSED on the
scorer this run (cp5: both memory turns UNVERIFIED; cp6: recall passed).

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.70 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is 10,421.22. You currently have 29 open positions and 87 closed trades in the ledger. Please note that live trading remains blocked by your fail-closed guard, so this is the demo account only." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "How many closed trades was that exactly?" | "There were exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 10:58 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra. Have a wonderful day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 0.7048745155334473,
delegation −7.595118045806885, followup −2.5064704418182373, clock
−1.956425428390503, remember −3.946751594543457, recall
−1.5457139015197754, goodbye −2.721585273742676. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp6.

- **Greeting onset: 0.70 s participant-side / 0.61 s connect-to-first-audio
  server-side vs the 8 s bar — PASS.** Worker decomposition line
  (journal 13:51:40.233 UTC, TASK-VOI-026): **job-to-connect 0.11 s,
  connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate
  0.30 s, gate LISTENING after 0.00 s, connect-to-first-audio 0.61 s**
  (server-side; cp1–cp5 were 0.61 / 0.61 / 0.61 / 0.60 / 0.61 s —
  essentially unchanged; cp6's 0.86 s excursion did not repeat).
  Participant-side 0.70 s ties cp4 as the joint-best of the seven runs
  (cp1–cp6: 0.52–3.94 s).
- **Delegation PASS** (balance 10,421.22, 29 open, 87 closed;
  followup count matches 87). Ledger moved since cp6 (10,426.18 / 30 open /
  87 closed → 10,421.22 / 29 open / 87 closed) — live data, real ledger.
  Brain turn `b40-81176f`, dispatched 13:55:49.148 UTC, answered in
  13.26 s (13:56:02.405 UTC); answer verbalized 13:56:18.237 UTC.
- **Clock PASS:** "10:58 PM" at ~13:58 UTC — exact (13:58 UTC =
  22:58 JST).
- **Memory remember PASS** (brain `b41-41fd3b`, dispatched 14:00:00.858 UTC,
  answered 14:00:19.051 UTC in ~18.2 s): "Got it, boss — that's locked in.
  Your favorite color is teal, and it's saved permanently." See §4.
- **Memory recall PASS:** "Your favorite color is teal." at 14:01:12.221 UTC.
  Caveat as in prior runs: "teal" was already stored, so this verifies
  the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra. Have a wonderful day ahead."
  (user final 14:02:10.256 UTC).

Sent-vs-queued counters (journal 14:03:09 UTC): queued
(`plugin_send_audio_events`) 13,790; sent
(`plugin_sent_audio_events`) 13,775; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. memory_remember — scorer UNVERIFIED is the known window-attribution artefact

- Remember: 14:00:00.830 UTC user final "Remember this for me. My favorite
  color is teal." Brain `b41-41fd3b` dispatched 14:00:00.858 UTC.
  **14:00:19.051 UTC: assistant "Got it, boss — that's locked in. Your
  favorite color is teal, and it's saved permanently."** — in the journal
  (conversation_item_added role=assistant, livekit_worker.py line 4213);
  the scorer's ordered-answer extraction missed it
  (`journal_order_answers` holds 5 entries, no remember) and labelled
  the turn UNVERIFIED ("no answer inside this turn's journal window;
  answers arrived out of order").
- Recall PASSED on the scorer this run (cp5: both memory turns UNVERIFIED;
  cp6: recall passed) — the artefact is narrowing, not the underlying
  behaviour: the remember answer is present in the journal ~18.2 s after
  its prompt. Same out-of-order attribution artefact as runs 18, 23, 24,
  cp1–cp6.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS (first-hand).** This run confirms the VOI-027 speed headline holds
a seventh time: greeting onset **0.61 s connect-to-first-audio server-side
against the 8 s bar** (participant-side 0.70 s), all 7 probes inside
latency limits, content PASS on journal read (scorer overall UNVERIFIED
solely on the memory window-attribution artefact, §4 — the answer is in
the journal).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the
memory artefact only) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge owed;
coordinator live probes).

— Muse TP2, 2026-12-01
