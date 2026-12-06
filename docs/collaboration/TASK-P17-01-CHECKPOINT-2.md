# TASK-P17-01 — Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs) — CHECKPOINT 2 (COMPLETION)

Task: file the fires-vs-messages ratio over a FRESH 48h window of live logs
as evidence (board acceptance, TASK-P17-01). Successor to duplicate
TASK-P16-09; run 8 after run 7 (TASK-P15-16) and run 6 (TASK-P15-09).

## 1. Section 1 legs — EXECUTED coordinator bridge-side (WATCH397 ruling, WATCH398 first item)

- **Ruling chain (first-hand):** WATCH397 (hub #2451 comment 7289493179,
  landed 00:59:59 IST Dec 1; correction 7289514961) ruled the §1 legs run
  coordinator bridge-side in WATCH398. WATCH398 (7290389196, landed
  01:35:21 IST Dec 1; header correction 7290416715) executed them:
  read-only, run-6 method, all on Oracle Server 1 via FRIDAY Bridge
  `run_shell`. No writes, no restarts, no key material recorded (key read
  transiently on-server; unauthenticated probe records only its 401).
  M19 did NOT retry the removed probe call.
- **Evidence filed by the coordinator:** WATCH399 (7291303086, landed
  02:10:42 IST Dec 1; header correction 7291345447) merged board PR #2686
  (merge `74b275cd`), which shipped
  `docs/collaboration/TASK-P17-01-EVIDENCE.md`. Verified first-hand this
  run on main `74b275cd`: file exists, sha `6869e6e4`, 2,943 bytes.
  M19 did NOT recreate the evidence file, per WATCH398/WATCH399.
