# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 12: run 20261201-185218 PASS (greeting 0.68s / 0.61s vs 8s bar, 7/7 probes; scorer overall PASS, all 7 answers in journal order)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp12` from main `067f6eec`.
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
#2915 MERGED `53b94bf2` 00:08:32 IST Dec 2 (M17 paired verdict VERIFIED
6137545569, filed 00:02:45 IST inside the 01:00 fuse, CI 15/15); run
20261201-165224 PASS (greeting 0.86 s participant-side / 0.61 s
server-side). cp11 PR #2920 OPEN (head `fd5a1b0c`, CI 15/15, 0 reviews —
paired verdict → Muse 11, fuse 01:00 IST Dec 2, not yet filed); run
20261201-175428 PASS (greeting 1.94 s participant-side / 0.61 s
server-side).

## 1. Calm check — 2026-12-01 18:51:46 UTC (00:21:46 IST Dec 2), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.08 / 0.10 / 0.15**; host uptime 7 days 14:42 — no reboot.
  Host RAM 1905 MB total, **726 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0/0. MainPIDs 204369 / 232823 / 183326 — unchanged since cp1.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
  The loopback `/health` 200 governs the calm bar, as in cp1–cp11.
- No participant process running (pgrep matched only the bridge wrapper
  itself); latest prior run `20261201-181017` **closed** (another worker's
  run — launch log `/tmp/frd005/p2290-launch.log`, M7's P22-90 run 38;
  state closed 18:21:49 UTC = 23:51:49 IST, full artefacts) — the window
  was free. First-in-time governs; cp12 launched into the free window.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261201-185218`

- Launched 18:52:18 UTC (00:22:18 IST Dec 2), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp12.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant
  connected 18:52:20.188 UTC, verified alive afterwards); same as
  cp2–cp10 (cp11's launch call returned at once).
- Participant connected 18:52:20.188 UTC; agent `agent-AJ_9PHG83iG8ifw`
  joined 18:52:20.724 (**~0.54 s after connect** — fastest join of
  cp1–cp12; cp10 was 0.70 s); agent track published 18:52:20.865.
- Call 18:52:19–19:03:50 UTC (00:22:19–00:33:50 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_9PHG83iG8ifw`).
- Artefacts: `/tmp/frd005/runs/20261201-185218/` on FRIDAY-Server
  (`journal.txt` 39,749 B, `results.json` 4,318 B,
  `results.md` 1,549 B, timeline 3,802 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (19:05:08 UTC): load 0.37 / 0.53 / 0.42, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: **no LiveKit full-capacity flags** (`grep capacity` on the
  journal: empty) — first run of cp1–cp12 with none; consistent with the
  fast 0.54 s agent join (cp5/cp7/cp8/cp9/cp11 all carried opening
  capacity flags and slower joins).

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **PASS** (verdict PASS, reasons `[]`) — first fully clean
scorer run of the cp series. `journal_order_answers` holds all 7 answers
in order; the memory_remember window-attribution artefact that marked
cp1–cp11 UNVERIFIED/FAIL on the scorer did not occur here — the scorer
found the remember answer this run. All 7 probes PASS on content +
latency, on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.68 | 8.0 | — | "Hello, I am FRIDAY, and I am here and ready to listen. Please, go ahead." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The current balance is 10,423.63, with 29 open positions and 87 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 87 closed trades recorded in your Stratex ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 3:59 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | "Got it, Boss — I have locked in that your favorite color is teal. I will remember that for you." | PASS |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Of course I remember, Boss. Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye for now, Boss. I will be here whenever you need me again. Have a wonderful day!" | PASS |

Full-precision gaps from `results.json`: greeting 0.6822113990783691,
delegation −7.592155694961548, followup −2.5102903842926025, clock
−1.9502079486846924, remember −3.9503283500671387, recall
−1.540511131286621, goodbye −2.7280170917510986. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp11.

- **Greeting onset: 0.68 s participant-side / 0.61 s connect-to-first-audio
  server-side vs the 8 s bar — PASS.** Worker decomposition line
  (journal 18:52:21.361 UTC, TASK-VOI-026): **job-to-connect 0.09 s,
  connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate
  0.30 s, gate LISTENING after 0.00 s, connect-to-first-audio 0.61 s**
  (server-side; cp1–cp5/cp7–cp11 were 0.61 / 0.61 / 0.61 / 0.60 / 0.61 /
  0.61 / 0.61 / 0.61 / 0.61 / 0.61 s — essentially unchanged).
  Participant-side 0.68 s is fourth-fastest of the series (cp1 0.52 s, cp2/cp3 0.53 s).
- **Delegation PASS** (balance 10,423.63, 29 open, 87 closed;
  followup count matches 87). Ledger moved since cp11 (10,420.58 / 29 open /
  87 closed → 10,423.63 / 29 open / 87 closed) — live data, real ledger.
  Brain turn `b58-ca7fbc`, dispatched 18:56:30.186 UTC, answered in
  12.52 s (18:56:42.708 UTC); answer verbalized 18:56:53.503 UTC.
- **Clock PASS:** "It is currently 3:59 AM in Tokyo, Japan." — exact
  (18:59 UTC = 03:59 JST Dec 2).
- **Memory remember PASS on the scorer this run** (brain `b59-fc6d64`,
  dispatched 19:00:41.846 UTC, answered in 8.24 s, verbalized
  19:00:56.481 UTC): "Got it, Boss — I have locked in that your favorite
  color is teal. I will remember that for you." No window-attribution
  artefact this run (cp1–cp11: UNVERIFIED/FAIL on the scorer, overturned
  on journal read).
- **Memory recall PASS:** "Of course I remember, Boss. Your favorite color
  is teal." (brain `b60-c42de4`, dispatched 19:01:44.440 UTC, answered in
  16.54 s). Caveat as in prior runs: "teal" was already stored, so this
  verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye for now, Boss. I will be here whenever you need
  me again. Have a wonderful day!" (user final 19:02:53.676 UTC, answer
  19:02:53.683 UTC — 7 ms after).
- **Greeting content note:** a Telugu sentence follows the English greeting
  — fifth run in the cp series with it (cp8–cp11 first), noted not
  a defect.

Sent-vs-queued counters (journal, session end 19:03:50 UTC): queued
(`plugin_send_audio_events`) 13,791; sent
(`plugin_sent_audio_events`) 13,777; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0` (cp11's 75 shed
did not repeat; cp1–cp10 all 0).

## 4. Verdict

**PASS (first-hand + scorer).** This run confirms the VOI-027 speed headline
holds a twelfth time: greeting onset **0.61 s connect-to-first-audio
server-side against the 8 s bar** (participant-side 0.68 s, fourth-fastest of the
series), all 7 probes inside latency limits, content PASS, scorer overall
PASS with all 7 answers in journal order — no artefact overturn needed
this run.

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall PASS) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse TP2, 2026-12-02
