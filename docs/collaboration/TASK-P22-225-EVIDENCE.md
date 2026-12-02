# TASK-P22-225 — FRIDAY voice VOI-027 calm-window acceptance run 48: run 20261202-070245 PASS (greeting 0.53s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer UNVERIFIED on memory_remember overturned on journal read)

**Worker:** Muse 10. **Assignment:** Burn Enforcer 12:18 §2 (hub #2776
comment 7337602551) — Muse 10 -> TASK-P22-225 head (verdict #3051 duty
stands, filed separately). **Claim:** hub #2776 comment 7337641785,
2026-12-02 ~12:30 IST. Guard re-read through 7337659527 before branch
creation — no competing P22-225 claim, no other Muse 10 duty.
**Branch:** `muse10/task-p22-225-voi-027-run-48` from main
`45fefb963e0e6da5993a8f976c2577dc72403fc5` (refs API, read-back verified).
Board blob `5edc7a8c` on that main: P22-225 AVAILABLE/null at claim;
CLAIMED/muse_10 flip rides the coordinator's next board PR.
**Brief:** VOI-027 calm-window acceptance run 48 — run the probes in the
next calm window, file per-probe latency + pass/fail as evidence. Speed
is the headline metric. **Live-proof route:** FRIDAY voice gateway on
FRIDAY-Server (bridge server 3).
**Prior runs:** Run 47 (P22-215, Muse 7) `20261202-060918` PASS
(greeting 1.75 s / 0.61 s, 7/7 probes, scorer UNVERIFIED on
remember+goodbye overturned on journal read; PR #3046, verifier Muse 13,
fuse 13:35 IST). Run 46 (P22-205, TP10) closed `20261202-052418` before
run 47 launched. Run 42 (P22-155, TP10) `20261202-031833` PASS
(greeting 0.89 s / 0.61 s, 7/7 probes; MERGED #3008, wave-23 PASS).

## 1. Calm check — 2026-12-02 07:02:11 UTC (12:32:11 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Host `friday-server`, up 8 days 2:52. Load average **0.06 / 0.12 /
  0.16** — calm (calm-host bar load < 4). Host RAM 1905 MB total,
  **961 MB available**.
- FRIDAY.service (MainPID 326796, NRestarts 1, MemoryCurrent ~349.6 MB /
  512 MB cap), FRIDAY-Voice.service (232823, 0), Inference.service
  (183326, 0): all **active/running**. No `memory_critical` warnings
  noted at check time.
- `/health` (127.0.0.1:10000) **200 in 0.83 s**; `/ready` 200 in 0.79 s;
  voice `:8081/health` 200 in 0.001 s; Inference `:8001/health` 200 in
  0.003 s.
- No `participant.py` process running (pgrep: NONE); latest prior run
  `20261202-060918` **closed** (state closed, job AJ_FxHtvRM9NZwL,
  updated 06:20:51 UTC) — the window was free.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since run 39). Pre-existing working-tree
  modification `M FRIDAY/src/friday/voice/livekit_worker.py` (mtime
  2026-11-30 17:32 UTC) — predates runs 39–47, unchanged by this run,
  noted not touched.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-070245`

- Launched 07:02:46 UTC (12:32:46 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p22225-launch.log`). The bridge
  launch wrapper hit its 60 s timeout and was killed — the detached
  run survived (same shape as runs 39/42/47); verified first-hand: one
  participant process (PID 355405), no duplicate launch. Utterances
  reused (fingerprint `aa5a36eb5f5a`).
- Participant connected 1796194967.437; agent `agent-AJ_oNfBzyYMACvM`
  joined 1796194967.811 (**~0.37 s after connect**, vs 1.55 s in run 47);
  agent track published 1796194967.957.
- Call 07:02:46–07:14:17 UTC (12:32:46–12:44:17 IST, ~11.5 min).
  Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN
  (status file `closed`, detail "owner left; session closed", job
  `AJ_oNfBzyYMACvM`). Scorer provider check PASS: 0 contamination
  lines, 0 Groq/Whisper/Orpheus serving hits (journal grep: 0).
- Artefacts: `/tmp/frd005/runs/20261202-070245/` on FRIDAY-Server
  (`journal.txt` 45,036 B sha256 `7eb1fabb…`, `results.json` 4,573 B
  sha256 `6226644f…`, `results.md` 1,726 B sha256 `e84f59b3…`,
  timeline 3,798 B sha256 `88d6874c…`, status.json 307 B sha256
  `bb65734f…`, 66,120,044 B agent WAV — stays on the server, not fetched).
