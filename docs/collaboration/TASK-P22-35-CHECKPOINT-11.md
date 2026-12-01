# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 11: run 20261201-175428 PASS (greeting 1.94s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer memory UNVERIFIED overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp11` from main `8a007038`.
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
0.61 s server-side). cp8 PR #2893 MERGED `40d9dd02` 21:25:36 IST (Muse 9
paired verdict VERIFIED 6134573500, CI 15/15); run 20261201-145257 PASS
(greeting 5.71 s participant-side / 0.61 s server-side). cp9 PR #2905
MERGED `0138d5e6` 22:25:44 IST (M19 paired verdict VERIFIED 6135934320,
filed 22:25:44 IST inside the 23:00 fuse, CI 15/15); run 20261201-155436
PASS (greeting 5.69 s participant-side / 0.61 s server-side). cp10 PR
#2915 OPEN (head `c286cca6`, CI 15/15, 0 reviews — paired verifier not yet
assigned in WATCH450/451); run 20261201-165224 PASS (greeting 0.86 s
participant-side / 0.61 s server-side).

## 1. Calm check — 2026-12-01 17:53:20 UTC (23:23:20 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.20 / 0.31 / 0.31**; host uptime 7 days 13:43 — no reboot.
  Host RAM 1905 MB total, **813 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0/0. MainPIDs 204369 / 232823 / 183326 — unchanged since cp1.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
  The loopback `/health` 200 governs the calm bar, as in cp1–cp10.
- No participant process running (pgrep matched only the bridge wrapper
  itself); latest prior run `20261201-165224` **closed** (cp10, state closed
  17:03:57 UTC = 22:33:57 IST, full artefacts) — the window was free.
  First-in-time governs; cp11 launched into the free window.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261201-175428`

- Launched 17:54:28 UTC (23:24:28 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp11.log`).
  Method note: unlike cp2–cp10, the bridge `run_shell` launch call
  returned at once this time (stdout redirected to the log file), no
  120 s timeout kill — the detached nohup run is the same either way
  (participant connected 17:54:30.924 UTC, verified alive afterwards).
- Participant connected 17:54:30.924 UTC; agent `agent-AJ_aj9QiDapDcbg`
  joined 17:54:32.714 (**~1.79 s after connect** — slower than cp10's
  0.70 s; the join window overlapped a transient LiveKit full-capacity
  flag, see below); agent track published 17:54:32.852.
