# TASK-P22-385 — VOI-027 calm-window acceptance run 49 — run 20261203-052029 PASS (greeting 0.70s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 8. **Assignment:** WATCH537 §4 (hub #3204 comment 7368173387; board #48 record CLAIMED/muse_8) — head TASK-P22-385 → M8, answering the BE 09:58 §4 re-slot of VYR-114 and the returning-chat re-claim rule.
**Claim:** hub #3204 comment 7368613483, 2026-12-03 ~10:50 IST. **Branch:** `muse8/task-p22-385-voi-027-run49` from main `76253686`.
**Brief:** run 49 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 48 was the twentieth consecutive pass (TASK-P22-374, M11, PR #3279 MERGED); this run is the twenty-first. Same harness and checkout, no code change. Run 48 evidence (`docs/collaboration/TASK-P22-374-EVIDENCE.md`) was read first-hand from main before the leg.

## 1. Calm check — 2026-12-03 05:18:30 UTC (10:48:30 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.14 / 0.17 / 0.17**; host uptime 9 days 1:08 — no reboot.
  Host RAM 1905 MB total, **962 MB available** (run 48: 907 MB).
- FRIDAY.service **active**, MainPID **388163**, NRestarts 0 — UNCHANGED
  since run 47/48 (same PID as run 48's check).
  FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 —
  unchanged (same PID as run 48's check).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261203-015043 (run 48) had closed well before (02:02 UTC).
  M6's run 41 (P22-151) is in gated wait, not launched; M003's run 44
  (P22-178) not launched (ruling asked, duplicate of P22-309) — no
  calm-window collision at launch.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-052029`

- Launched 05:20:29 UTC (10:50:29 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22385-launch.log`,
  pid 408558; harness pid not separately recorded). The bridge launch call
  hit its 60 s yield and was killed client-side; the detached nohup run
  survived (same pattern as run 48, whose call hit its 90 s yield).
- Participant connected 05:20:32.526 UTC; mic published 05:20:32.569 UTC.
  Agent `AJ_ww2m6UixkiMg` joined 05:20:33.069, track `TR_AMYwhzTYPAZno2`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47/48);
  reusing.
- Call 05:20:30–05:32:03 UTC (10:50:30–11:02:03 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_ww2m6UixkiMg`).
- Artefacts: `/tmp/frd005/runs/20261203-052029/` on FRIDAY-Server
  (`journal.txt` 5,588,457 B sha256
  `593a46281d79a679cff46706d3c3b7e4fad29ac41f1f4317b11669a58019bdd7`,
  `results.json` 4,080 B sha256
  `e8f4b159ca93774fb0fa3a7e31fb8f8d2a15d982f9b417595559561862e9d938`,
  `results.md` 1,699 B sha256
  `17f46feb2ddd6bfc28673bca556d49f4430699298201e7bf9be7debdcb6324e3`,
  timeline `friday-frd005-20261203-052029_timeline.json` 3,791 B sha256
  `c548b3c14f94b7c3c1330fcdc92ca1cfc0fd435f0b1b35176c825ca06e80c3bf`,
  `status.json` 307 B sha256
  `0b7072963afd311cb00874546560f3330165a4cf9361ed04a326b82ca5586575`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66.1 MB agent WAV — stays on the server, not fetched).
- Post-run (05:34:45 UTC / 11:04:45 IST): FRIDAY/Voice active,
  `/health` 200, voice `:8081/health` 200 — host stayed calm. Service
  PIDs unchanged (388163 / 232823); no participant running.
- **LiveKit full-capacity flag: PRESENT, twice, ~1.5 s each** — see §3
  note. Run 48 had none; run 46 had one ~1.5 s flag at call start.
  Greeting (0.70 s) stays in the fast band — the flags occurred later
  in the call and did not slow the greeting.
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`
  (2026-11-30, merge PR #2618), unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — two turns, the known
window-attribution artefact (the answers landed outside their turn
windows). Both answers ARE in the journal (see below), so both are
overturned on first-hand read, as in runs 34, 43, 44, 45, 46, 47 and 48
(run 48 had one such turn; this run has two). All 7 probes PASS on
content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.70 | 8.0 | — | "Hello Surendra, I'm here and ready to listen whenever you are." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Surendra, your Stratex balance is 10,372.82. You currently have 30 open positions, and there are 89 closed trades in your ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "That was exactly 89 closed trades recorded in your ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | (scorer: no answer in window) — journal: "It's currently 2:27 PM in Tokyo." | PASS on journal read |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: Your favorite color is teal. That's mine to keep now, and that one's pinned so it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra. Feel free to reach out whenever you need anything else." | PASS |

Full-precision gaps from `results.json`: greeting 0.7023847103118896,
delegation −7.596690654754639, followup −2.51 (results.md; full precision
in `results.json`),
clock −1.9511525630950928, remember −3.9496922492980957, recall
−1.541125774383545, goodbye −2.7206645011901855. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43, run 44, run 45,
run 46, run 47 and run 48.

- **Greeting onset: 0.70 s vs the 8 s bar — PASS.** First audio
  05:20:33.228 UTC, 0.70 s after participant connect; agent joined
  05:20:33.069. Greeting text from the journal
  (line 392, 05:20:40.946 UTC): "Hello Surendra, I'm here and ready to
  listen whenever you are." + Telugu "నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — a
  different variant from run 48's "I am FRIDAY, here and ready…" (variant
  rotation, not a fail). Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 →
  0.70 s across runs 44–49: the run-46 spike stays reversed; run 49 sits
  in the fast band.
- **Delegation PASS** (balance 10,372.82, 30 open, 89 closed;
  followup count matches 89). Balance moved since run 48 (10,388.03 →
  10,372.82, −15.21); positions and closed count unchanged. Journal line
  for the answer is 11868 (05:25:27.348 UTC). **Cross-check NOT verified
  this run** (see flag below): the Stratex daemon is inactive on
  Stratex-Server (verified first-hand), and the ledger files readable
  there do not hold the 89-row ledger (`paper_trade_ledger.jsonl`: 3
  rows; `active_trades.json`: empty; `oanda_demo_state.json`: stale
  2026-11-19). The deeper discovery was blocked by repeated bridge
  transport failures. The delegation figures are internally consistent
  and match run 48's counts; the balance move is consistent with
  mark-to-market on 30 open positions. The paired verifier should
  re-attempt the independent Stratex read.
- **Clock PASS on first-hand journal read** (assistant item 05:27:52.085
  UTC, journal line 17684): "It's currently 2:27 PM in Tokyo." — turn
  ran ~05:27:49–05:27:52 UTC = 14:27:49–14:27:52 JST Dec 3 (Thursday);
  the answer is within the minute of the turn. The scorer's UNVERIFIED
  is the same window-attribution artefact; the answer arrived 0.004 s
  after the user-final line, outside the scorer's window.
- **Memory remember PASS on first-hand journal read** (assistant item
  05:29:07.574 UTC, journal line 20726): "Got it, Boss — locked in: Your
  favorite color is teal. That's mine to keep now, and that one's pinned
  so it never fades." Dispatch to assistant item took ~13.4 s this run
  (run 48: ~15.5 s; run 47: ~11.1 s) — in the normal band. The scorer's
  UNVERIFIED is the same window-attribution artefact; wording differs
  from run 48's ("Got it, Boss — locked in: My favorite color is teal.
  That's mine to keep now. That one's pinned — it never fades.") — near
  identical, same substance.
- **Memory recall PASS:** "Your favorite color is teal." Caveat as in
  prior runs: "teal" was already stored, so this verifies the read path,
  not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra. Feel free to reach out whenever
  you need anything else." (session close 05:32:03 UTC follows).

Sent-vs-queued counters (journal line 27824, session end 05:32:03 UTC):
queued (`plugin_send_audio_events`) 13818; sent
(`plugin_sent_audio_events`) 13803; **sent/queued = 0.9989** — 15 of
13,818 events unsent (0.11%), no send-cadence collapse; run 48 was
0.9989 (15 unsent of 13,794), run 47 was 0.9979 (29 unsent of 13,804),
run 46 was 0.9991 (13 unsent of 13,793).
`plugin_shed_silence_events=0` (run 48 also 0).

**Capacity flags (two, ~1.5 s each):** LiveKit worker "at full
capacity, marking as unavailable" at 05:28:18.012 UTC (load 0.775,
threshold 0.7) → "below capacity, marking as available" at 05:28:19.512
(load 0.542); and again at 05:29:22.552 (load 0.735) → 05:29:24.052
(load 0.500). Both recovered in ~1.5 s. The flags bracket the remember
turn; the greeting (0.70 s, before any flag) and all latencies stayed
inside limits. Same shape as run 46's single flag; run 48 had none.

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read — two turns this run, both verified in the
journal).** Run 49 confirms the VOI-027 speed headline again: greeting
onset **0.70 s against the 8 s bar**, all 7 probes inside latency
limits, content PASS on first-hand journal read. Two brief capacity
flags this run, both recovered in ~1.5 s. **VOI-027 acceptance verdict:
CONFIRMED** — same harness (`2c69befd`) and battery, no code change.
Twenty-first consecutive pass. Four flags for the paired verifier: (1)
scorer UNVERIFIED on two turns this run (clock, remember) — same
window-attribution artefact, overturned on journal read (lines 17684,
20726); (2) two LiveKit full-capacity flags (~1.5 s each, recovered);
(3) Stratex cross-check NOT verified this run (daemon inactive on
Stratex-Server; ledger source not located — re-attempt the independent
read); (4) TASK-P22-234 is a parallel VOI-027 run-49 record
(CLAIMED/muse_5 queue-next, M5 dark) — flagged to the coordinator in
the claim post (7368613483); run 49 has not passed under any record
yet, so this run stands.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict
owed)
