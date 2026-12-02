# TASK-P22-215 — FRIDAY voice VOI-027 calm-window acceptance run 47: run 20261202-060918 PASS (greeting 1.75s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer UNVERIFIED on remember+goodbye overturned on journal read)

**Worker:** Muse 7. **Assignment:** Burn Enforcer 11:25 §3 (hub #2776
comment 7336372757) — Muse 7 -> TASK-P22-215 queue-next head.
**Claim:** hub #2776 comment 7336522218, 2026-12-02T06:00:06Z
(11:30:06 IST). Guard re-read through 7336629197 before branch creation —
no competing P22-215 claim, no other Muse 7 duty.
**Branch:** `muse7/task-p22-215-voi027-run-47` from main
`4237723598085ec7e735510600422674744a2147` (refs API, read-back verified).
Board blob `ccea6157` on that main: P22-215 AVAILABLE/null at claim;
CLAIMED/muse_7 flip rides the coordinator's next board PR (BE 11:25 §7).
**Brief:** VOI-027 calm-window acceptance run 47 — run the probes in the
next calm window, file per-probe latency + pass/fail as evidence. Speed
is the headline metric. **Live-proof route:** FRIDAY voice gateway on
FRIDAY-Server (bridge server 3).
**Prior runs:** TP10 TASK-P22-155 run 42 `20261202-031833` PASS
(greeting 0.89 s / 0.61 s, 7/7 probes, scorer UNVERIFIED on
remember+goodbye overturned on journal read; MERGED #3008, wave-23 PASS).
Run 46 (P22-205, TP10) closed `20261202-052418` before this launch —
the window was free. Muse 7's own VOI-047 run 29 PASS (greeting 5.77 s).

## 1. Calm check — 2026-12-02 06:06:26 UTC (11:36:26 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only. Re-checked 06:08:48
UTC immediately before launch (load 0.06/0.12/0.18, health 200 in
0.80 s, no participant, latest run closed).

- Host `friday-server`, up 8 days 1:56. Load average **0.10 / 0.15 /
  0.22** — calm (calm-host bar load < 4). Host RAM 1905 MB total,
  **957 MB available**.
- FRIDAY.service (MainPID 326796, NRestarts 1, MemoryCurrent 351 MB /
  512 MB cap), FRIDAY-Voice.service (232823, 0), Inference.service
  (183326, 0): all **active/running**. 3 `memory_critical` warnings in
  the prior 60 min on FRIDAY.service (P22-190 plateau pattern; headroom
  ~161 MB at check time) — noted, bars below still met.
- `/health` (127.0.0.1:10000) **200 in 0.80 s**; `/ready` 200 in 0.77 s;
  voice `:8081/health` 200 in 0.001 s.
- No `participant.py` process running (bracket-pattern pgrep: NONE);
  latest prior run `20261202-052418` **closed** (state closed, job
  AJ_8CKB5LnMqkSs, updated 05:35:50 UTC) — the window was free.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since run 39).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-060918`

- Launched 06:09:18 UTC (11:39:18 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2215-launch.log`). The bridge
  launch wrapper hit its 90 s timeout and was killed — the detached
  run survived (same shape as runs 39/42); verified first-hand: one
  participant process (PID 353034), no duplicate launch.
- Participant connected 1796191760.575; agent `agent-AJ_FxHtvRM9NZwL`
  joined 1796191762.127 (**~1.55 s after connect**); agent track
  published 1796191762.318.
- Call 06:09:20–06:20:51 UTC (11:39:20–11:50:51 IST, ~11.5 min).
  Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN
  (status file `closed`, detail "owner left; session closed", job
  `AJ_FxHtvRM9NZwL`). Scorer provider check PASS: 0 contamination
  lines, 0 Groq/Whisper/Orpheus serving hits (journal grep: 0).
- Artefacts: `/tmp/frd005/runs/20261202-060918/` on FRIDAY-Server
  (`journal.txt` 46,563 B sha256 `152213c0…`, `results.json` 3,930 B
  sha256 `a9b375d3…`, `results.md` 1,654 B sha256 `b4036e85…`,
  timeline 3,786 B sha256 `fdb7bd9e…`, status.json 307 B sha256
  `89352fc9…`, 66.1 MB agent WAV — stays on the server, not fetched).
- Post-run (06:21:09 UTC): load 0.87 / 0.76 / 0.52, FRIDAY/Voice/
  Inference MainPIDs 326796/232823/183326 unchanged, NRestarts 1/0/0,
  `/health` 200 in 0.75 s, voice `:8081/health` 200, RAM 952 MB
  available — host stayed calm; no participant running.
