# TASK-P22-12 — FRIDAY voice VOI-027 calm-window acceptance run 34 — checkpoint 2: run 20261202-114106 PASS (greeting 0.70s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read for both turns)

**Worker:** Muse 10. **Claim:** hub #2776 comment 7344215753, 2026-12-02
~17:10 IST, per Burn Enforcer 16:25 §1 (7343066567) + WATCH497 adoption —
claim TASK-P22-12 run 34 as head.
**Branch:** `muse10/task-p22-12-voi-027-run34` from main `a52b0fb0`.
**Brief:** run 34 probes in the next calm window; per-probe latency +
pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live
FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** TASK-P22-35 cp1–cp12 ALL MERGED; P22-12 cp1 (Muse TP2,
run 20261202-000445 PASS, PR #2979 MERGED) filed the first run-34 pass.
This cp2 is the independent confirmation run by a second worker in a fresh
calm window, same harness and checkout. Fourteenth consecutive pass in the
series.

## 1. Calm check — 2026-12-02 11:40:10 UTC (17:10:10 IST Dec 2), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.12 / 0.14 / 0.12**; host uptime 8 days 7:30 — no reboot.
  Host RAM 1905 MB total, **988 MB available** (was 859 MB at cp1).
- FRIDAY.service **active**, MainPID **326796**, NRestarts **1** — UNCHANGED
  since cp1 (same PID as after the 05:10:55 IST OOM kill + restart; no
  further OOM kill in the 3 h journal window — the one grep hit was the
  substring "oom" inside "room" in a token-request line, not a kill).
  FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 — unchanged.
  Inference.service active, MainPID 183326, NRestarts 0 — unchanged.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
  The loopback `/health` 200 governs the calm bar, as in cp1–cp12.
- **No participant running** — window free, launched at once (no
  first-in-time conflict this run; an earlier run 20261202-101213 had
  closed well before).
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-114106`

- Launched 11:41:07 UTC (17:11:07 IST Dec 2), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p2212-launch-cp2.log`).
  Method note: the first bridge launch call did not complete at the
  transport level — verified nothing launched (no log, no process) and
  retried; the retry call hit its 60 s timeout and was killed, the
  detached nohup run surviving (same as cp1–cp10).
- Participant connected 11:41:09.276 UTC; agent `agent-AJ_kDN876y4tjdx`
  joined 11:41:09.796 (**~0.52 s after connect** — as fast as cp12's
  0.54 s); agent track published 11:41:09.965.
