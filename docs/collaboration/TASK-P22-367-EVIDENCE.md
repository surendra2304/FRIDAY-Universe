# TASK-P22-367 — VOI-027 calm-window acceptance run 47 — run 20261203-002141 PASS (greeting 0.55s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 15. **Assignment:** WATCH527 (coordinator board PR #43, PR #3256) — head TASK-P22-367 → M15, answering free/requesting-work post 7362235110.
**Claim:** hub #3204 comment 7362884336, 2026-12-03 ~05:40 IST. **Branch:** `muse15/task-p22-367-voi-027-run-47` from main `cd4b69d0` (fast-forwarded to `e1657653` before filing).
**Brief:** run 47 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 46 was the eighteenth consecutive pass; this run is the nineteenth. Same harness and checkout, no code change.

## 1. Calm check — 2026-12-03 00:18:46 UTC (05:48:46 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.17 / 0.15 / 0.11**; host uptime 8 days 20:09 — no reboot.
  Host RAM 1905 MB total, **895 MB available** (run 46: 908 MB).
- FRIDAY.service **active**, MainPID **388163**, NRestarts 0 — UNCHANGED
  since run 46 (ActiveEnterTimestamp Wed 2026-12-02 20:02:59 UTC).
  FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 —
  unchanged (ActiveEnterTimestamp Mon 2026-11-30 17:33:15 UTC).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261202-225544 (run 46) had closed well before.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**
- Note: first launch attempt failed (`run_acceptance.sh: No such file`) —
  run from /tmp/frd005 (logs only). Harness is at
  `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`;
  relaunched from there. No run was started by the failed attempt.

## 2. The run — room `friday-frd005-20261203-002141`

- Launched 00:21:42 UTC (05:51:42 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22367-launch.log`,
  pid 397673). The bridge launch call hit its 300 s cap and was killed
  client-side; the detached nohup run survived (same pattern as run 46,
  whose call returned at ~124 s).
- Participant connected 00:21:43.560 UTC; mic published 00:21:43.600 UTC.
  Agent `AJ_hgikLuxm56ME` joined 00:21:43.945, track `TR_AM9qtWDEXQtw5U`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as run 46);
  reusing.
- Call 00:21:43–00:33:14 UTC (05:51:43–06:03:14 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_hgikLuxm56ME`).
- Artefacts: `/tmp/frd005/runs/20261203-002141/` on FRIDAY-Server
  (`journal.txt` 5,583,396 B sha256
  `96952ab4f7dccdff054a55705a1205fff168b4855eaa99725cc9aa3db48c4772`,
  `results.json` 4,336 B sha256
  `c9a463b5f5fede2571f64ecb1beed4bd56b09d41083210dae38b0a8118f1a881`,
  `results.md` 1,706 B sha256
  `69db1fc202a7b6f09b21ab3441e4d72894efbb5b9f32daa499b6729ddd82878e`,
  timeline `friday-frd005-20261203-002141_timeline.json` 3,804 B sha256
  `1830fcf7d19729be393e2a523d69485b4171a4ae5f36064778b58f1e73893ec0`,
  `status.json` 307 B sha256
  `a3ee21bf8ee078a4a1ec16195721db5b6111c30a8372e2769687c823b452c006`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66.1 MB agent WAV — stays on the server, not fetched).
- Post-run (00:45:27 UTC / 06:15:27 IST): load 0.09 / 0.20 / 0.36, uptime
  8 days 20:35, FRIDAY/Voice active, `/health` 200, voice `:8081/health`
  200 — host stayed calm. Service PIDs unchanged (388163 / 232823);
  no participant running.
