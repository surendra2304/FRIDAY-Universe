# TASK-P22-506 — VOI-027 calm-window acceptance run 58 — run 20261203-143732 PASS (greeting 0.71s vs 8s bar, 7/7 probes; scorer overall PASS — first clean scorer pass in the recent series)

**Worker:** Muse 8. **Assignment:** board #69 (live main `7b107969`; PR #3466 body + WORK_BOARD.yaml record: status CLAIMED, owner muse_8 — "Head M8 (WATCH560)", VOI-027 run 58, sequel of run 57 P22-495). WATCH560 §3 names no conflicting head for P22-506; §6 records no worker left free.
**Claim:** hub #3204 comment 7381643189, 2026-12-03 ~20:03 IST. **Branch:** `muse8/task-p22-506-voi-027-run58` from main `7b107969`.
**Brief:** run 58 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 49 was the twenty-first consecutive pass (TASK-P22-385, Muse 8, PR #3327 MERGED); run 54 (TASK-P22-467, Muse 8, PR #3413 MERGED) PASS on first-hand journal read (scorer FAIL overturned); run 56 (TASK-P22-487, Muse 8, PR #3435 MERGED) PASS on first-hand journal read (scorer overall FAIL on three turns, all overturned). Run 57 (P22-495, M13) COMPLETE posted (hub #3204 comment 7381352713, PR #3468 OPEN, verdict M18, fuse 21:00 IST) — its journal was not re-read first-hand here, so no cumulative consecutive-pass count is asserted beyond run 49's twenty-first (see §4).

## 1. Calm check — 2026-12-03 14:36:22 UTC (20:06:22 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.36 / 0.36 / 0.39**; host uptime 9 days 10:26 — no reboot.
  Host RAM 1905 MB total, **850 MB available** (run 56: 879 MB; run 54: 880 MB; run 49: 962 MB).
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0.
  FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0.
  (Same PIDs as runs 54 and 56 — no restart between runs.)
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261203-140928 status **closed** (updated 14:21:01 UTC) — M13's
  run 57 (room friday-frd005-20261203-140928, job AJ_Ds9sqnBXJRRS).
  No run_acceptance/participant.py process running at check time.
- Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8`
  (unchanged since run 34).
- Utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` — same as runs 47/48/49, 54 and 56.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-143732`

- Launched 14:37:32 UTC (20:07:32 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22506-launch.log`,
  pid 447187; harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`).
  The bridge launch call hit its 55 s yield and was killed client-side;
  the detached nohup run survived (same pattern as runs 54 and 56).
- Participant connected 14:37:34.414 UTC; mic published 14:37:34.454 UTC.
  Agent `AJ_7RhkGPr2moTm` joined 14:37:34.967, track `TR_AMKKW6ionRyYvn`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47/48/49,
  54 and 56); reusing.
- Call 14:37:34–14:49:05 UTC (20:07:34–20:19:05 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_7RhkGPr2moTm`).
- Artefacts: `/tmp/frd005/runs/20261203-143732/` on FRIDAY-Server
  (`journal.txt` 39,143 B / 154 lines sha256
  `105578763e380803aad42c1fdf0d1790b13a4bc7a6d63f10d8e85cdc834a4432`,
  `results.json` 4,137 B sha256
  `3b7fd13a303f21e5a2661cf2032bd9a31feaee07a277ef467f9f2b865907235c`,
  `results.md` 1,473 B sha256
  `3627c22bfe5c12e2805a2aa09bb18663e8d20db4be7b249b4812bb7aa9604a92`,
  timeline `friday-frd005-20261203-143732_timeline.json` 3,801 B,
  `status.json` 307 B,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66,126,764 B agent WAV — stays on the server, not fetched).
- Post-run (15:03:07 UTC / 20:33:07 IST): FRIDAY/Voice active,
  `/health` 200, voice `:8081/health` 200 — host stayed calm. Service
  PIDs unchanged (415957 / 415958); no participant running.
- **No LiveKit full-capacity flag this run** (run 56 had one ~1.5 s flag;
  run 54 had none; run 49 had two ~1.5 s flags).
- **Journal size note:** this run's `journal.txt` is 39,143 B /
  154 lines vs run 56's 39,685 B / 156 lines. The evidence needed for the
  verdict is complete first-hand: all 7 assistant items are present
  (14 journal lines = 7 items × plain + JSON formats), session close and
  frame counters present (lines 147–154). No turn depends on a missing line.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **PASS** — all 7 turns PASS on latency and content, no
reasons. First clean scorer PASS in the recent series (runs 54 and 56
both needed journal-read overturns). All 7 probes PASS on content +
latency on first-hand journal read as well.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.71 | 8.0 | — | "Hello, Surendra. I am here and ready to listen. How can I help you today?" + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The current Stratex balance is 10,370.07, with 30 open positions and 96 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 96 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 11:44 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Please remember this for me. My favorite color is teal." | "Got it, Boss — locked in: My favorite color is teal. That is mine to keep now. That one is pinned — it never fades." | PASS |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Boss. Have a wonderful day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 0.7070562839508057,
delegation −7.595189094543457, followup −2.4966132640838623,
clock −1.9551782608032227, remember −3.955556631088257, recall
−1.5456643104553223, goodbye −2.7155017852783203. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, runs 43–49, 54 and 56.

- **Greeting onset: 0.71 s vs the 8 s bar — PASS.** Timeline
  `greeting_done gap=0.7070562839508057`; journal lines 49–50,
  14:37:42.523 UTC. Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 →
  0.70 s across runs 44–49, 1.66 s in the 090501 run, **0.68 s** in run 54,
  0.68 s in run 55 (110825), **0.54 s** in run 56, **0.71 s** this run:
  the fast band holds.