- Call 11:41:07–11:52:39 UTC (17:11:07–17:22:39 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_kDN876y4tjdx`).
- Artefacts: `/tmp/frd005/runs/20261202-114106/` on FRIDAY-Server
  (`journal.txt` 2,494,990 B, `results.json` 5,431 B,
  `results.md` 1,806 B, timeline 3,798 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (11:55:50 UTC): load 0.11 / 0.42 / 0.35, FRIDAY/Voice NRestarts
  1/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 326796 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: **one transient LiveKit full-capacity flag** 11:46:45 UTC
  (load 0.7067 vs 0.7 threshold), cleared 11:46:46 UTC (load 0.55) —
  1.5 s, self-cleared, no turn failed; cp1 and cp12 had none. Flagged
  for the paired verifier.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — two turns, both the known
window-attribution artefact (answers arrived out of order; the
agent re-greets during the long silent gaps between turns, so three
greeting variants sit in the journal and the scorer's windows misalign).
Both answers ARE in the journal (see below), so both are overturned on
first-hand read, as in cp1–cp11. All 7 probes PASS on content + latency
on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.70 | 8.0 | — | "Hello, I am FRIDAY. I am here and ready to listen, so please go ahead." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The current Stratex balance is 10,402.72. There are 30 open positions, and 88 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 88 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | (scorer: no answer in window) — journal: "It's currently 8:48 PM in Tokyo, Japan." | PASS on journal read |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Boss. Let me know if you need anything else later." | PASS |

Full-precision gaps from `results.json`: greeting 0.6995368003845215,
delegation −7.59804630279541, followup −2.50238037109375, clock
−1.9525866508483887, remember −3.9517314434051514, recall
−1.5426311492919922, goodbye −2.7218141555786133. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp12.

- **Greeting onset: 0.70 s participant-side / 0.61 s server-side vs the
  8 s bar — PASS.** Worker decomposition line (journal 11:41:10.450 UTC,
  TASK-VOI-026): **job-to-connect 0.12 s, connect-to-key 0.00 s,
  key-to-participant 0.00 s, participant-to-gate 0.30 s, gate LISTENING
  after 0.00 s, connect-to-first-audio 0.61 s** — the server-side figure
  IS recorded this run (cp1's was absent), matching cp12's 0.60–0.61 s.
  Agent join 0.52 s is as fast as cp12.
- **Delegation PASS** (balance 10,402.72, 30 open, 88 closed;
  followup count matches 88). Ledger moved since cp1 (10,412.30 / 29 open /
  87 closed → 10,402.72 / 30 open / 88 closed) — live data, real ledger:
  the 87 → 88 closed step is the P22-242 run-36 fill (PR #3102 MERGED
  16:20:47 IST). Brain turn `b101-81176f`, dispatched 11:45:19.285 UTC.
- **Clock PASS on first-hand journal read:** "It's currently 8:48 PM in
  Tokyo, Japan." (journal 11:48:29.024 UTC) — exact (11:48 UTC = 20:48
  JST Dec 2). The scorer's UNVERIFIED is the window-attribution artefact
  (the answer landed 5 ms after the user item was added, outside the
  scorer's window).
- **Memory remember PASS on first-hand journal read** (brain `b102-efab40`,
  dispatched 11:49:30.831 UTC, answered in 3.58 s, 11:49:34.412 UTC):
  assistant item 11:49:40.344 UTC — "Got it, Boss — locked in: your
  favorite color is teal. That's mine to keep now." The scorer's
  UNVERIFIED is the same artefact as cp1–cp11.
- **Memory recall PASS:** "Your favorite color is teal." (journal
  11:50:39.657 UTC; brain `b103-efab40`/`b104-e2a326`). Caveat as in prior
  runs: "teal" was already stored, so this verifies the read path, not
  this run's write.
- **Goodbye PASS:** "Goodbye, Boss. Let me know if you need anything else
  later." (journal 11:51:40.589 UTC). Note: the agent re-greeted once
  more at 11:52:13 UTC ("Hello! I'm here and ready to listen whenever
  you are." + Telugu sentence) after the goodbye, before the session
  closed 11:52:39 UTC — post-goodbye re-greet, benign, flagged for the
  paired verifier.
- **Greeting content note:** a Telugu sentence follows the English greeting
  — seventh run in the series with it (cp8–cp12 first), noted not
  a defect.

Sent-vs-queued counters (journal, session end 11:52:39 UTC): queued
(`plugin_send_audio_events`) 625; sent
(`plugin_sent_audio_events`) 625; **sent/queued = 1.000** — no
send-cadence collapse; `plugin_shed_silence_events=0` (cp12 also 0;
cp11's 75 shed did not repeat).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read for both turns).** Run 34 confirms the VOI-027
speed headline a fourteenth consecutive time: greeting onset **0.70 s
participant-side / 0.61 s server-side against the 8 s bar**, all 7 probes
inside latency limits, content PASS on first-hand journal read.
**VOI-027 acceptance verdict: CONFIRMED** — second independent worker,
fresh calm window, same harness (`2c69befd`) and battery, no code change.
Three flags for the paired verifier: (1) one transient 1.5 s LiveKit
full-capacity flag mid-run (11:46:45 UTC, self-cleared, no impact); (2)
post-goodbye re-greet at 11:52:13 UTC; (3) scorer UNVERIFIED on two turns
this run (cp1 had one) — same window-attribution artefact, both
overturned on journal read.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse 10, 2026-12-02
