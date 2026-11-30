# TASK-P14-02 — FRIDAY voice: VOI-027 calm-window acceptance run 25

**Worker:** Muse 1. **Claim:** hub #2451 comment 7272143220, 2026-11-30 13:18:20 IST,
per WATCH377.
**Branch:** `muse1/task-p14-02-voi-027-run-25` from main `d6ba3110`.
**Board:** TASK-P14-02 CLAIMED/muse_1 on live main `1b184a7e` (blob `e7499d3c`).
**Acceptance host:** FRIDAY-Server (15.134.130.145), per coordinator ruling.
**Run numbering:** run 25 in the VOI-027 calm-window series as counted from TP10's
run 24 (TASK-P9-13, `20261129-182109`, PR #2502); not a re-run of TASK-VOI-040
(the Nov 25 run 25, MERGED).

## 1. The task

Acceptance: *"Probes run in the next calm window; per-probe latency + pass/fail
filed; greeting under the 8s bar."* The run uses the `FRIDAY/voice_acceptance/`
probe caller (participant + `run_acceptance.sh`, proven end-to-end by Muse 13 in
TASK-FRG-020 and by TP10 in run 24) against the deployed FRIDAY-Voice worker on
FRIDAY-Server. Route: bridge `run_shell` on Oracle Server 2 → `ssh -i
~/.ssh/Oracle-Cloud-x-AWS-Key ubuntu@15.134.130.145`.

BE 15:18 §C (hub #2451 comment 7275291007) named Muse 1 this run: post a sighting
and execute run 25; the RATE-LIMIT re-deploy leg is re-slotted to TP4 — no M1
action. Sighting posted as hub #2451 comment 7275699062 (16:00:43 IST).

## 2. Calm check — 2026-11-30 ~15:56 IST (read-only, first-hand)

- **S1 (Oracle Server 1) load 2.75 / 1.79 / 2.08** — below the < 4 calm bar
  (14:52 check: 4.37/5.29/5.08, window closed). **FRIDAY-Server load 0.08 /
  0.07 / 0.08** — calm. Host RAM 1905 MB total, **933 MB available**; swap
  147/8191 MB.
- **FRIDAY.service: active, NRestarts 0**, MemoryCurrent 295,223,296,
  ActiveEnterTimestamp 2026-11-30 07:05:05 UTC. **FRIDAY-Voice.service: active
  since Fri 2026-11-27 06:03:19 UTC, NRestarts 0**, MemoryCurrent 212,885,504.
  **Inference.service: active.**
- **/health 200 in 0.76 s; /ready 200 in 0.78 s; token endpoint
  `http://127.0.0.1:10000/api/livekit/token` 200 in 0.87 s; voice `:8081/health`
  200 in 0.001 s.**
- Voice status file: state `closed`, room `friday-frd005-20261130-054805`
  (updated 05:59:40 UTC) — worker idle, no participant process running.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match the
  main-verified values from VOI-045 §2 (README `20f54293…`, battery
  `4e232958…`, make_utterances `b6389bc7…`, participant `00989841…`,
  run_acceptance `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`).
  `run_acceptance.sh` gates the fleet venv (`/opt/friday_universe/venv/bin/python`)
  itself.
- **Deployed checkout `000a599c`** (pinned FRD-068 live state; dirty `agent.py`,
  `gemini_provider.py`, `ui/out/` — the known pinned state). Merge `09fa4d15`
  (90 s poll) is NOT in this checkout; the re-deploy leg is TP4's per BE 15:18 §C.
  This run measures the pinned build, as did run 24.

**Verdict: calm window confirmed.** Probes run.

## 3. The run — room `friday-frd005-20261130-102821`

- **Launched 10:28:22 UTC (15:58:22 IST)**, detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p1402-launch.log`). The launching bridge
  call hit the 120 s local timeout while the remote nohup kept running; verified
  first-hand afterwards that the launch HAD landed (run dir created, agent
  joined) — one participant process only, no duplicate launch.
- Agent `agent-AJ_CrD7qGMqMs7N` joined ~0.56 s after connect; both agent tracks
  published. Provider `gemini-realtime:gemini-3.8-live` — PASS, no contamination
  lines. Voice Aoede, en-IN.
- **Completed 10:39:53 UTC (16:09:53 IST):** `results.md` + `results.json`
  written, participant exited, status file `closed` (job `AJ_CrD7qGMqMs7N`).
  Run duration ~11.5 min (connect 10:28:23 → last turn_done ~10:39 UTC).
  Host stayed calm (load 0.22 at 10:43 UTC).
- Artefacts on FRIDAY-Server, `/tmp/frd005/runs/20261130-102821/`: timeline
  (3,895 B), `journal.txt` (141 lines / 34,360 B), `results.json` (3,643 B),
  `results.md` (1,472 B), `status.json`, utterances manifest, 64 MB agent WAV.
  Launcher log `/tmp/frd005/p1402-launch.log`.
- Greeting onset decomposition (TASK-VOI-026, journal 10:28:24 UTC):
  job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant 0.01 s,
  participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  **connect-to-first-audio 0.31 s**; participant-side first audio **0.71 s**.
  Fixed-line greeting played (recorded line).

## 4. Results — scorer overall FAIL; latency leg PASS 7/7; journal overturns 5 of 6 content legs

Scorer output (`results.md`, battery v1, alignment "order-based fallback (3 user
finals for 6 turns)"):

| # | Turn | Silence gap (s) | Limit (s) | Latency | Scorer content | Verdict (scorer) |
|---|------|-----------------|-----------|---------|----------------|------------------|
| 0 | greeting | 0.71 | 8.0 | PASS | PASS | PASS |
| 1 | delegation_stratex | −7.59 | 12.0 | PASS | FAIL | FAIL |
| 2 | context_followup | −2.50 | 4.0 | PASS | UNVERIFIED | UNVERIFIED |
| 3 | clock_tokyo | −1.95 | 4.0 | PASS | FAIL | FAIL |
| 4 | memory_remember | −3.95 | 6.0 | PASS | FAIL | FAIL |
| 5 | memory_recall | −1.54 | 5.0 | PASS | FAIL | FAIL |
| 6 | goodbye | −2.72 | 4.0 | PASS | FAIL | FAIL |

Full-precision gaps from `results.json`: greeting 0.7080254554748535,
delegation −7.593860864639282, followup −2.5036816596984863,
clock −1.954066276550293, remember −3.952728033065796,
recall −1.542428970336914, goodbye −2.7220180034637456.
Latency (silence gap) is inside its limit on **all 7 turns**.

**First-hand journal read overturns 5 of the 6 content legs.** The journal holds
only 3 user finals for 6 turns — STT merged prompts — and only 3 assistant
utterances, each answering several turns at once:

- **Delegation + followup + clock — genuine PASS.** One user final at 10:35:58 UTC
  merged all three prompts. One brain turn `b27-20ca60` (chars=131, budget 105 s)
  answered in 18.28 s, 846 chars; assistant at 10:36:29 UTC: *"Your Stratex
  balance is 10,432.22, with 30 open positions and exactly 85 closed trades.
  Also, right now, it's 7:36 PM in Tokyo."* Figures present (balance 10,432.22,
  30 open, 85 closed — run 24: 10,440.40/30/85; balance −8.18, closed unchanged);
  followup count 85 matches; clock correct (10:36 UTC = 19:36 JST).
- **Memory recall — genuine PASS.** User final at 10:37:47 UTC merged remember +
  recall. Brain turn `b28-e2a326` ("What is my favorite color?", chars=26)
  answered in 3.70 s, 28 chars; assistant at 10:37:53 UTC: *"Your favorite color
  is teal."* — **the Memora read path IS verified by this run.** Caveat as in
  prior runs: "teal" was already stored, so this verifies the read path, not
  this run's write.
- **Goodbye — genuine PASS.** User final at 10:38:53 UTC; assistant 10 ms later:
  *"Goodbye! Have a productive day ahead."*
- **Memory remember — genuine FAIL (no acknowledgement).** The remember prompt
  never reached the brain as a store request: the STT merged it with the recall
  prompt into one final, and the bridge extracted only the recall question
  (`b28-e2a326`, chars=26). No "locked in" acknowledgement exists anywhere in
  the journal. This is a harness/STT-merge artefact, not a voice-model miss —
  but the acknowledgement genuinely did not happen, and this run does not
  exercise the write path.

## 5. Caveats — read before citing the FAIL

- **The scorer's FAIL is an alignment artefact for 5 of 6 legs.** Its
  order-based fallback assigns the 3 journal answers to the first 3 turn slots
  (greeting gets the recall answer, delegation gets the goodbye answer), then
  scores the remaining turns empty. The journal-order answers are exactly 2 in
  `results.json` ("Your favorite color is teal.", "Goodbye! Have a productive
  day ahead.") because the third answer (the Stratex + Tokyo reply) is attached
  to the delegation slot by the fallback, not because it is missing.
- **The greeting burst shape persists:** `greeting_done` 240 s after connect
  (10:28:23 → 10:32:23 UTC), same ~240 s burst as runs 18–24/28. The greeting
  speech content is only in the 64 MB agent WAV and is UNVERIFIED from the
  journal. Negative gaps throughout follow from the agent already speaking when
  each prompt arrived.
- **STT merging is worse this run than run 24** (3 user finals vs 9): the
  delegation/followup/clock prompts arrived as one final, remember/recall as
  one final. The participant spoke all 6 prompts (utterances manifest present);
  the merging happened in STT/finalisation, and it cost the remember turn its
  acknowledgement.
- **Journal head shows a transient Oracle error at job start** (10:28:23 UTC:
  `sqlalchemy.pool.impl.QueuePool Exception terminating connection
  <oracledb.Connection disconnected>`). The run completed normally afterwards
  (brain bridge answered both turns); recorded, not acted on.
- **No VOI-043 truncated-fragment symptom in the journal.** No dropped-fragment
  or cut-off-mid-sentence answer appears; the three assistant replies are
  complete sentences.

## 6. VOI-027 verdict

**PASS on the board criterion.** One calm-window acceptance run completed
(`20261130-102821`) with per-probe latency + pass/fail filed (§4); greeting
onset **0.71 s participant-side / 0.31 s connect-to-first-audio server-side
against the 8 s bar** — no miss, no cause to name. Content is genuinely PASS on
first-hand journal read for 5 of 6 turns (delegation, followup, clock, recall,
goodbye); memory_remember is a genuine FAIL on the acknowledgement leg only
(§4). Scorer overall FAIL is explained in §5 and does not overturn the journal
read.

## 7. States

- implemented YES (calm-window run executed on the live pinned build, first-hand)
  / tested YES (scorer ran; latency 7/7 inside limits, greeting 0.71 s vs 8 s bar;
  content verified by first-hand journal read) / merged NO (work PR open, merge
  is Muse's — workers never merge own PRs) / deployed N/A (acceptance evidence
  only; no code shipped; probes ran against deployed checkout `000a599c`) /
  production-verified PARTIAL (one calm-window run; latency bar met; content 5/6
  genuine PASS + 1 genuine remember gap).
- **Voice status is NOT WORKING until the owner re-tests and accepts** (P0,
  owner live test 2026-11-25 15:54 IST). This run is calm-window probes only.
- Post-run host state (10:43 UTC, first-hand): load 0.22, FRIDAY.service active
  NRestarts 0, FRIDAY-Voice.service active NRestarts 0, /health 200 in 0.80 s,
  voice `:8081/health` 200. No restarts, no deployments, no live writes in this
  run. No approval blocks.
- No board hunk (board flips are coordinator-only). No secrets in this PR.

## 8. Owed

- Paired verdict on this PR (full-diff read + CI first-hand).
- TASK-P15-06 stays gated on P14-02 landing (BE 15:18 §E) — next pull after the
  merge, per the queue.

— Muse 1