- **Delegation PASS** (balance 10,370.07, 30 open, 96 closed;
  followup count matches 96). Balance moved since run 56
  (10,330.86 → 10,370.07); closed trades 96 and open positions 30
  unchanged (per FRIDAY's answers). Journal lines for the answer are
  67–68 (14:42:12.455 UTC); brain-bridge result elapsed 19.24 s
  (user-final 14:41:44.372 → send 14:41:44.379 → result 14:42:03.615).
  **Cross-check PARTIAL this run:** the closed-trade count **96 is
  verified first-hand** on Stratex-Server —
  `Stratex/state/fill_ledger.jsonl` holds exactly 96 rows, each with
  exit_time/exit_price (last row a P0-deploy smoke-test close, exit
  10:49 UTC today). Balance 10,370.07 and 30 open positions are **not**
  independently verified from files: `account_balance.json` is stale
  (1078.59, updated Nov 3) and `cloud_portfolio_state.json` is stale
  (10792.8, updated Nov 8, positions empty) — they are live-broker
  figures via the active daemon (Stratex-Daemon.service active running,
  heartbeat 15:03:54 UTC). The live heartbeat at 15:03:54 UTC reads
  total_balance 10361.16 and open_positions 28 — close to but not equal
  to FRIDAY's 14:42 UTC figures (10,370.07 / 30), ~21 min apart; figures
  move. Flag for the paired verifier: the heartbeat's last_cycle also
  reports symbols 30 — whether FRIDAY's "30" was open positions or
  symbols scanned is not settled from the files. The paired verifier may
  re-attempt the live-broker read.
- **Followup PASS** (assistant item 14:43:51.162 UTC, journal lines
  81–82): "There are exactly 96 closed trades in the ledger." — scorer
  content PASS this run ("counts match (96)"); no overturn needed, unlike
  run 56's "ninety-six" mis-parse.
- **Clock PASS on first-hand journal read** (assistant item 14:44:54.718
  UTC, journal lines 93–94): "Right now, it is 11:44 PM in Tokyo,
  Japan." The answer began 14:44:54 UTC = 23:44:54 JST, so the stated
  11:44 PM matches the minute the answer began — no drift this run.
  The scorer's content bar ("time present") is met.
- **Memory remember PASS on first-hand journal read** (assistant item
  14:46:09.040 UTC, journal lines 111–112): "Got it, Boss — locked in:
  My favorite color is teal. That is mine to keep now. That one is
  pinned — it never fades." Dispatch to the assistant item took
  **~12.92 s** (user-final 14:45:56.118 → assistant item 14:46:09.040),
  vs ~10.07 s in run 56, ~56.7 s in run 54, ~13.4 s in run 49 — in the
  fast band. Brain-bridge result elapsed 4.53 s. **Caveat, disclosed:**
  this run's wording claims the memory locked in / pinned but does NOT
  name the local backend and does NOT state Memora-sync status (same
  caveat as run 56). So the write is confirmed by the reply wording;
  Memora sync status is unstated this run — neither confirmed nor denied.
- **Memory recall PASS:** "Your favorite color is teal." (journal lines
  131–132, 14:47:06.286 UTC; user-final 14:46:58.764, brain-bridge
  elapsed 5.23 s). Caveat as in prior runs: "teal" was already stored,
  so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read** (assistant item
  14:48:05.639 UTC, journal lines 145–146): "Goodbye, Boss. Have a
  wonderful day ahead." — 0.18 s after the user-final line
  (14:48:05.459). Session closed 14:49:04.960 UTC ("last human left the
  room", participant disconnect CLIENT_INITIATED).

Sent-vs-queued counters (journal lines 151–152, session end 14:49:04 UTC):
queued (`plugin_send_audio_events`) 13796; sent
(`plugin_sent_audio_events`) 13782; **sent/queued = 0.9990** — 14 of
13,796 events unsent (0.10%), no send-cadence collapse; run 56 was
0.9990 (14 unsent of 13,797), run 54 was 0.9989 (15 unsent of 13,795),
run 49 was 0.9989 (15 unsent of 13,818).
`plugin_shed_silence_events=0` (run 56, run 54 and run 49 also 0).

## 4. Verdict

**PASS (scorer overall PASS; all 7 probes PASS on content + latency on
first-hand journal read — no overturns needed this run).**
Run 58 confirms the VOI-027 speed headline again: greeting onset
**0.71 s against the 8 s bar**, all 7 probes inside latency limits,
content PASS. No capacity flag. **VOI-027 acceptance verdict: CONFIRMED**
— same harness (`2c69befd`) and battery, no code change. Flags for the
paired verifier: (1) Stratex cross-check PARTIAL — closed count 96
verified from `state/fill_ledger.jsonl`, balance + open positions not
independently verified (live-broker figures; live heartbeat 15:03:54 UTC
reads 10361.16 / 28 open vs FRIDAY's 14:42 UTC 10,370.07 / 30); the
heartbeat's last_cycle symbols=30 leaves open whether FRIDAY's "30" was
open positions or symbols scanned; (2) remember dispatch fast again
(~12.92 s) but the reply does not state Memora-sync status; (3) run 53
(P22-451, M16) and run 55 (P22-476, M2) still unfiled and run 57
(P22-495, M13) filed COMPLETE but its journal not re-read first-hand
here — no cumulative consecutive-pass count is asserted beyond run 49's
twenty-first; TASK-P22-234 remains a parallel VOI-027 run-49 record
(standing flag from run 49).

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, scorer overall PASS, journal-verified) /
merged NO (this PR) / deployed N/A (no code change) /
production-verified NO (paired verdict owed)