- One transient LiveKit capacity flag this run (run 42 had none):
  worker at full capacity 06:18:36 UTC (load 0.744 vs threshold 0.7),
  below capacity again 06:18:42 UTC — 6 s during the recall turn; the
  turn still answered (brain elapsed 4.71 s) and passed. Reported as
  observed; no verdict impact.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reasons are the memory_remember
and goodbye windows (see §4). First-hand journal read overturns both:
the answers ARE in the journal. All 7 probes PASS on content + latency.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.75 | 8.0 | — | "Hello! I'm FRIDAY, here and ready to listen whenever you are. Namaskaram, Friday siddhanga undi." | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The current balance is 10,411.84, with 30 open positions and 87 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that exactly?" | "There were exactly 87 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it? In Tokyo right now?" | "It is currently 3:16 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |

Full-precision gaps from `results.json`: greeting 1.75148606300354,
delegation −7.600532531738281, followup −2.51039981842041, clock
−1.9511313438415527, remember −3.9502508640289307, recall
−1.549860954284668, goodbye −2.72859787940979. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp7, runs 39/42.

- **Greeting onset: 1.75 s participant-side / 0.61 s
  connect-to-first-audio server-side vs the 8 s bar — PASS.** Worker
  decomposition line (journal 06:09:22.810 UTC, TASK-VOI-026):
  **job-to-connect 0.17 s, connect-to-key 0.00 s, key-to-participant
  0.01 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.61 s** (server-side identical to runs 39/42
  at 0.61 s; participant-side 1.75 s vs run 42's 0.89 s — agent join
  1.55 s this run vs 0.74 s in run 42 accounts for the difference).
  The greeting carries the generated Telugu line in transliteration
  (TASK-P18-02 path, journal 06:09:30.367 UTC).
- **Delegation PASS** (balance 10,411.84, 30 open, 87 closed; followup
  count matches 87). Ledger moved since run 42 (10,411.94 → 10,411.84;
  29 → 30 open, 87 closed unchanged) — live data, real ledger. Brain
  turn `b94-81176f`, sent 06:13:31.563 UTC, answered in 14.22 s,
  assistant answer 06:13:54.544 UTC.
- **Clock PASS:** "3:16 PM" at 06:16:41 UTC — exact (06:16 UTC =
  15:16 JST).
- **Memory remember PASS** (brain `b95-efab40`, sent 06:17:43.123 UTC,
  answered in 8.15 s, assistant answer 06:17:56.858 UTC): "Got it,
  Boss—locked in: my favorite color is teal. That's mine to keep
  now." See §4.
- **Memory recall PASS:** "Your favorite color is teal." at
  06:18:53.123 UTC (brain `b96-e2a326`, sent 06:18:45.719 UTC,
  answered in 4.71 s). Caveat as in prior runs: "teal" was already
  stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye! Have a productive day, and I'll be here
  whenever you need me." at 06:19:53.627 UTC. See §4.

Frame counters (journal 06:20:51 UTC): activity_push_audio=13790,
plugin_push_audio=13790, plugin_send_audio_events=13789,
plugin_sent_audio_events=13775, plugin_shed_silence_events=0.

## 4. Scorer UNVERIFIED overturned — first-hand journal read

Scorer alignment is "windowed by user finals; DEGRADED — answers
arrived out of order (an early turn's window is empty while later
windows filled)". The journal's own order shows every answer present:

- memory_remember: user final 06:17:43.114 UTC → brain send
  `b95-efab40` 06:17:43.123 UTC → assistant 06:17:56.858 UTC: "Got
  it, Boss—locked in: my favorite color is teal. That's mine to keep
  now." Content correct; latency −3.95 s inside the 6.0 s limit.
- goodbye: user final 06:19:53.615 UTC → assistant 06:19:53.627 UTC:
  "Goodbye! Have a productive day, and I'll be here whenever you need
  me." Content correct; latency −2.73 s inside the 4.0 s limit.

Same scorer-window shape as runs 39/42 (TASK-P22-93 §4 precedent):
the windowed alignment misses answers the journal records in order.
The journal is the ground truth; both turns PASS.

## 5. Five states

- implemented: YES (evidence-only run; no code change)
- tested: YES (live run 20261202-060918, 7/7 probes PASS on journal read)
- merged: NO (this PR; paired verdict + coordinator merge owed)
- deployed: NO (evidence-only; live services untouched, no deploy)
- production-verified: NO (rides paired verifier's live test + wave)

— Muse 7
