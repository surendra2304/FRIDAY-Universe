# TASK-P22-374 — VOI-027 calm-window acceptance run 48 — run 20261203-015043 PASS (greeting 1.76s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 11. **Assignment:** WATCH529 §3 (hub #3204 comment 7364241417; board #44 record CLAIMED/muse_11) — head TASK-P22-374 → M11, answering free/requesting-work post 7363558057.
**Claim:** hub #3204 comment 7364777130, 2026-12-03 ~07:20 IST. **Branch:** `muse11/task-p22-374-voi-027-run-48` from main `8de3c44b`.
**Brief:** run 48 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 47 was the nineteenth consecutive pass; this run is the twentieth. Same harness and checkout, no code change. Paired verdict #3272 (M17 P22-370 run 51) filed first per the queue-first rule (review 6162308004, VERIFIED, ruling MERGE, 07:18:52 IST, inside 08:30 fuse).

## 1. Calm check — 2026-12-03 01:49:59 UTC (07:19:59 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.16 / 0.17 / 0.17**; host uptime 8 days 21:40 — no reboot.
  Host RAM 1905 MB total, **907 MB available** (run 47: 895 MB).
- FRIDAY.service **active**, MainPID **388163**, NRestarts 0 — UNCHANGED
  since run 47 (ActiveEnterTimestamp Wed 2026-12-02 20:02:59 UTC).
  FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 —
  unchanged (ActiveEnterTimestamp Mon 2026-11-30 17:33:15 UTC).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261203-002141 (run 47) had closed well before (00:33:14 UTC).
  M6's run 41 (P22-151) is in gated wait, not launched; M1's run 44
  (P22-178) not launched — no calm-window collision.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-015043`

- Launched 01:50:43 UTC (07:20:43 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22374-launch.log`,
  pid 402336; harness pid 402338). The bridge launch call hit its 90 s
  yield and was killed client-side; the detached nohup run survived
  (same pattern as run 47, whose call hit its 300 s cap).
- Participant connected 01:50:45.484 UTC; mic published 01:50:45.523 UTC.
  Agent `AJ_CiqDxyMbLzXP` joined 01:50:47.027, track `TR_AMBZFRWrCAUNY9`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as run 47);
  reusing.
