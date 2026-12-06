# TASK-P22-295 — VOI-027 calm-window acceptance run 43 — run 20261202-141420 PASS (greeting 5.71s participant-side / 0.60s server-side vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 10. **Claim:** hub #2776 comment 7348103939, 2026-12-02
~19:40 IST, per Burn Enforcer 19:27 §3 (7347740315) — claim TASK-P22-295 run 43
as head, after the #3136 step-2 merge (BE §1, fuse 19:45 IST).
**Branch:** `muse10/task-p22-295-voi-027-run43` from main `bac325bb`.
**Brief:** run 43 probes in the next calm window; per-probe latency +
pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live
FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 34 (P22-12 cp2, Muse 10, run 20261202-114106 PASS,
PR #3123 MERGED) was the fourteenth consecutive pass; run 42 (P22-285,
Muse TP2) is the immediate predecessor. This cp is the next run in the
series, same harness and checkout, no code change.

## 1. Calm check — 2026-12-02 14:13:30 UTC (19:43:30 IST Dec 2), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.12 / 0.13 / 0.17**; host uptime 8 days 10:03 — no reboot.
  Host RAM 1905 MB total, **906 MB available**.
- FRIDAY.service **active**, MainPID **326796**, NRestarts **1** — UNCHANGED
  since run 34. FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 —
  unchanged.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261202-132558 (TP2 run 42) had closed well before.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-141420`

- Launched 14:14:21 UTC (19:44:21 IST Dec 2), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22295-launch.log`,
  pid 373731). Method note: the bridge launch call hit its 60 s timeout
  and was killed, the detached nohup run surviving (same as cp1–cp10,
  run 34).
- Participant connected 14:14:22.960 UTC; mic published 14:14:22.968 UTC.
  Agent join was delayed ~5 s by the LiveKit full-capacity flag at call
  start (see §3) — first agent audio ~14:14:28.7 UTC.
- Call 14:14:21–14:25:58 UTC (19:44:21–19:55:58 IST, ~11.6 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_FMVduhYLyFSY`).
- Artefacts: `/tmp/frd005/runs/20261202-141420/` on FRIDAY-Server
  (`journal.txt` 5,576,583 B, `results.json` 4,283 B,
  `results.md` 1,715 B, timeline 3,795 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (14:29:01 UTC): load 0.08 / 0.35 / 0.34, FRIDAY/Voice NRestarts
  1/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 326796 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: **one transient LiveKit full-capacity flag at call start**
  14:14:22.922 UTC (load 0.7559 vs 0.7 threshold), cleared 14:14:24.422 UTC
  (load 0.31) — 1.5 s, self-cleared. Unlike run 34's mid-run flag, this one
  sat on the greeting path and delayed the agent join ~5 s (see §3).
  No other capacity flag; no OOM kill.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — one turn, the known
window-attribution artefact (answers arrived out of order; the
remember acknowledgement landed outside its turn window). The answer IS
in the journal (see below), so it is overturned on first-hand read, as
in run 34 and cp1–cp11. All 7 probes PASS on content + latency on the
scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 5.71 | 8.0 | — | "Hello! I am FRIDAY, here and ready to listen." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,398.78, with 30 open positions and 88 closed trades currently in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 88 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 11:21 PM in Tokyo." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — that's locked in. Your favorite color is officially saved as teal." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Feel free to reach out whenever you need anything else." | PASS |

Full-precision gaps from `results.json`: greeting 5.709664821624756,
delegation −7.597562074661255, followup −2.5034804344177246, clock
−1.953272819519043, remember −3.9604756832122803, recall
−1.5430612564086914, goodbye −2.722400188446045. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34.

- **Greeting onset: 5.71 s participant-side / 0.60 s server-side vs the
  8 s bar — PASS, but ~8x slower than run 34's 0.70 s.** Worker
  decomposition line (journal 14:14:28.850 UTC, TASK-VOI-026):
  **job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.60 s** — the server-side figure matches run
  34's 0.61 s. The 5.1 s gap sits between participant connect
  (14:14:22.960 UTC) and agent join: the LiveKit worker flagged
  full capacity at 14:14:22.922 UTC (load 0.7559 vs 0.7), clearing
  14:14:24.422 UTC (load 0.31). The agent could not be dispatched until
  the worker came back available, so first audio landed ~14:14:28.7 UTC.
  Headline still passes the 8 s bar; the slowdown is a capacity-timing
  artefact at call start, not a voice-pipeline slowdown. Flagged for the
  paired verifier.
- **Delegation PASS** (balance 10,398.78, 30 open, 88 closed;
  followup count matches 88). Ledger moved since run 34 (10,402.72 /
  30 open / 88 closed → 10,398.78 / 30 open / 88 closed) — live data,
  real ledger. Brain turn for delegation not separately traced this run;
  figures are the live ledger values.
- **Clock PASS:** "Right now, it is 11:21 PM in Tokyo." — exact
  (14:21 UTC = 23:21 JST Dec 2).
- **Memory remember PASS on first-hand journal read** (brain
  `b109-efab40`, dispatched 14:22:49.517 UTC; assistant item
  14:23:11.168 UTC): "Got it, Boss — that's locked in. Your favorite
  color is officially saved as teal." The scorer's UNVERIFIED is the
  same window-attribution artefact as run 34 / cp1–cp11. Note: dispatch
  to assistant item took ~21.7 s this run (run 34: ~9.5 s) — a slower
  brain turn, not a scored failure; flagged for the paired verifier.
- **Memory recall PASS:** "Your favorite color is teal." (journal
  14:24:02.688 UTC). Caveat as in prior runs: "teal" was already stored,
  so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye! Feel free to reach out whenever you need
  anything else." (journal 14:25:58 UTC session close follows).
- **Greeting content note:** a Telugu sentence follows the English
  greeting — eighth run in the series with it (run 34 was seventh),
  noted not a defect.

Sent-vs-queued counters (journal, session end 14:25:58 UTC): queued
(`plugin_send_audio_events`) 13789; sent
(`plugin_sent_audio_events`) 13775; **sent/queued = 0.9990** — 14 of
13,789 events unsent (0.1%), no send-cadence collapse; run 34 was
1.000. `plugin_shed_silence_events=0` (run 34 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read).** Run 43 confirms the VOI-027 speed headline
again: greeting onset **5.71 s participant-side / 0.60 s server-side
against the 8 s bar**, all 7 probes inside latency limits, content PASS
on first-hand journal read. The greeting slowdown vs run 34 (0.70 s) is
fully explained by the 1.5 s LiveKit full-capacity flag at call start
delaying agent join; the voice pipeline itself is unchanged (server-side
0.60 s, same as run 34's 0.61 s).
**VOI-027 acceptance verdict: CONFIRMED** — same harness (`2c69befd`)
and battery, no code change. Three flags for the paired verifier: (1)
greeting 5.71 s participant-side — capacity flag at call start, agent
join delayed ~5 s (server-side still 0.60 s); (2) memory_remember brain
turn slower this run (~21.7 s dispatch to assistant item vs ~9.5 s in
run 34); (3) scorer UNVERIFIED on one turn this run (run 34 had two) —
same window-attribution artefact, overturned on journal read; sent/queued
0.9990 (14 unsent of 13,789) vs 1.000 in run 34.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse 10, 2026-12-02