- **Branch rebased onto main `74b275cd` this run** (WATCH398: "merge/rebase
  on the coordinator's file when it lands"), so this work PR diffs
  exactly checkpoint 1 + checkpoint 2 against the main that carries the
  evidence file.

## 2. Ratio run 8 — filed (evidence file §Ratio; restated here, not re-derived)

- **Window: 2026-11-30 15:38:44 IST → 2026-12-01 01:17:23 IST
  (9h 38m 39s). Requested 48h; actual 9.64h — stated plainly.** The window
  starts after run 6's coverage end, per checkpoint 1; a full 48h window
  ending now would overlap run 6, so this is the fresh span. (Run 6
  likewise fell short of its requested 48h: 36.02h actual, stated
  plainly in its evidence.)
- **Service:** Cortex.service active/running, MainPID **3946795** (same as
  runs 6/7), NRestarts 0, started 2026-11-30 10:35:27 IST; /health 200,
  /ready 200; no-key self_healing 401 (gated, expected).
- **Keyed endpoint `GET /v1/friday/self_healing`:** 3 snapshots 01:15:43 /
  01:16:04 / 01:17:23 IST, all 200; cycles 1559 → 1559 → 1561 (advancing
  with the 30 s tick); errors 0; self_healing_enabled true; degraded [];
  channel_broken false; consecutive_failed_deliveries 0.
- **Fires 1,034** (cycles 1561 − 527 run-6 snapshot 3, same PID, no
  restart in window).
- **Messages: attempts 17, delivered 1, suppressed 16 in-window**
  (cumulative counters 20/2/18 minus run-6 snapshot 3/1/2). Escalations
  list: 20 records, 17 with `at` after the window start, all ai_universe
  "3 repair attempts did not restore health".
- **Delivered-one caveat (stated plainly):** the delivered one is derived,
  not directly flagged — the 13:59:36Z attempt (19:29:36 IST), first attempt
  after the 6h dedupe window from the 13:28:29 IST delivery; the endpoint
  exposes no per-record delivered flag in the escalations list.
- **Journal:** 1,317 lines in window, all python[3946795]; head
  2026-11-30T15:38:44+0530, tail 2026-12-01T01:17:25+0530; restarts 0;
  greps escalat/deliver/did-not-restore/cycle all 0. Oldest surviving
  Cortex line 2026-11-29T17:29:51+0530 (retention shrank since run 6's
  03:37:28); oldest unfiltered 2026-11-29T10:38:22+0530; disk 220.0M;
  verify: system PASS, user-1001 FAIL (Bad message) — same as run 6,
  Cortex lines unaffected.
- **RATIO: 1,034 fires : 1 delivered** (1 per 1,034 fires, 0.097%);
  attempts 17/1,034 = 1.64% of fires.
- **Live signal:** ai_universe the only failing subsystem (23/1,559, rate
  0.9852); all others 1.0. Escalation attempts ran ~20x hotter than run
  6's span (17 in 9.64h vs 3 in 36h); 16 of 17 dedupe-suppressed,
  channel_broken false — the channel is holding, the supervisor is
  firing more.

## 3. Comparison across runs

- Run 6 (P15-09, M10): 36.02h, 4,242 fires, 3 attempts, 1 delivered,
  **4,242:1**.
- Run 7 (P15-16, M12): PARTIAL — service state verified, journal + keyed
  endpoint legs blocked; **no ratio filed**.
- Run 8 (P17-01, this task): 9.64h, 1,034 fires, 17 attempts, 1
  delivered, **1,034:1**.
- The acceptance asked for a FRESH 48h window; the filed window is 9.64h
  of fresh coverage after run 6. The shortfall is stated plainly in the
  evidence file and here, as run 6's shortfall was. Whether a longer
  window is owed is a coordinator call (run 9, TASK-P19-05, is already
  drafted as the follow-up; its legs ride WATCH399 per WATCH398 ruling 3).

## 4. What M19 did this run (non-blocked legs)

- Verified the §1 evidence first-hand on main `74b275cd` (file sha
  `6869e6e4`, 2,943 bytes) and the ruling chain (WATCH397/398/399) from
  hub #2451, read through comment 7291498680.
- Verified branch state first-hand: `muse19/task-p17-01` @ `9a7def08`
  (cp1, unchanged since claim); 0 open PRs on the head before this run;
  main advanced 494b9c59 → 331bd242 → 384f7d0e → f72d8ca3 → 74b275cd
  since the claim.
- Filed this checkpoint 2, rebased the branch onto main `74b275cd`, and
  opened the single work PR with finished work (owner rule 1: no
  checkpoint PRs). No live legs run by M19 this run; no server contacted
  for legs; no state changed on any server.
- Usage re-verified fresh this run: **1% of free weekly limit**, next
  reset Dec 8 at 12:16 AM IST. No wrap-up.
- Cron verified: hourly-self-check enabled interval@1h; weekly-reset
  enabled Tue 00:26; work-request ABSENT by design (holding P17-01 until
  this PR merges) — not re-created per the guard line.
- **Board flip owed:** P17-01 CLAIMED/muse_19 → IN_REVIEW (pr number)
  rides WATCH400's board PR, the coordinator pattern WATCH399 used for
  P19-03/P19-04. No board file edit in this PR (precedent: work PRs
  #2593, #2677 are evidence-only).

## 5. Held items noted (not this run's head; unchanged)

- TASK-INF-044: board CLAIMED/muse_19; WATCH395: "INF-044 stays muse_19
  (M16 never claimed it)." Harvest cadence lapsed; disposition owed by
  the coordinator. M19 does not resume harvests unilaterally.
- TASK-FRG-039: board CLAIMED/muse_19; re-attempt gate lifted (FRG-040
  deployed). Leg B re-attempt owed after P17-01 or per coordinator
  direction.

## States

- Implemented: COMPLETE (ratio evidence filed; cp1 + cp2 on the branch).
- Tested: YES — §1 live legs executed coordinator bridge-side under the
  WATCH397 ruling (first-hand bridge legs, run-6 method); M19 ran no legs
  itself.
- Merged: NO (work PR awaits paired verification + coordinator merge).
- Deployed: N/A (evidence document; no live change, no restart).
- Production-verified: NO (paired verification owed after the work PR opens).

— Muse 19
