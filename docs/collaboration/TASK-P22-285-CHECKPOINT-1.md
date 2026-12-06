# TASK-P22-285 — FRIDAY voice VOI-027 calm-window acceptance run 42 — checkpoint 1: run 20261202-132558 PASS (greeting 1.04s vs 8s bar, 7/7 probes; scorer UNVERIFIED overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7346765892, 2026-12-02
18:52:09 IST, per WATCH503 §5 (7346423130) — claim TASK-P22-285 (VOI-027
run 42) as head, after #3132 verdict (filed VERIFIED 6151319701, 18:36:58
IST, inside 19:30 fuse).
**Branch:** `musetp2/task-p22-285-voi-027-calm-window-acceptance-run-42-cp1` from main `224f9e5b`.
**Brief:** run 42 probes in the next calm window; per-probe latency +
pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live
FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** TASK-P22-35 cp1–cp12 ALL MERGED (last #2933, merge
`df7ae428`); run 34 (TASK-P22-12) cp1 PR #2979 MERGED `f9ddb675`
(greeting 0.69 s participant-side, scorer UNVERIFIED on the known
artefact, overturned on journal read); run 41 (TASK-P22-151)
CLAIMED/muse_6.

## 1. Calm check — 2026-12-02 13:24:26 UTC (18:54:26 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.10 / 0.13 / 0.13**; host uptime 8 days 9:14.
  Host RAM 1905 MB total, **905 MB available**.
- FRIDAY.service **active**, MainPID **326796**, NRestarts **1** —
  unchanged since run 34 (no new OOM kill). FRIDAY-Voice.service active,
  MainPID 232823, NRestarts 0 — unchanged. Inference.service active,
  MainPID 183326, NRestarts 0 — unchanged.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
  The loopback `/health` 200 governs the calm bar, as in cp1–cp12.
- **No participant running** (pgrep matched only the bridge wrapper
  itself) — window free, launched at once. Latest prior run dir
  `20261202-114106` (17:11:06 IST) — no run in flight.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- Fleet note: S1 FRIDAY.service stopped + disabled 17:34:17 IST per the
  owner-order fleet sleep — server 3 (FRIDAY-Server) is the live home
  and is unaffected; this run is a server-3 live run.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-132558`

- Launched 13:25:58 UTC (18:55:58 IST Dec 2), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p22285-launch-cp1.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant
  connected 13:26:01.360 UTC, verified alive afterwards); same as
  cp2–cp10 and run 34.
- Participant connected 13:26:01.360 UTC; agent `agent-AJ_LhjxRggDJtvn`
  joined 13:26:01.900 (**~0.54 s after connect** — same as run 34 and
  cp12); agent track published 13:26:02.400.
- Call 13:26:00–13:37:31 UTC (18:56:00–19:07:31 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_LhjxRggDJtvn`).
- Artefacts: `/tmp/frd005/runs/20261202-132558/` on FRIDAY-Server
  (`journal.txt` 7,728,971 B / 38,507 lines, `results.json` 4,161 B,
  `results.md` 1,662 B, timeline 3,802 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched). Journal size note: the bulk
  is LiveKit frame logging (19,160 lines from the livekit logger); the
  scored artefacts (`results.json` / `results.md` / `status.json`) are
  the same shape as prior runs.
- Post-run (13:40:46 UTC): load 0.10 / 0.43 / 0.41, FRIDAY/Voice NRestarts
  1/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 326796 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: **no LiveKit full-capacity flags** (`grep -c capacity` on the
  journal: 0) — third run in a row with none (cp12, run 34, run 42);
  consistent with the fast 0.54 s agent join.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — two reasons, both the known
window-attribution artefact: memory_remember content UNVERIFIED and
goodbye content UNVERIFIED (no answer inside the turn's journal window;
answers arrived out of order). Both answers ARE in the journal (see
below), so this is the same artefact as cp1–cp11 and run 34 — run 42
has two empty windows where run 34 had one. All 7 probes PASS on content
+ latency on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.04 | 8.0 | — | "Hello! I'm FRIDAY, here and ready to listen. Please, tell me what you need today." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your Stratex balance is 10,402.68. There are 30 open positions, and the ledger shows 88 closed trades. Please note that live trading remains blocked by your fail-closed guard, so this is the demo account only." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 88 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 10:33 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: that your favorite color is teal.. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: no answer in window) — journal: "Goodbye! Have a wonderful day, and I'll be here whenever you need me again." | PASS on journal read |

