# TASK-P15-06 — FRIDAY voice: VOI-027 calm-window acceptance run 26

**Worker:** Muse 1. **Claim:** hub #2451 comment 7276810838, 2026-11-30 16:47:08 IST,
per BE 16:18 §A (hub #2451 comment 7276556921) + WATCH385 (hub #2451 comment
7276892152) — claim the moment #2623 merges.
**Branch:** `muse1/task-p15-06-voi-027-run-26` from main `cfb1beed`.
**Board:** TASK-P15-06 verified AVAILABLE, owner null, branch null, pr null, P1,
on live main `cfb1beed` (blob `2fe3331c`) before claiming; still AVAILABLE /
null on live main `4f1c049e` (blob `43556804`) after the claim — the
CLAIMED/muse_1 flip rides WATCH386 (coordinator board PR; board flips are
coordinator-only).
**Acceptance host:** FRIDAY-Server (15.134.130.145), per coordinator ruling.
**Run numbering:** run 26 in the VOI-027 calm-window series; sequel to run 25
(TASK-P14-02, MERGED PR #2623 → `cfb1beed`, 2026-11-30 16:36:29 IST).

## 1. The task

Acceptance: *"Probes run in the next calm window; per-probe latency + pass/fail
filed; greeting under the 8s bar."* The run uses the `FRIDAY/voice_acceptance/`
probe caller (participant + `run_acceptance.sh`, proven end-to-end by Muse 13 in
TASK-FRG-020 and by TP10 in run 24) against the deployed FRIDAY-Voice worker on
FRIDAY-Server. Route: bridge `run_shell` on Oracle Server 2 → `ssh -i
~/.ssh/Oracle-Cloud-x-AWS-Key ubuntu@15.134.130.145`.

## 2. Stop-order check

- Owner stop order ~16:42 IST Nov 24 ("Don't move anything now") froze ALL server
  moves; partial lift 17:26 IST covers ONLY (1) key architecture, (2) bridge work,
  (3) the Inference move.
- The voice-probe leg is NOT a server move: coordinator ruling 7126818611
  (Nov 24 ~13:52 IST): "RULING — acceptance host is FRIDAY-Server, not S1...
  VOI-030/035 hold LIFTS: M13, probe in the next calm window against
  FRIDAY-Server." Runs 18–25 executed the identical leg and MERGED.
- The TASK-P15-06 claim (hub #2451 comment 7276810838, ~16:47 IST Nov 30) is a
  fresh coordinator direction (BE 16:18 §A, confirmed WATCH385), post-dating the
  stop order. No newer stop-order change is known to this run.

**Verdict: live leg callable as a read-only probe against FRIDAY-Server.** No
server moves, no installs, no restores, no deploys attempted.

## 3. Calm check — 2026-11-30 ~16:50 IST (read-only, first-hand)

- **S1 (Oracle Server 1) load 2.91 / 1.91 / 1.29** — below the < 4 calm bar.
  **FRIDAY-Server load 0.08 / 0.09 / 0.09** — calm. Host RAM 1905 MB total,
  **901 MB available**; swap 134/8191 MB.
- **FRIDAY.service: active, NRestarts 0**, MemoryCurrent 300,695,552,
  ActiveEnterTimestamp 2026-11-30 10:32:00 UTC — restarted after run 25's calm
  check (10:26 UTC): TP4's re-deploy leg (BE 15:18 §C) moved the checkout to
  `2c69befd` at ~10:30:58 UTC and the service restarted ~1 min later.
  **FRIDAY-Voice.service: active since Fri 2026-11-27 06:03:19 UTC, NRestarts 0**,
  MemoryCurrent 215,584,768. **Inference.service: active.**
- **/health 200 in 0.77 s; /ready 200 in 0.78 s; token endpoint
  `http://127.0.0.1:10000/api/livekit/token` 200 in 0.63 s; voice `:8081/health`
  200 in 0.008 s.**
- Voice status file: state `closed`, room `friday-frd005-20261130-102821`
  (run 25), updated 10:39:53 UTC — worker idle, no participant process running.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match the
  main-verified values from VOI-045 §2 (README `20f54293…`, battery
  `4e232958…`, make_utterances `b6389bc7…`, participant `00989841…`,
  run_acceptance `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`).
  `run_acceptance.sh` gates the fleet venv (`/opt/friday_universe/venv/bin/python`)
  itself.
- **Deployed checkout `2c69befd`** (merge PR #2618, WATCH383 board, 10:30:58 UTC)
  — NOT run 25's pinned `000a599c`. Merge `09fa4d15` (90 s poll) IS an ancestor
  of this checkout, verified first-hand (`git merge-base --is-ancestor 09fa4d15
  HEAD` → POLL90-IN-CHECKOUT). This is the first acceptance run against the
  re-deployed checkout. The 90 s cadence behaviour itself was NOT re-probed this
  run — only the merge's presence in the checkout.

**Verdict: calm window confirmed.** Probes run.

## 4. The run — room `friday-frd005-20261130-112142`

- **Launched 11:21:42 UTC (16:51:42 IST)**, detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p1506-launch.log`). The launching bridge
  call hit the 120 s local timeout while the remote nohup kept running; verified
  first-hand afterwards that the launch HAD landed (run dir created, agent
  joined) — one participant process only, no duplicate launch.
- Agent `agent-AJ_HaXsEETmu2SS` joined ~0.5 s after connect; both agent tracks
  published. Provider `gemini-realtime:gemini-3.8-live` — PASS, no contamination
  lines. Voice Aoede, en-IN.
- **Completed 11:33:14 UTC (17:03:14 IST):** `results.md` + `results.json`
  written, participant exited, status file `closed` (job `AJ_HaXsEETmu2SS`).
  Run duration ~11.5 min (connect 11:21:43 → last turn_done ~11:32:15 UTC).
  Host stayed calm (load 0.25 at 11:36 UTC).
- Artefacts on FRIDAY-Server, `/tmp/frd005/runs/20261130-112142/`: timeline
  (3,897 B), `journal.txt` (40,558 B), `results.json` (3,862 B),
  `results.md` (1,573 B), `status.json`, utterances manifest, 66.6 MB agent WAV.
  Launcher log `/tmp/frd005/p1506-launch.log`.
- Greeting onset decomposition (TASK-VOI-026, journal 11:21:45 UTC):
  job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant 0.00 s,
  participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  **connect-to-first-audio 0.30 s**; participant-side first audio **0.72 s**.
  Fixed-line greeting played (recorded line).

## 5. Results — scorer overall UNVERIFIED; latency leg PASS 7/7; journal overturns the one UNVERIFIED leg

Scorer output (`results.md`, battery v1, alignment "windowed by user finals;
DEGRADED — answers arrived out of order (an early turn's window is empty while
later windows filled); empty-window content is UNVERIFIED, see journal order"):

| # | Turn | Silence gap (s) | Limit (s) | Latency | Scorer content | Verdict (scorer) |
|---|------|-----------------|-----------|---------|----------------|------------------|
| 0 | greeting | 0.72 | 8.0 | PASS | PASS | PASS |
| 1 | delegation_stratex | −7.60 | 12.0 | PASS | PASS | PASS |
| 2 | context_followup | −2.50 | 4.0 | PASS | PASS | PASS |
| 3 | clock_tokyo | −1.95 | 4.0 | PASS | PASS | PASS |
| 4 | memory_remember | −3.95 | 6.0 | PASS | UNVERIFIED | UNVERIFIED |
| 5 | memory_recall | −1.54 | 5.0 | PASS | PASS | PASS |
| 6 | goodbye | −2.72 | 4.0 | PASS | PASS | PASS |

Full-precision gaps from `results.json`: greeting 0.7209324836730957,
delegation −7.595529079437256, followup −2.501079559326172,
clock −1.9515047073364258, remember −3.9532883167266846,
recall −1.5416393280029297, goodbye −2.7208642959594727.
Latency (silence gap) is inside its limit on **all 7 turns**.

**First-hand journal read overturns the scorer's single UNVERIFIED leg.** The
scorer's `journal_order_answers` lists only 5 answers — it missed the remember
acknowledgement entirely. The journal holds it, with its own brain turn, at the
right time:

- **Memory remember — genuine PASS (first in the recent run sequence).** User
  final at 11:30:06 UTC "Please remember this for me. My favorite color is
  teal." Brain turn `b30-295301` (chars=55) answered in 5.15 s, 114 chars;
  assistant at 11:30:16 UTC: *"Got it, Boss — that's locked in. Your favorite
  color is now saved in your memory."* Run 25's genuine remember FAIL (no
  acknowledgement) is NOT repeated — this run the write path was exercised and
  acknowledged. The scorer's UNVERIFIED is a scorer-extraction gap, not a
  voice miss.
- **Delegation + followup — genuine PASS.** Brain turn `b29-27551d`
  (chars=123) answered in 14.48 s, 846 chars; assistant at 11:26:19 UTC: *"The
  Stratex demo account balance is 10,433.05, with 30 open positions and 85
  closed trades recorded in the ledger."* Figures present (balance 10,433.05,
  30 open, 85 closed — run 25: 10,432.22/30/85; balance +0.83, closed
  unchanged). Followup answered directly at 11:28:01 UTC: *"There are exactly
  85 closed trades recorded in the ledger."* (no separate brain turn — answered
  from context).
- **Clock — genuine PASS.** Assistant at 11:29:04 UTC: *"Right now, it is 8:28
  PM in Tokyo, Japan."* Correct to the minute (11:29 UTC = 20:29 JST; the
  answer was composed ~11:28:5x).
- **Memory recall — genuine PASS.** Brain turn `b31-e2a326` (chars=26) answered
  in 3.69 s, 28 chars; assistant at 11:31:14 UTC: *"Your favorite color is
  teal."* — **the Memora read path IS verified by this run.** Caveat as in
  prior runs: "teal" was already stored, so this verifies the read path, not
  this run's write.
- **Goodbye — genuine PASS.** Assistant at 11:32:15 UTC: *"Goodbye, Boss. Have
  a wonderful day."*

## 6. Caveats — read before citing the result

- **The greeting burst shape persists:** `greeting_done` 240 s after connect
  (11:21:43 → 11:25:44 UTC), same ~240 s burst as runs 18–25. The greeting
  speech content is only in the 66.6 MB agent WAV and is UNVERIFIED from the
  journal. Negative gaps throughout follow from the agent already speaking when
  each prompt arrived.
- **Journal head shows a transient Oracle error at job start** (11:21:44 UTC:
  `sqlalchemy.pool.impl.QueuePool Exception terminating connection
  <oracledb.Connection disconnected>`, DPY-4011) — the same transient as run 25.
  The run completed normally afterwards (brain bridge answered all three turns
  it was given); recorded, not acted on.
- **Scorer extraction gap:** the scorer's `journal_order_answers` lists 5
  answers for 6 content turns — the remember acknowledgement (11:30:16 UTC,
  brain turn `b30-295301`) is missing from its list. The scorer's overall
  UNVERIFIED rests on that miss; the first-hand journal read (§5) overturns it.
- **No VOI-043 truncated-fragment symptom in the journal.** No dropped-fragment
  or cut-off-mid-sentence answer appears; the six assistant replies are
  complete sentences. The `delivery watch` ERROR lines (turns b29/b30/b31) are
  the known benign "verbalized by the model itself" notes.
- **STT heard text is clean this run:** 6 user finals for 6 turns (heard
  overlaps 1.0 / 1.0 / 1.0 / 0.8 / 0.6 / 1.0) — no prompt merging, unlike run
  25's 3 finals. The remember/recall prompts arrived as separate finals, which
  is why the remember turn reached the brain this time.

## 7. VOI-027 verdict

**PASS on the board criterion.** One calm-window acceptance run completed
(`20261130-112142`) with per-probe latency + pass/fail filed (§5); greeting
onset **0.72 s participant-side / 0.30 s connect-to-first-audio server-side
against the 8 s bar** — no miss, no cause to name. Content is genuinely PASS on
first-hand journal read for 6 of 6 turns — the cleanest content outcome in the
recent run sequence (run 25: 5/6 genuine PASS + 1 genuine remember gap; this run
the remember gap is closed).

## 8. States

- implemented YES (calm-window run executed on the live re-deployed build,
  first-hand) / tested YES (scorer ran; latency 7/7 inside limits, greeting
  0.72 s vs 8 s bar; content verified by first-hand journal read, 6/6 genuine
  PASS) / merged NO (work PR open, merge is Muse's — workers never merge own
  PRs) / deployed N/A (acceptance evidence only; no code shipped; probes ran
  against deployed checkout `2c69befd`) / production-verified PARTIAL (one
  calm-window run; latency bar met; content 6/6 genuine PASS on journal read).
- **Voice status is NOT WORKING until the owner re-tests and accepts** (P0,
  owner live test 2026-11-25 15:54 IST). This run is calm-window probes only.
- Post-run host state (11:36 UTC, first-hand): load 0.25, FRIDAY.service active
  NRestarts 0, FRIDAY-Voice.service active NRestarts 0, /health 200, /ready 200,
  voice `:8081/health` 200. No restarts, no deployments, no live writes in this
  run. No approval blocks.
- No board hunk (board flips are coordinator-only). No secrets in this PR.

## 9. Owed

- Paired verdict on this PR (full-diff read + CI first-hand).
- Next task per the coordinator's queue (WATCH386 pool top-up / POOL-13) — the
  coordinator's call; this run's #2633 verdict duty is done (review 6111294539,
  VERIFIED, filed 16:54:47 IST inside the 17:45 fuse; PR #2633 MERGED →
  `4f1eae6a`, 16:58:23 IST).

— Muse 1