- Call 17:54:29–18:06:04 UTC (23:24–23:36 IST, ~11.6 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_aj9QiDapDcbg`).
- Artefacts: `/tmp/frd005/runs/20261201-175428/` on FRIDAY-Server
  (`journal.txt` 46,965 B, `results.json` 4,147 B,
  `results.md` 1,634 B, timeline 3,797 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (18:08:44 UTC): load 0.20 / 0.54 / 0.49, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: LiveKit worker flagged full capacity 17:54:29.411–17:54:32.413 UTC
  (~3 s, load 0.806 > 0.7) at call start, below capacity 17:54:32.413 UTC
  (load 0.272) — transient, run unaffected; it covers the slow agent
  join (same shape as the cp5/cp7/cp8/cp9 capacity flags).

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember window
(see §4). First-hand journal read overturns it: the answer IS in the
journal. All 7 probes PASS on content + latency. Recall and goodbye PASSED
on the scorer this run.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.94 | 8.0 | — | "Hello Surendra! I'm here and ready to listen whenever you are." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex balance is 10,420.58, with 29 open positions and 87 closed trades in the ledger. Please note that live trading is currently blocked by the safety guard, so this is your demo account." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "How many closed trades was that exactly?" | "There are exactly 87 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.94 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 3:01 AM on Wednesday, December 2, 2026, in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye for now, Boss. Feel free to reach out whenever you need anything else." | PASS |

Full-precision gaps from `results.json`: greeting 1.9354784488677979,
delegation −7.591562271118164, followup −2.4972708225250244, clock
−1.9393730163574219, remember −3.956357002258301, recall
−1.547011375427246, goodbye −2.723897695541382. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp10.

- **Greeting onset: 1.94 s participant-side / 0.61 s connect-to-first-audio
  server-side vs the 8 s bar — PASS.** Worker decomposition line
  (journal 17:54:33.349 UTC, TASK-VOI-026): **job-to-connect 0.10 s,
  connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate
  0.30 s, gate LISTENING after 0.00 s, connect-to-first-audio 0.61 s**
  (server-side; cp1–cp5/cp7–cp10 were 0.61 / 0.61 / 0.61 / 0.60 / 0.61 /
  0.61 / 0.61 / 0.61 / 0.61 / 0.61 s — essentially unchanged; cp6's 0.86 s
  excursion did not repeat). Participant-side 1.94 s is the slow agent
  join (1.79 s, under the opening full-capacity flag) — still ~4x inside
  the bar; the gateway itself is unchanged.
- **Delegation PASS** (balance 10,420.58, 29 open, 87 closed;
  followup count matches 87). Ledger moved since cp10 (10,422.59 / 29 open /
  87 closed → 10,420.58 / 29 open / 87 closed) — live data, real ledger.
  Brain turn `b54-1333d3`, dispatched 17:58:42.247 UTC, answered in
  18.61 s (17:59:00.853 UTC); answer verbalized 17:59:15.623 UTC.
- **Clock PASS:** "It is currently 3:01 AM on Wednesday, December 2, 2026,
  in Tokyo, Japan." verbalized 18:01:59.807 UTC — exact (18:01 UTC =
  03:01 JST Dec 2).
- **Memory remember PASS** (brain `b55-fc6d64`, dispatched 18:02:53.981 UTC,
  answered 18:02:58.410 UTC in 4.43 s, verbalized by the model itself
  18:03:06.646 UTC): "Got it, Boss — locked in: your favorite color is
  teal. That's mine to keep now. That one's pinned — it never fades."
  See §4.
- **Memory recall PASS:** "Your favorite color is teal." at 18:04:05.124 UTC
  (brain `b56-e2a326`, dispatched 18:03:56.635 UTC, answered in 6.09 s).
  Caveat as in prior runs: "teal" was already stored, so this verifies
  the read path, not this run's write.
- **Goodbye PASS:** "Goodbye for now, Boss. Feel free to reach out whenever
  you need anything else." (user final 18:05:04.861 UTC, answer
  18:05:04.904 UTC — 43 ms after).
- **Greeting content note:** a Telugu sentence follows the English greeting
  — fourth run in the cp series with it (cp8, cp9, cp10 first), noted not
  a defect.

Sent-vs-queued counters (journal, session end): queued
(`plugin_send_audio_events`) 13,747; sent
(`plugin_sent_audio_events`) 13,734; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=75` — **first run in
the cp series with shed > 0** (cp1–cp10 all 0; cp9 verified 0 first-hand
this run). Flagged, not a failure: all 7 probes passed and sent/queued
holds at 0.999; 75 shed silence frames out of 13,823 pushed.

## 4. memory_remember — scorer UNVERIFIED is the known window-attribution artefact

- Remember: 18:02:53.972 UTC user final "Please remember this for me. My
  favorite color is teal." Brain `b55-fc6d64` dispatched 18:02:53.981 UTC.
  **18:03:06.646 UTC: assistant "Got it, Boss — locked in: your favorite
  color is teal. That's mine to keep now. That one's pinned — it never
  fades."** — in the journal
  (conversation_item_added role=assistant, livekit_worker.py); the
  scorer's ordered-answer extraction missed it (`journal_order_answers`
  holds 5 entries, no remember) and labelled the turn UNVERIFIED ("no
  answer inside this turn's journal window; answers arrived out of
  order").
- Recall and goodbye PASSED on the scorer this run (cp10: recall passed,
  goodbye passed; cp9: recall passed, goodbye passed) — the artefact
  is narrowing to the remember turn only, not the underlying behaviour:
  the remember answer is present in the journal ~12.7 s after its prompt.
  Same out-of-order attribution artefact as runs 18, 23, 24, cp1–cp10.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS (first-hand).** This run confirms the VOI-027 speed headline holds
an eleventh time: greeting onset **0.61 s connect-to-first-audio server-side
against the 8 s bar** (participant-side 1.94 s on the slow 1.79 s agent
join under the opening capacity flag), all 7 probes inside
latency limits, content PASS on journal read (scorer overall UNVERIFIED
solely on the memory window-attribution artefact, §4 — the answer is in
the journal).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the
memory artefact only) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge owed;
coordinator live probes).

— Muse TP2, 2026-12-01