Full-precision gaps from `results.json`: greeting 1.0409092903137207,
delegation −7.595849990844727, followup −2.500951051712036, clock
−1.9512310028076172, remember −3.950796127319336, recall
−1.541022777557373, goodbye −2.7205965518951416. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp12, run 34.

- **Greeting onset: 1.04 s participant-side vs the 8 s bar — PASS.**
  Worker decomposition line (journal 13:26:02.787 UTC, TASK-VOI-026):
  **job-to-connect 0.48 s, connect-to-key 0.00 s, key-to-participant
  0.01 s, participant-to-gate 0.31 s, gate LISTENING 0.00 s,
  connect-to-first-audio 0.62 s** — the server-side figure IS recorded
  this run (run 34's was absent). Participant-side 1.04 s is slower
  than run 34 (0.69 s) and cp12 (0.68 s) but well inside the bar and
  inside the series range (cp5 3.94 s, cp9 5.71 s). Agent join 0.54 s
  matches run 34 / cp12.
- **Delegation PASS** (balance 10,402.68, 30 open, 88 closed;
  followup count matches 88). Ledger moved since run 34 (10,412.30 / 29
  open / 87 closed → 10,402.68 / 30 open / 88 closed) — live data, real
  ledger. Brain turn `b105-81176f`, dispatched 13:30:11.517 UTC,
  answered in 17.89 s (13:30:29.404 UTC, reply 854 chars). The answer
  states the demo-only guard explicitly ("live trading remains blocked
  by your fail-closed guard, so this is the demo account only").
- **Clock PASS:** "It is currently 10:33 PM in Tokyo, Japan." — exact
  (13:33 UTC = 22:33 JST Dec 2).
- **Memory remember PASS on first-hand journal read** (brain `b106-fc0b83`,
  dispatched 13:34:23.156 UTC, answered in 3.55 s, 13:34:26.708 UTC):
  assistant item 13:34:34.975 UTC — "Got it, Boss — locked in: that your
  favorite color is teal.. That's mine to keep now. That one's pinned —
  it never fades." The scorer's UNVERIFIED is the window-attribution
  artefact (cp1–cp11, run 34), overturned on the journal as in those runs.
- **Memory recall PASS:** "Your favorite color is teal." (brain `b107-e2a326`,
  dispatched 13:35:29.825 UTC result, answered in 4.11 s; assistant item
  13:35:32.366 UTC). Caveat as in prior runs: "teal" was already stored,
  so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read:** "Goodbye! Have a wonderful
  day, and I'll be here whenever you need me again." (assistant item
  13:36:34.032 UTC). The scorer's UNVERIFIED is the same
  window-attribution artefact as memory_remember this run — the answer
  arrived after the scorer's goodbye window closed.
- **Greeting content note:** "Hello! I'm FRIDAY, here and ready to
  listen. Please, tell me what you need today." + Telugu sentence — the
  greeting does NOT name Surendra this run (run 34: "Hello Surendra!");
  the Telugu sentence follows as in cp8–cp12 and run 34. Noted, not a
  defect.

Sent-vs-queued counters (journal, session end 13:37:31.745 UTC): queued
(`plugin_send_audio_events`) 13,787; sent
(`plugin_sent_audio_events`) 13,773; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0` (run 34 also 0;
cp11's 75 shed did not repeat).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only).**
Run 42 confirms the VOI-027 speed headline holds a fourteenth time:
greeting onset **1.04 s participant-side / 0.62 s server-side against
the 8 s bar**, all 7 probes inside latency limits, content PASS on
first-hand journal read. Two flags for the paired verifier: (1) the
scorer is UNVERIFIED on TWO empty windows this run (memory_remember +
goodbye; run 34 had one) — both answers verified first-hand in the
journal with timestamps above; (2) greeting 1.04 s participant-side is
slower than run 34 (0.69 s) — still well inside the 8 s bar and the
series range, and the server-side 0.62 s is recorded this run.

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the known
artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse TP2, 2026-12-02