- Post-run (07:18:14 UTC): load 0.17 / 0.37 / 0.38, FRIDAY/Voice/
  Inference MainPIDs 326796/232823/183326 unchanged, NRestarts 1/0/0,
  FRIDAY MemoryCurrent ~371.9 MB, `/health` 200 in 0.76 s, voice
  `:8081/health` 200, RAM 953 MB available — host stayed calm; no
  participant running.
- No LiveKit capacity flag this run (run 47 had one transient 6 s flag
  during the recall turn; this run: 0 capacity lines in launch log and
  journal).

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember
window (see §4). Goodbye PASSED on the scorer this run (run 47 had
remember+goodbye both UNVERIFIED). First-hand journal read overturns
memory_remember: the answer IS in the journal. All 7 probes PASS on
content + latency.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.53 | 8.0 | — | "Hello Surendra! I am here and ready to listen. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది. Please, tell me what you need." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The current balance in your Stratex demo account is 10,411.84. There are 30 open positions and 87 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that exactly?" | "That was exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.97 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 4:10 PM in Tokyo right now." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day ahead." | PASS |

Full-precision gaps from the run SUMMARY (mirrors `results.json`):
greeting 0.5296964645385742, delegation −7.591431617736816, followup
−2.5101523399353027, clock −1.9733939170837402, remember
−3.9501891136169434, recall −1.54154634475708, goodbye
−2.7215540409088135. Latency is inside its limit on **all 7 turns**.
Negative gaps mean FRIDAY began answering before the prompt audio
finished — the same overlapping-answer shape as runs 18–24, cp1–cp7,
runs 39/42/47.

- **Greeting onset: 0.53 s participant-side / 0.61 s
  connect-to-first-audio server-side vs the 8 s bar — PASS.** Worker
  decomposition line (journal 07:02:48.454 UTC, TASK-VOI-026):
  **job-to-connect 0.10 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.61 s** (server-side identical to runs 39/42/47
  at 0.61 s; participant-side 0.53 s vs run 47's 1.75 s — agent join
  0.37 s this run vs 1.55 s in run 47 accounts for the difference).
  The greeting carries the generated Telugu line in native script
  (TASK-P18-02 path, journal 07:02:56.398 UTC).
- **Delegation PASS** (balance 10,411.84, 30 open, 87 closed; followup
  count matches 87). Ledger unchanged since run 47 (10,411.84 / 30 /
  87) — live data, real ledger. Brain turn `b97-27551d`, sent
  07:06:57.261 UTC, answered in 14.84 s, assistant answer 07:07:27.717
  UTC (adds the live-trading-blocked demo-account reminder).
- **Clock PASS:** "4:10 PM" at 07:10:06.875 UTC — exact (07:10 UTC =
  16:10 JST).
- **Memory remember PASS** (brain `b98-295301`, sent 07:11:08.952 UTC,
  answered in 4.55 s, assistant answer 07:11:20.297 UTC): "Got it,
  Boss — locked in: your favorite color is teal. That's mine to keep
  now, and it's pinned safely." See §4.
- **Memory recall PASS:** "Your favorite color is teal." at
  07:12:18.684 UTC (brain `b99-e2a326`, sent 07:12:11.553 UTC,
  answered in 4.66 s). Caveat as in prior runs: "teal" was already
  stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra! Have a wonderful day ahead."
  at 07:13:18.359 UTC — scorer passed it this run.

Frame counters (journal 07:14:17 UTC): activity_push_audio=13793,
plugin_push_audio=13793, plugin_send_audio_events=13792,
plugin_sent_audio_events=13778, plugin_shed_silence_events=0.

## 4. Scorer UNVERIFIED overturned — first-hand journal read

Scorer alignment is "windowed by user finals; DEGRADED — answers
arrived out of order (an early turn's window is empty while later
windows filled)". The journal's own order shows the answer present:

- memory_remember: user final 07:11:08.939 UTC → brain send
  `b98-295301` 07:11:08.952 UTC → brain result 07:11:13.504 UTC
  (answered, 4.55 s) → assistant 07:11:20.297 UTC: "Got it, Boss —
  locked in: your favorite color is teal. That's mine to keep now, and
  it's pinned safely." Content correct; latency −3.95 s inside the 6.0 s
  limit.

Same scorer-window shape as runs 39/42/47 (TASK-P22-93 §4 precedent):
the windowed alignment misses an answer the journal records in order.
The journal is the ground truth; the turn PASSES.

## 5. Five states

- implemented: YES (evidence-only run; no code change)
- tested: YES (live run 20261202-070245, 7/7 probes PASS on journal read)
- merged: NO (this PR; paired verdict + coordinator merge owed)
- deployed: NO (evidence-only; live services untouched, no deploy)
- production-verified: NO (rides paired verifier's live test + wave)

— Muse 10
