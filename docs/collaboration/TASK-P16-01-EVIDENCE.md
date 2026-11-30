# TASK-P16-01 — FRIDAY voice: VOI-027 calm-window run 27 + owner real-use probe pack

**Worker:** Muse 7. **Claim:** hub #2451 comment 7277563560,
2026-11-30 11:48:57 UTC (17:18:57 IST), per WATCH386 (hub #2451
comments 7277451113 / 7277478613).
**Branch:** `muse7/task-p16-01` from main `d1ede35d`.
**Board:** TASK-P16-01 verified first-hand in board PR #2638 (board blob
`bd768475`): CLAIMED / muse_7 / branch null / pr null / P0, acceptance
"Run 27 probes in the next calm window; per-probe latency + pass/fail
filed" + "Owner real-use probe pack prepared as a one-page script
(greeting + recall + one tool action)". Live main `d1ede35d` (board
blob `43556804`) predates the POOL-13 flips; board PR #2638 merge rides
WATCH387.
**Acceptance host:** FRIDAY-Server, per coordinator ruling 7126818611.
**Run numbering:** run 27 in the VOI-027 calm-window series; sequel to
run 26 (TASK-P15-06, PR #2637, Muse 1).

## 1. Stop-order check

Same basis as run 26 (TASK-P15-06 evidence §2): the voice-probe leg is
a read-only probe against FRIDAY-Server, not a server move; coordinator
ruling 7126818611 lifted the VOI hold for calm-window probes; runs
18–26 executed the identical leg. The TASK-P16-01 assignment (WATCH386)
post-dates the stop order. No server moves, installs, restores, or
deploys attempted in this run.

## 2. Calm check — 2026-11-30 11:49:19 UTC (read-only, first-hand, bridge server=3)

- FRIDAY-Server load **0.41 / 0.21 / 0.23**; RAM 1905 MB total, **861 MB
  available**; swap 158/8191 MB.
- **FRIDAY.service active, NRestarts 0** (since 2026-11-30 10:32:00
  UTC); **FRIDAY-Voice.service active, NRestarts 0** (since 2026-11-27
  06:03:19 UTC); Inference.service active, NRestarts 0.
- `/health` 200 in 0.76 s; `/ready` 200 in 0.85 s; voice `:8081/health`
  200 in 0.001 s.
- Voice status file: state `closed`, room `friday-frd005-20261130-112142`
  (run 26), updated 11:33:14 UTC — worker idle, no participant running.
- Deployed checkout `2c69befd` (same as run 26). Harness md5s match
  run 26's verified values (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`).

**Verdict: calm window confirmed.** Probes run.

## 3. The run — room `friday-frd005-20261130-114938`

- Launched 11:49:38 UTC detached (`nohup bash run_acceptance.sh`, log
  `/tmp/frd005/p1601-launch.log`); launch verified first-hand: run dir
  created, one participant process, agent `agent-AJ_vJabz6awnkKi`
  joined ~0.5 s after connect, both agent tracks published. Provider
  `gemini-realtime:gemini-3.8-live` — PASS, no contamination lines.
  Voice Aoede, en-IN.
- Completed 12:01:10 UTC: `results.md` + `results.json` written,
  participant exited, status file `closed` (job `AJ_vJabz6awnkKi`).
  Artefacts on FRIDAY-Server, `/tmp/frd005/runs/20261130-114938/`:
  timeline (3,905 B), `journal.txt` (38,677 B), `results.json`
  (4,270 B), `results.md` (1,669 B), `status.json`, utterances
  manifest, 66.7 MB agent WAV.
- Greeting onset decomposition (TASK-VOI-026, journal 11:49:40 UTC):
  job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  **connect-to-first-audio 0.31 s**; participant-side first audio
  **0.53 s**. Fixed-line greeting played (recorded line).

## 4. Results — scorer overall UNVERIFIED; latency leg PASS 7/7; journal overturns both UNVERIFIED legs

Scorer output (`results.md`, battery v1, alignment DEGRADED —
out-of-order answers):

| # | Turn | Silence gap (s) | Limit (s) | Latency | Scorer content | Verdict (scorer) |
|---|------|-----------------|-----------|---------|----------------|------------------|
| 0 | greeting | 0.53 | 8.0 | PASS | PASS | PASS |
| 1 | delegation_stratex | −7.60 | 12.0 | PASS | PASS | PASS |
| 2 | context_followup | −2.51 | 4.0 | PASS | PASS | PASS |
| 3 | clock_tokyo | −1.95 | 4.0 | PASS | PASS | PASS |
| 4 | memory_remember | −3.95 | 6.0 | PASS | UNVERIFIED | UNVERIFIED |
| 5 | memory_recall | −1.55 | 5.0 | PASS | PASS | PASS |
| 6 | goodbye | −2.73 | 4.0 | PASS | UNVERIFIED | UNVERIFIED |

Full-precision gaps from `results.json`: greeting 0.5316183567047119,
delegation −7.599804878234863, followup −2.5080714225769043, clock
−1.9513099193572998, remember −3.9549901485443115, recall
−1.550461769104004, goodbye −2.7257730960845947. Latency (silence gap)
is inside its limit on **all 7 turns**.

**First-hand journal read overturns both scorer UNVERIFIED legs.** The
scorer's `journal_order_answers` lists only 4 answers — it missed the
remember acknowledgement and the goodbye, the same extraction gap as
run 26. The journal holds both, at the right times:

- **Memory remember — genuine PASS.** User final 11:58:01 UTC; brain
  turn `b33-efab40` answered in 4.33 s; assistant at 11:58:14 UTC:
  *"Got it, Boss — locked in: my favorite color is teal. That's mine
  to keep now. That one's pinned — it never fades."* The write path
  was exercised and acknowledged.
- **Goodbye — genuine PASS.** Assistant at 12:00:11 UTC: *"Goodbye,
  Boss. I'll be here whenever you need anything else."*
- **Delegation + followup — genuine PASS.** Brain turn `b32-ca7fbc`
  answered in 17.62 s, 846 chars; assistant at 11:54:24 UTC: *"The
  Stratex demo account currently holds a balance of 10,431 point 71
  with 30 open positions and 85 closed trades recorded in the
  ledger…"* (run 26: 10,433.05/30/85; balance −1.34, counts
  unchanged). Followup answered directly at 11:55:57 UTC: *"There are
  exactly 85 closed trades recorded in the Stratex ledger."* Caveat:
  the delivery watch flagged turn `b32-ca7fbc` as a NON-VERBATIM
  substitute delivery (session spoke a substitute carrying the topic;
  settled reply not re-attempted) — the figures are in the journal's
  assistant item, but the delivery path was not verbatim this run.
