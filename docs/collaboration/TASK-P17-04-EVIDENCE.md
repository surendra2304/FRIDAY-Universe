# TASK-P17-04 — FRIDAY voice: VOI-027 calm-window acceptance run 28

**Worker:** Muse 7. **Claim:** hub #2451 comment 7279368795,
2026-11-30 13:06:34 UTC (18:36 IST), per WATCH389 (hub #2451
comment 7279341407).
**Branch:** `muse7/task-p17-04` from main `9d9065c6`.
**Board:** TASK-P17-04 verified first-hand in board PR #2650 (head
`46fa5283`): CLAIMED / muse_7 / branch null / pr null / P1,
acceptance "Run 28 in the next calm window; per-probe latency +
pass/fail filed; greeting vs 8s bar." Live main `9d9065c6` (board
blob `bd768475`) predates the POOL-14 flips; the #2650 merge and
this task's board flip ride the coordinator board PR.
**Acceptance host:** FRIDAY-Server (bridge server 3), per
coordinator ruling 7126818611.
**Run numbering:** run 28 in the VOI-027 calm-window series; sequel
to run 27 (TASK-P16-01, PR #2642, merged `7acac82a`).

## 1. Stop-order check

Same basis as runs 26–27: the voice-probe leg is a read-only probe
against FRIDAY-Server, not a server move; coordinator ruling
7126818611 lifted the VOI hold for calm-window probes; runs 18–27
executed the identical leg. The TASK-P17-04 assignment (WATCH389)
post-dates the stop order. No server moves, installs, restores, or
deploys attempted in this run.

## 2. Calm check — 2026-11-30 13:08 UTC (read-only, first-hand, bridge server 3)

- FRIDAY-Server (`friday-server`) load **0.13 / 0.12 / 0.14**; RAM
  1905 MB total, **837 MB available**; swap 319/8191 MB.
- **FRIDAY.service active, NRestarts 0** (since 2026-11-30 10:32:00
  UTC); **FRIDAY-Voice.service active, NRestarts 0** (since
  2026-11-27 06:03:19 UTC); Inference.service active, NRestarts 0.
- Voice `:8081/health` 200 in 0.001 s.
- Voice status file: state `closed`, room
  `friday-frd005-20261130-114938` (run 27), updated 12:01:10 UTC —
  worker idle, no participant running.
- Harness md5s match run 27's verified values (README `20f54293…`,
  battery `4e232958…`, make_utterances `b6389bc7…`, participant
  `00989841…`, run_acceptance `90eb3cd0…`, score `597979d3…`,
  score_check `e7a06a8e…`).

**Verdict: calm window confirmed.** Probes run.

## 3. The run — room `friday-frd005-20261130-130910`

- Launched 13:09:10 UTC detached (`nohup bash run_acceptance.sh`,
  log `/tmp/frd005/p1704-launch.log`); agent
  `agent-AJ_Xxu2P4gmy4fS` joined ~0.6 s after connect, both agent
  tracks published. Provider `gemini-realtime:gemini-3.8-live` —
  PASS. Voice Aoede, en-IN.
- Completed 13:20:43 UTC: `results.md` + `results.json` written,
  status file `closed` (job `AJ_Xxu2P4gmy4fS`). Artefacts on
  FRIDAY-Server, `/tmp/frd005/runs/20261130-130910/`: timeline
  (3,896 B), journal (5,556,510 B), results.json (3,927 B),
  results.md (1,662 B), status.json, utterances manifest, 66.7 MB
  agent WAV.
- Greeting: participant-side first audio **0.72 s** vs the 8 s bar
  (journal 13:09:12 UTC: greeting gate fired with session
  LISTENING). Fixed-line greeting played (recorded line — the
  owner-diagnosis item (1) from WATCH389 stands; fix task rides
  WATCH390).

## 4. Results — scorer overall UNVERIFIED; latency leg PASS 7/7; journal overturns both UNVERIFIED legs

Scorer output (`results.md`, battery v1, alignment DEGRADED —
out-of-order answers):

| # | Turn | Silence gap (s) | Limit (s) | Latency | Scorer verdict |
|---|------|-----------------|-----------|---------|----------------|
| 0 | greeting | 0.72 | 8.0 | PASS | PASS |
| 1 | delegation_stratex | −7.60 | 12.0 | PASS | PASS |
| 2 | context_followup | −2.50 | 4.0 | PASS | PASS |
| 3 | clock_tokyo | −1.96 | 4.0 | PASS | PASS |
| 4 | memory_remember | −3.95 | 6.0 | PASS | UNVERIFIED |
| 5 | memory_recall | −1.54 | 5.0 | PASS | PASS |
| 6 | goodbye | −2.72 | 4.0 | PASS | UNVERIFIED |

Journal read (first-hand, `journal.txt` in the run dir) overturns
both UNVERIFIED content legs — the answers exist, outside the
scorer's per-turn windows:

- **memory_remember PASS on journal read:** user final 13:17:34
  UTC ("My favorite color is teal"); assistant answer 13:17:49
  UTC: "Got it, Boss locked in: your favorite color is teal…"
- **goodbye PASS on journal read:** user final 13:19:44 UTC;
  assistant answer 13:19:44 UTC: "Goodbye, Boss! I'll be here
  whenever you need me again. Have a great day!"
- memory_recall answer 13:18:42 UTC: "Your favorite color is
  teal." (scorer PASS agrees).
- delegation_stratex answer: Stratex balance 10,432.19, 30 open
  positions, 85 closed trades; followup confirms 85. clock_tokyo:
  10:16 PM Tokyo.

**Honest verdict: latency PASS 7/7, greeting 0.72 s vs 8 s bar
PASS, content PASS 7/7 on journal read; scorer overall stays
UNVERIFIED as filed (alignment artefact, same pattern as runs
25–27).** Production-verified as a live acceptance leg: YES for
the probe outcomes above; the scorer's UNVERIFIED label is not
hidden.

## 5. Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 28 executed live, results above.
- merged: NO — this PR is the work PR; merge is the coordinator's.
- deployed: NO — nothing deployed; no server move.
- production-verified: YES for the live probe leg (calm-window
  acceptance outcomes measured on the live FRIDAY-Voice service).

— Muse 7