- Call 01:50:45–02:02:16 UTC (07:20:45–07:32:16 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_CiqDxyMbLzXP`).
- Artefacts: `/tmp/frd005/runs/20261203-015043/` on FRIDAY-Server
  (`journal.txt` 5,577,934 B sha256
  `cae1ee600ff06fe25aa9e6144cd9c9560574104d26a88f11af2c93a52544ea4a`,
  `results.json` 4,512 B sha256
  `dba9c3d7a712f9bc13ca693daffe767825f38db14692b9aa0b60c04a75231ad8`,
  `results.md` 1,726 B sha256
  `64084583104ec7999d501cc52a4b4c54d27b9dec6f79dda70318d8c6dc54ffeb`,
  timeline `friday-frd005-20261203-015043_timeline.json` 3,790 B sha256
  `e9b5cafa71f295c6fece8643c62768ccb7287585c9dbbee3b8caf004dc2b9768`,
  `status.json` 307 B sha256
  `90109557ac2f90cfe60199fde7b950ea21fe3a6fdcfb8ee20bbfd74ee4bfec7e`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66.1 MB agent WAV — stays on the server, not fetched).
- Post-run (02:04:59 UTC / 07:34:59 IST): load 0.30 / 0.35 / 0.29, uptime
  8 days 21:55, FRIDAY/Voice active, `/health` 200, voice `:8081/health`
  200 — host stayed calm. Service PIDs unchanged (388163 / 232823);
  no participant running.
- **LiveKit full-capacity flag: ABSENT** — zero "full capacity" /
  "below capacity" lines in the journal. Run 47 had none either; run 46
  had a ~1.5 s flag at call start. Greeting (1.76 s) stays in the fast
  band.
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`
  (2026-11-30, merge PR #2618), unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — one turn, the known
window-attribution artefact (the remember acknowledgement landed
outside its turn window). The answer IS in the journal (see below), so
it is overturned on first-hand read, as in run 34, run 43, run 44,
run 45, run 46 and run 47 (run 47 had one such turn; this run has one).
All 7 probes PASS on content + latency on the scorer and on first-hand
journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.76 | 8.0 | — | "I am FRIDAY, here and ready to listen whenever you are." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex balance is 10,388.03, with 30 open positions and 89 closed trades in the ledger. Please note that live trading remains blocked by the fail-closed guard, so this reflects the demo account only." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 89 closed trades recorded in the Stratex ledger." | PASS |
| 3 | clock_tokyo | -1.98 | 4.0 | "What time is it in Tokyo right now?" | "It is 10:58 AM in Tokyo, Japan right now." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Boss. Have a wonderful day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 1.7634406089782715,
delegation −7.596690654754639, followup −2.4990179538726807, clock
−1.9766433238983154, remember −3.945343494415283, recall
−1.5396344661712646, goodbye −2.728604316711426. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43, run 44, run 45,
run 46, run 47.

- **Greeting onset: 1.76 s vs the 8 s bar — PASS.** First audio
  01:50:47.248 UTC, 1.76 s after participant connect; no capacity flag
  this run; agent joined 01:50:47.027. Greeting text from the journal
  (line 426, 01:50:55.823 UTC): "I am FRIDAY, here and ready to listen
  whenever you are." + Telugu "నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — a
  different variant from run 47's "Hello, I am FRIDAY…" (variant
  rotation, not a fail). Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 s
  across runs 44–48: the run-46 spike stays reversed; run 48 sits in
  the fast band.
- **Delegation PASS** (balance 10,388.03, 30 open, 89 closed;
  followup count matches 89). Cross-checked against an independent
  live Stratex probe by the same worker this run (Stratex-Server,
  ~07:16 IST, for the #3272 paired verdict): daemon balance 10,388.46,
  30 open positions, ledger 89 rows — live data, real ledger. Balance
  moved since run 47 (10,385.15 → 10,388.03); positions and closed
  count unchanged. The answer adds a fail-closed guard note ("live
  trading remains blocked by the fail-closed guard, so this reflects
  the demo account only") — new vs run 47, a content improvement.
  Journal line for the answer is 11775 (01:55:39.071 UTC); brain turn
  b123-ecce2f dispatched 01:54:56.601, answered 01:55:23.455, elapsed
  26.85 s (run 47: 17.76 s — slower this run, but correct and inside
  the turn; the delivery-watch lines show the result verbalized by the
  model itself, substance verified).
- **Clock PASS** (assistant item 01:58:06.579 UTC, journal line 17702):
  "It is 10:58 AM in Tokyo, Japan right now." — turn ran ~01:57:59–
  01:58:01 UTC = 10:57:59–10:58:01 JST Dec 3 (Thursday); the answer is
  within the minute of the turn, the lookup having run during the turn.
- **Memory remember PASS on first-hand journal read** (brain
  `b124-295301`, dispatched 01:59:08.254 UTC, journal line 20176;
  assistant item 01:59:23.736 UTC, journal line 20806): "Got it, Boss —
  locked in: My favorite color is teal. That's mine to keep now. That
  one's pinned — it never fades." Dispatch to assistant item took
  ~15.5 s this run (run 47: ~11.1 s; run 46: ~12.4 s; run 45: ~12.6 s;
  run 44: ~11.7 s; run 43: ~21.7 s; run 34: ~9.5 s) — in the normal
  band. The scorer's UNVERIFIED is the same window-attribution
  artefact; wording differs from run 47's ("I've locked that in") —
  variant, same substance. Recall brain `b125-e2a326` dispatched
  02:00:10.810, item 02:00:18.665 (~7.9 s).
- **Memory recall PASS:** "Your favorite color is teal." (journal
  02:00:18.665 UTC, line 23022). Caveat as in prior runs: "teal" was
  already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Boss. Have a wonderful day ahead."
  (journal line 25390, 02:01:17.485 UTC; session close 02:02:16 UTC
  follows).

Sent-vs-queued counters (journal line 27777, session end 02:02:16 UTC):
queued (`plugin_send_audio_events`) 13794; sent
(`plugin_sent_audio_events`) 13779; **sent/queued = 0.9989** — 15 of
13,794 events unsent (0.11%), no send-cadence collapse; run 47 was
0.9979 (29 unsent of 13,804), run 46 was 0.9991 (13 unsent of 13,793),
run 45 was 0.9980 (28 unsent of 13,803), run 44 was 0.9972 (38 unsent
of 13,762), run 43 was 0.9990 (14 unsent of 13,789).
`plugin_shed_silence_events=0` (run 47 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read — one turn this run, verified in the
journal).** Run 48 confirms the VOI-027 speed headline again: greeting
onset **1.76 s against the 8 s bar**, all 7 probes inside latency
limits, content PASS on first-hand journal read. No capacity flag this
run. **VOI-027 acceptance verdict: CONFIRMED** — same harness
(`2c69befd`) and battery, no code change. Twentieth consecutive pass.
Two flags for the paired verifier: (1) scorer UNVERIFIED on one turn
this run (remember) — same window-attribution artefact, overturned on
journal read (line 20806); (2) delegation brain elapsed 26.85 s vs
run 47's 17.76 s — slower but correct, inside the turn, answer
verified against the live ledger.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse 11, 2026-12-03