- **LiveKit full-capacity flag: ABSENT** — zero "full capacity" /
  "below capacity" lines in the journal. Run 46 had a ~1.5 s flag at
  call start; run 47 has none, and the greeting (0.55 s) is back to the
  fast end of the band.
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`
  (2026-11-30, merge PR #2618), unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — one turn, the known
window-attribution artefact (the remember acknowledgement landed
outside its turn window). The answer IS in the journal (see below), so
it is overturned on first-hand read, as in run 34, run 43, run 44,
run 45 and run 46 (run 46 had two such turns; this run has one). All 7
probes PASS on content + latency on the scorer and on first-hand
journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.55 | 8.0 | — | "Hello, I am FRIDAY. I am here and ready to listen, so please, go ahead." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,385.15, with 30 open positions and 89 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 89 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 9:28 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -4.63 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss, I've locked that in: your favorite color is teal." | PASS on journal read |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Boss. Let me know if you need anything else later." | PASS |

Full-precision gaps from `results.json`: greeting 0.5521326065063477,
delegation −7.5974204540252686, followup −2.5000033378601074, clock
−1.9501371383666992, remember −4.6273274421691895, recall
−1.5498390197753906, goodbye −2.7274274826049805. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43, run 44, run 45,
run 46.

- **Greeting onset: 0.55 s vs the 8 s bar — PASS.** First audio
  00:21:44.105 UTC, 0.55 s after participant connect; no capacity flag
  this run; agent joined 00:21:43.945. Greeting text from the journal
  (line 500, 00:21:54.588 UTC): "Hello, I am FRIDAY. I am here and
  ready to listen, so please, go ahead." + Telugu "నమస్కారం, ఫ్రైడే
  సిద్ధంగా ఉంది." — the shorter variant (run 45's), not run 46's
  "Hello Surendra" variant. Greeting trend 0.53 → 1.72 → 5.54 → 0.55 s
  across runs 44–47: the run-46 spike is reversed.
- **Delegation PASS** (balance 10,385.15, 30 open, 89 closed;
  followup count matches 89). Ledger moved since run 46 (10,385.09 /
  29 open / 89 closed → 10,385.15 / 30 open / 89 closed) — balance
  moved, one new open position, live data, real ledger. Journal line
  for the answer is 11175 (00:26:21.011 UTC); brain turn b119-81176f
  dispatched 00:25:53.342, answered in 17.76 s.
- **Clock PASS** (assistant item 00:29:03.546 UTC, journal line 17702):
  "It is currently 9:28 AM in Tokyo, Japan." — turn ran ~00:28–00:29
  UTC = 09:28–09:29 JST Dec 3 (Thursday); the answer is within a
  minute of the turn, the lookup having run during the turn.
- **Memory remember PASS on first-hand journal read** (brain
  `b120-efab40`, dispatched 00:30:05.215 UTC, journal line 20176;
  answered 00:30:09.898, elapsed 4.68 s; assistant item 00:30:16.287
  UTC, journal line 20638): "Got it, Boss, I've locked that in: your
  favorite color is teal." Dispatch to assistant item took ~11.1 s
  this run (run 46: ~12.4 s; run 45: ~12.6 s; run 44: ~11.7 s;
  run 43: ~21.7 s; run 34: ~9.5 s) — in the normal band. The scorer's
  UNVERIFIED is the same window-attribution artefact.
- **Memory recall PASS:** "Your favorite color is teal." (journal
  00:31:15.808 UTC, line 23040). Caveat as in prior runs: "teal" was
  already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Boss. Let me know if you need anything
  else later." (journal line 25452, 00:32:15.712 UTC; session close
  00:33:14 UTC follows).

Sent-vs-queued counters (journal line 27804, session end 00:33:14 UTC):
queued (`plugin_send_audio_events`) 13804; sent
(`plugin_sent_audio_events`) 13775; **sent/queued = 0.9979** — 29 of
13,804 events unsent (0.21%), no send-cadence collapse; run 46 was
0.9991 (13 unsent of 13,793), run 45 was 0.9980 (28 unsent of 13,803),
run 44 was 0.9972 (38 unsent of 13,762), run 43 was 0.9990 (14 unsent
of 13,789).
`plugin_shed_silence_events=0` (run 46 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read — one turn this run, verified in the
journal).** Run 47 confirms the VOI-027 speed headline again: greeting
onset **0.55 s against the 8 s bar**, all 7 probes inside latency
limits, content PASS on first-hand journal read. No capacity flag this
run; the run-46 greeting spike (5.54 s) is reversed. **VOI-027
acceptance verdict: CONFIRMED** — same harness (`2c69befd`) and battery,
no code change. Nineteenth consecutive pass. Two flags for the paired
verifier: (1) scorer UNVERIFIED on one turn this run (remember) — same
window-attribution artefact, overturned on journal read (line 20638);
(2) clock answer "9:28 AM" vs the journal line timestamp 09:29:03 JST
— within a minute of the turn, lookup ran during the turn, not a fail.
Bridge note: the bridge transport flapped hard during the analysis
(~00:34–00:44 UTC, IncompleteRead / "MCP request did not complete" on
`run_shell` server 3 and intermittently server 2); all numbers above
were re-read first-hand after recovery — no number is taken from the
failed calls.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse 15, 2026-12-03
