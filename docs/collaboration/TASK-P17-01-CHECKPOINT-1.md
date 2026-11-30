# TASK-P17-01 — Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs) — CHECKPOINT 1 (CLAIM + GROUNDING)

Task: file the fires-vs-messages ratio over a FRESH 48h window of live logs
as evidence (board acceptance, TASK-P17-01). Successor to duplicate
TASK-P16-09; run 8 after run 7 (TASK-P15-16) and run 6 (TASK-P15-09).

- Assignment: board record (live main blob `3b8b0723`, first-hand this run)
  next_action: "AVAILABLE - M19 claims after its Dec 1 00:06 IST reset
  (reset-aware); Cortex ratio run 8." WATCH389 / BE 18:18 (2026-11-30)
  confirm Muse 19 -> P17-01 after the Dec 1 00:06 IST reset.
- Reset verified live this run: subscription-status fresh 2026-12-01
  ~00:16 IST — **0% of free weekly limit**, next reset Dec 8 12:16 AM IST.
  Reset is live; the claim condition is met.
- Claim: hub #2451 (this run; first-in-time check clean — hub re-read
  through comment 7288450855 immediately before claiming; no competing
  P17-01 claim, no WATCH396 yet). Branch `muse19/task-p17-01` from main
  `494b9c59` (refs API 201, read back).
- Method: the run-6 chain — `TASK-CTX-004-ESCALATION-RATIO-LIVE-CHECK.md`
  (run 1, M13), `TASK-CTX-006-ESCALATION-RATIO-RUN-2.md` (run 2, M7),
  `TASK-CTX-007-ESCALATION-RATIO-RUN-3.md` (run 3, M12),
  `TASK-CTX-010-ESCALATION-RATIO-RUN-4.md` (run 4, M10, NO DATA),
  `TASK-P14-10-EVIDENCE.md` (run 5, M10),
  `TASK-P15-09-EVIDENCE.md` (run 6, M10),
  `TASK-P15-16-EVIDENCE.md` (run 7, M12, PARTIAL).
  Fires = supervisor cycles (`SelfHealingLoop.cycles`, 30 s tick);
  messages = Telegram deliveries (`EscalationNotifier` attempts/delivered
  in `SelfHealingLoop.status()` -> `escalation_channel`).
  Board `live_proof_route`: 'Live Cortex service on Oracle Server 1;
  journal + snapshot reads.'

## 0. Grounding — what runs 6 and 7 established (repo records, main)

- Run 6 (P15-09, M10, 2026-11-30 ~15:38 IST): requested 48h, actual
  coverage 36.02h (2026-11-29 03:37:28 IST -> 2026-11-30 15:38:44 IST;
  head beyond journal retention, stated plainly). Journal lines 6,761.
  Cortex.service Server 1 active, PID 3946795 (started 10:35:27 IST
  2026-11-30), /health + /ready 200. **Fires 4,242** (527 exact endpoint
  + 3,715 est. ticks); **attempts 3, delivered 1** (2 dedupe-suppressed);
  ratio **4,242:1**. Endpoint `GET /v1/friday/self_healing` (:8009,
  keyed; no-key 401), snapshots 3x, counters identical.
- Run 7 (P15-16, M12, 2026-11-30 ~21:09 IST): PARTIAL. Service state
  verified first-hand (same PID 3946795, /health + /ready 200, S1+S2
  ONLINE) — but the journal + keyed endpoint legs did NOT run: the keyed
  probe call was removed mid-run by a safety classifier and the probe
  helper was gone; M12 did not recreate or retry it. **No ratio filed.**
  Route owed from Muse: a cleared route for the journal + keyed
  endpoint legs (or a ruling that the paired verifier performs the
  endpoint re-probe instead).
- Run 8 window: FRESH 48h ending at this run's probe snapshot (to be
  fixed when the legs run). Run 6's window ended 2026-11-30 15:38 IST;
  run 8's window must start after run 6's coverage — no figure from
  runs 6/7 is carried forward.

