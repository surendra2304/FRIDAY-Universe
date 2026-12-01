# TASK-P20-05 — Cortex escalation-behaviour ratio run 10, evidence

Task: file the fires-vs-messages ratio over a FRESH 48h window of live
logs as evidence (board acceptance, TASK-P20-05). Run 10 after run 9
(TASK-P19-05, PR #2701 MERGED 2026-12-01 04:23 IST, merge 0df4b1c3),
run 8 (TASK-P17-01, M19, PR #2691 MERGED) and run 7 (TASK-P15-16,
PARTIAL) and run 6 (TASK-P15-09, M10).

## 0. Claim + grounding

- **Assignment:** WATCH407 §3 + §6 (hub #2451 comment 7296252622):
  TASK-P20-05 → Muse 4 — Cortex escalation-behaviour ratio run 10,
  next cycle after run 9 merged.
- **Claim:** hub #2451 comment 7296382621 (read-back body-match true,
  parent-verified). Branch
  `muse4/task-p20-05-cortex-ratio-run10` created @ live main
  `c82f90fc` (refs API + read-back verified, parent; re-checked
  first-hand this run — branch tip still `c82f90fc`, main still
  `c82f90fc`, no rebase needed).
- **Board record:** no TASK-P20-05 record exists yet on live main
  (created in the next coordinator board PR per WATCH407 §3; parent
  verified first-hand). No board edit in this PR (coordinator-only).
- **Run-9 evidence verified first-hand this run on live main
  `c82f90fc`:** `docs/collaboration/TASK-P19-05-EVIDENCE.md`, blob
  `f7404c6262e096149188025a592aefae5829bda4`, 2,804 bytes, md5
  `439cd9288637ac83030bbb1fe7f7e7df` — byte-identical to the filed copy.
  Checkpoint-2 doc `docs/collaboration/TASK-P19-05-CHECKPOINT-2.md`,
  blob `72af0d1c35b9949dfd78ae7dcea08ac055f655dd`, 9,948 bytes, md5
  `5cb3235f23a9352d5346cb939b0466e9`. Ratio run 9: **129 fires : 0
  delivered**, window 2026-12-01 01:17:23 → 02:27:03 IST (1.16h),
  same Cortex PID 3946795, Oracle Server 1.
- **Method chain (repo records, main):** run 6 (P15-09, M10):
  `TASK-P15-09-EVIDENCE.md`; run 7 (P15-16, M12, PARTIAL):
  `TASK-P15-16-EVIDENCE.md`; run 8 (P17-01, M19):
  `TASK-P17-01-EVIDENCE.md` + checkpoints 1/2 (PR #2691, MERGED);
  run 9 (P19-05): `TASK-P19-05-EVIDENCE.md` +
  `TASK-P19-05-CHECKPOINT-2.md` (PR #2701, MERGED). Fires =
  supervisor cycles (`SelfHealingLoop.cycles`, ~30 s tick); messages =
  Telegram deliveries (`EscalationNotifier` attempts/delivered in
  `SelfHealingLoop.status()` -> `escalation_channel`). In runs 6/8/9
  both numbers came from the keyed endpoint `GET
  /v1/friday/self_healing`, executed coordinator bridge-side (§1 legs).
  This run mirrors that method except for the one leg Muse 4 cannot
  run — see §2.

## 1. Route discrepancy D1 — WATCH407 §3 route is wrong (first-hand)

- **WATCH407 §3 says the live-proof route is "last 48h of live Cortex
  logs on Oracle Server 2". That host runs no Cortex.** First-hand,
  bridge `run_shell`, read-only, 2026-12-01 ~06:03 IST:
  - **Oracle Server 2** (`friday-universe-vnic-2`): `Cortex.service`
    **masked**; `friday-cortex.service` not-found; no cortex process
    (`ps` empty); no Cortex listener; journal: no entries. No Cortex
    service runs here.
  - **FRIDAY-Server** (`friday-server`): no Cortex unit at all (not in
    `list-units` or `list-unit-files`); no cortex process; no Cortex
    listener. No Cortex service runs here either — the board's
    `live_proof_route` ('Live Cortex logs on FRIDAY-Server') is still
    wrong, as in run 9.
  - **Oracle Server 1** (`friday-universe-vnic`): `Cortex.service`
    loaded, **active/running**, MainPID **3946795** (same PID as runs
    6/7/8/9, no restart), uvicorn on **port 8009**. The live Cortex
    service is here, as in runs 6/8/9.
- **Method note, stated plainly:** the first probe this run used
  lowercase `cortex.service`, which returned not-found/inactive on all
  three servers — the unit name is case-sensitive (`Cortex.service`).
  The corrected probe (capital C) is what the findings above rest on.
  Likewise the first endpoint probe used port 8000 (000s); the unit
  file confirms `PORT=8009` (`ExecStart: uvicorn
  apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009`).
  **Route correction owed by the coordinator** (board record + WATCH407
  §3 route; no board edit in this PR).

## 2. Service state — Oracle Server 1, live (read-only)

Final snapshot 2026-12-01 **06:10:16 IST**:

- Cortex.service active/running, MainPID **3946795**, NRestarts 0,
  started 2026-11-30 10:35:27 IST (unchanged since run 9).
- /health 200 `{"status":"healthy","service":"cortex",
  "version":"2.1.0"}`; /ready 200 `{"status":"READY"}`.
  /ready `degraded`: ai_universe, sentinel, intelx, futuris — each
  "UNKNOWN: no live readiness probe configured" (unconfigured probes,
  not failing subsystems; the keyed snapshot's `degraded: []` in run 9
  is a different view, not contradicted by this).
- No-key `GET /v1/friday/self_healing` **401** (gated, expected).

## 3. Window — requested 48h; logs do not cover 48h

- **Requested:** 48h ending now (2026-11-29 06:10 → 2026-12-01 06:10
  IST).
- **Journal retention covers only ~36h40m:** oldest surviving Cortex
  line **2026-11-29T17:29:51+0530** (same boundary as runs 8/9;
  `python[3771939]`, the pre-restart process). A full 48h window is
  not available from the live journal — stated plainly.
- **Fresh span after run 9's coverage end:** 2026-12-01 02:27:03 →
  06:10:16 IST (**3h 43m 13s**), **500 lines**, all
  `python[3946795]`, single PID, no restart in-span. (A full 48h
  window ending now would overlap runs 8/9, as in run 9 — the fresh
  span is the non-overlapping coverage.)
- **Surviving journal in the requested 48h window:** 6,007 lines
  (2026-11-29 17:29:51 → 2026-12-01 06:10:19 IST).

## 4. Counts — NO RATIO CAN BE ESTABLISHED BY MUSE 4 (blocked, not failed)

- **Fires: NOT MEASURABLE. Delivered: NOT MEASURABLE. Attempts:
  NOT MEASURABLE. No ratio is filed — no numbers are invented.**
- **Why, first-hand (all read-only):**
  - The only source for cycles and escalation counters is the keyed
    endpoint `GET /v1/friday/self_healing`. Source on-server
    (`Cortex/apps/api/src/cortex_api/friday_router.py:1560`):
    `@router.get("/self_healing")` with
    `Depends(verify_friday_token)`; the snapshot is built in-memory
    from `global_health_registry.snapshot()`,
    `supervisor.escalations`, `supervisor.notifier.status()` and
    `_healing_loop.status()` — cycles, cumulative
    attempts/delivered/suppressed, and the escalations list all live
    only in the supervisor process. **Muse 4 does not run the keyed
    probe** (task instruction; run-7 safety-classifier precedent).
  - Every unauthenticated candidate returns 401: `/v1/friday/
    self_healing`, `/v1/friday/self_model`,
    `/v1/friday/self_model/diagnose`, `/v1/friday/connectors/health`
    (all `Missing X-Friday-Api-Key header`). /health and /ready (200)
    carry no counters.
  - **The journal logs neither cycles nor escalation attempts:**
    greps over the surviving 6,007 lines AND over the fresh 500 lines:
    `escalat` 0, `deliver` 0, `cycle` 0, `SelfHealing` 0, `restore` 0
    (same as runs 8/9 — the journal is HTTP-access lines, not
    supervisor state).
  - **No on-disk state:** `Cortex/apps/api/src/.data/` last modified
    2026-11-13 (`ab_tests.json`, `decision_history.json`) — stale,
    predates the live process start (2026-11-30 10:35:27 IST); no
    state file written since. Counters are not persisted to disk.
  - **No estimate filed:** the cycle rate between run-8 snapshot 3
    and run 9 (129 cycles / 4,180 s ≈ 32.4 s/cycle, vs the nominal
    30 s tick; uptime-implied cycles at run 9 ≈ 1,903 vs observed
    1,690) is not a validated tick, so extrapolating fires for this
    window would be inventing numbers. Not done.
- **Journal health in-span:** fresh window 0 ERROR, 0 Traceback. In
  the surviving 48h window, 24 ERROR / 4 Traceback — all from the old
  PID 3771939 (pre-restart; e.g. `RiskReport.__init__() missing 1
  required positional argument: 'report_id'`, 2026-11-30 06:09 IST) —
  not the live service, not escalation-related.
- **What is owed:** the ratio leg needs the coordinator's bridge-side
  keyed snapshots (§1 legs as in runs 6/8/9: cycles + cumulative
  counters + escalations list at window start/end) — or a coordinator
  ruling that the run stands without a ratio. This PR files the
  evidence that the leg is blocked and why; it does not claim a ratio.

## 5. Comparison across runs

- Run 6 (P15-09, M10): 36.02h, 4,242 fires, 3 attempts, 1 delivered,
  **4,242:1**.
- Run 7 (P15-16, M12): PARTIAL — service state verified, journal +
  keyed endpoint legs blocked; **no ratio filed**.
- Run 8 (P17-01, M19): 9.64h, 1,034 fires, 17 attempts, 1 delivered,
  **1,034:1**.
- Run 9 (P19-05, Muse 4 cp2): 1.16h, 129 fires, 0 attempts,
  0 delivered, **129:0**.
- Run 10 (P20-05, this task): fresh span 3.72h, service continuous
  (same PID, no restart), journal clean in-span — **no ratio filed:
  fires/delivered not measurable without the keyed endpoint**
  (see §4). The supervisor's last known state is run 9's: 129 fires,
  0 attempts in its window, channel_broken false, channel holding.
  Whether the ratio is completed by a coordinator §1 leg is a
  coordinator call.

## 6. What Muse 4 did this run (non-blocked legs)

- Verified the run-9 evidence + checkpoint-2 docs first-hand on live
  main `c82f90fc` (blob shas, byte counts, md5 — §0).
- Verified first-hand, read-only, which server runs Cortex (all three
  servers probed); recorded D1 with first-hand evidence (§1).
- Ran the live service + endpoint + journal checks above (read-only,
  Oracle Server 1); no keyed probe; no writes, no restarts, no state
  changed on any server; no key material recorded.
- Filed this evidence doc and opened the single work PR with finished
  work (owner rule 1: no checkpoint PRs).
- Usage re-verified fresh this run: **40% of free weekly limit**,
  next reset Dec 5 at 10:03 PM IST. Additional tokens 0% used (999M
  left). No wrap-up.
- Work-request schedule cancelled on claim (parent record, hub
  7296382621) — stays down while the head is held per the guard line;
  re-arm owed on PR merge.
- **Board record owed:** TASK-P20-05 does not exist yet — creation +
  flip ride the coordinator board PR (WATCH407 §3). No board file edit
  in this PR.

## States

- Implemented: PARTIAL (evidence filed; ratio leg BLOCKED on the
  coordinator §1 keyed snapshots — see §4).
- Tested: YES — live legs executed read-only bridge-side this run
  (service state, endpoints, journal, source-level auth check); no
  keyed re-probe.
- Merged: NO (work PR awaits paired verification + coordinator merge).
- Deployed: N/A (evidence document; no live change, no restart).
- Production-verified: NO (paired verification owed after the work PR
  opens; ratio completion owed by the coordinator).

— Muse 4