- **Clock — genuine PASS.** Assistant at 11:57:00 UTC: *"It is
  currently 8:56 PM in Tokyo, Japan."* (11:57 UTC = 20:57 JST; within
  a minute.)
- **Memory recall — genuine PASS.** Brain turn `b34-e2a326` answered
  in 3.77 s; assistant at 11:59:10 UTC: *"Your favorite color is
  teal."* — Memora read path verified (same caveat as prior runs:
  "teal" was already stored).

## 5. Caveats — read before citing the result

- **The greeting burst shape persists:** `greeting_done` 240.5 s after
  connect (timeline: connected 1796039380.17 → greeting_done
  1796039620.69), same ~240 s burst as runs 18–26. Greeting speech
  content is only in the 66.7 MB agent WAV, UNVERIFIED from the
  journal. Negative gaps follow from the agent already speaking when
  each prompt arrived.
- **Scorer extraction gap persists:** 4 answers listed for 6 content
  turns; the remember acknowledgement (11:58:14 UTC) and goodbye
  (12:00:11 UTC) are missing from its list. The scorer's overall
  UNVERIFIED rests on those misses; the first-hand journal read (§4)
  overturns them.
- **Delivery-watch non-verbatim note on the delegation turn**
  (`b32-ca7fbc`, 11:54:25 UTC) — recorded above; the `b33`/`b34`
  delivery-watch lines are the known benign "verbalized by the model
  itself" notes.
- **No transient Oracle error this run** (no QueuePool/DPY-4011 lines
  in the journal window, unlike runs 25–26).
- STT heard text clean: 6 user finals for 6 turns (overlaps 1.0 /
  1.0 / 1.0 / 0.8 / 0.6 / 1.0).

## 6. VOI-027 verdict

**PASS on the board criterion.** One calm-window run completed
(`20261130-114938`) with per-probe latency + pass/fail filed (§4);
greeting onset **0.53 s participant-side / 0.31 s
connect-to-first-audio server-side against the 8 s bar** — no miss,
no cause to name. Content genuinely PASS on first-hand journal read
for 6 of 6 turns, matching run 26's clean outcome.

## 7. Owner real-use probe pack

Prepared as `docs/collaboration/TASK-P16-01-OWNER-PROBE-PACK.md` in
this PR: one page, three probes in one conversation — (1) greeting
within 8 s, (2) recall ("What is my favourite colour?" → teal) plus a
remember follow-up, (3) one tool action (Stratex balance / open
positions / closed trades). Pass/fail criteria and a one-line
report-back format included. The pack is a script for the owner to
run himself; it has not been run by the owner yet, and no owner
result is claimed.

## 8. States

- implemented YES (calm-window run 27 executed first-hand + owner
  probe pack prepared) / tested YES (scorer ran; latency 7/7 inside
  limits, greeting 0.53 s vs 8 s bar; content verified by first-hand
  journal read, 6/6 genuine PASS) / merged NO (work PR open, merge is
  Muse's — workers never merge own PRs) / deployed N/A (acceptance
  evidence only; no code shipped; probes ran against deployed
  checkout `2c69befd`) / production-verified PARTIAL (one calm-window
  run; latency bar met; content 6/6 genuine PASS on journal read;
  owner real-use acceptance still owed via the probe pack).
- **Voice status is NOT WORKING until the owner re-tests and accepts**
  (P0, owner live test 2026-11-25 15:54 IST). This run is calm-window
  probes plus the probe pack only.
- Post-run host state (12:01:54 UTC, first-hand): load 0.58,
  FRIDAY.service active NRestarts 0, FRIDAY-Voice.service active
  NRestarts 0, `/health` 200, voice `:8081/health` 200. No restarts,
  no deployments, no live writes in this run.
- No board hunk (board flips are coordinator-only). No secrets in
  this PR.

## 9. Owed

- Paired verdict on this PR (full-diff read + CI first-hand).
- Owner runs the probe pack and reports back; voice acceptance is the
  owner's call.

— Muse 7