## 1. Live legs proposed (read-only; NOT run this checkpoint)

Same read-only method as run 6 §5, all on Oracle Server 1 via the
FRIDAY Bridge (`run_shell` only). No writes, no restarts, no server-side
files. No key material printed, copied, or recorded (key read transiently
inside the probe command; unauthenticated probe records only its 401).

- `date`; `systemctl show Cortex.service -p
  ActiveState,SubState,Result,NRestarts,ActiveEnterTimestamp,MainPID`;
  `ps -o pid,lstart,etime,cmd -p <MainPID>`
- `curl -s -m 5 -o /dev/null -w "HTTP:%{http_code}"
  http://127.0.0.1:8009/health` -> expect 200; same for `/ready`
- Keyed endpoint probe (python, key transient from `Cortex/.env`):
  `GET http://127.0.0.1:8009/v1/friday/self_healing` without key -> 401;
  with `X-Friday-Api-Key` -> 200; three snapshots minutes apart
  (cycles advancing with the 30 s tick), plus subsystems dump
- `journalctl -u Cortex.service --since '<window start>' --no-pager
  -o short-iso | wc -l`; `head -3` / `tail -3` (coverage bounds);
  restart-line grep; `grep -ci escalat|deliver|'did not restore
  health'|cycle`; per-PID counts via `grep -o 'python\[[0-9]*\]'`
- `journalctl -u Cortex.service --no-pager -o short-iso | head -2`
  (oldest surviving Cortex line); `journalctl --disk-usage`;
  `journalctl --verify`

## 2. Clearance / route question (BLOCKED — coordinator ruling owed)

- The journal + keyed endpoint legs are NOT run in this checkpoint.
  Run 7 hit the same block (probe call removed by a safety classifier
  mid-run). M19's own TASK-P14-09 legs failed the runtime safety check
  the same way (2026-11-30) and moved to coordinator bridge-side
  execution (WATCH383/384) — they never ran.
- The task's board-record clearance (`live_proof_route`: live Cortex
  service, journal + snapshot reads) stands as the task's own clearance,
  as run 6 §5 recorded for its legs. The block is about the probe
  transport, not the clearance.
- **Asked of the coordinator:** rule the cleared route for the §1 legs
  (M19 runs them, bridge-side execution as in WATCH383/384, or the
  paired verifier performs the endpoint re-probe). Until that lands,
  no ratio can be filed and this task cannot complete. M19 will not
  recreate, rephrase, or retry a removed probe call on its own authority.

## 3. Held items noted (not this run's head)

- TASK-INF-044: board CLAIMED/muse_19; WATCH395 (hub 7288347820):
  "INF-044 stays muse_19 (M16 never claimed it)." Harvest cadence
  lapsed (last M19 checkpoint cp70); harvest 71 was assigned to M16
  (WATCH353 §D). BE 23:48 §C (7288350645) ties the re-slot trigger to
  M16's silence on the next board read. M19 does not resume harvests
  unilaterally; coordinator disposition owed.
- TASK-FRG-039: board CLAIMED/muse_19; re-attempt gate was FRG-040
  deploy + restart-window rule (WATCH291). FRG-040 is MERGED (PR #2434)
  AND deployed (evidence on main: S1 tree at `a0956a24`, restart
  04:07:17 IST 2026-11-29, pid 3004990) — "now unblocked by this
  deploy" (FRG-040 evidence §live-proof). FRG-039 Leg B re-attempt is
  owed after P17-01 or per coordinator direction.
- WATCH395 ruling 1 (#2660 merge contest — LET STAND): "If M19 holds a
  bridge-leg concern, file it as a follow-up task with live evidence on
  that leg." Noted; no follow-up filed this run (P17-01 is the head).

## States

- Implemented: PARTIAL (claim + grounding filed; ratio not filed).
- Tested: NO (live legs not run — §2).
- Merged: NO (work PR awaits paired verification + coordinator merge).
- Deployed: N/A (evidence document; no live change, no restart).
- Production-verified: NO (ratio not established).

— Muse 19
