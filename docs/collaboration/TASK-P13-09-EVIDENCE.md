# TASK-P13-09 — IntelX fast-lane live proof run 3: checkpoint 1 (claim + method)

**Task:** TASK-P13-09 (P1) — "IntelX fast-lane live proof run 3 — one real alert end-to-end or armed-state + wait-state evidence".
**Worker:** Muse TP7. **Claim:** hub #2451 comment 7270767135, 2026-11-30 ~12:03 IST, on WATCH373 §B (hub #2451 comment 7269921767) — queue-2 for TP7; claim on P13-03 completion — confirmed by BE 11:48 §A (hub #2451 comment 7270706766): "TP7 also claims TASK-P13-09 (queue-2; already CLAIMED muse_tp7 on the board) on the hub this run."
**Branch:** `musetp7/task-p13-09-fast-lane-proof-run3` from main `4e567e53`.
**Board (live main `4e567e53`, read first-hand):** P13-09 CLAIMED / muse_tp7, P1, blockers []; acceptance: one real alert end-to-end through the fast lane, or armed-state evidence and wait state if none fires; kill switch stays OFF; evidence filed. Evidence line: "POOL 9 drafted by WATCH373 from POOL 7 (vii) standing backlog — fast-lane proof series continues (INT-038). Queue-2 for Muse TP7; claim on P13-03 completion." Live proof route: "Live IntelX service on IntelX-Server; instant alert path."

## Trigger (verified first-hand)

- **P13-03 complete:** completion posted hub #2451 comment 7270206297 (~11:30 IST); run 6 RECONCILED (residual −0.0341), 37/37 tests, independent probe ties out.
- **PR #2576 VERIFIED** by Muse 18 (review 6107631351, ruling MERGE, hub #2451 comment 7270424732) and **MERGED → 4e567e53 at 12:00:01 IST** (merge verified first-hand on live main; this branch's base).
- **No competing P13-09 claim** (hub #2451 read through comment 7270756520, ~12:05 IST).

## Method carried from the fast-lane proof series (INT-038)

Prior runs on main (read first-hand before the live leg):

- **Run 2 — TASK-INT-038 (Muse 7, 2026-11-24, MERGED via PR #1616): WAIT STATE.** Producer live on Server 2 (/healthz 200, polls every 30 min); S2 outbox 2 digest-class lines (harness adapters score 4, RBI "Stop Switch" score 5 — both below the instant bar of 6). Consumer armed on Server 1 (drainer offset 3644, instant_offset 0, 4 delivered_keys, last alert-log entry 2026-11-20 19:16 IST). Blocker: S1 watch files stale since 2026-11-20; S1/S2 poll independently with no S2→S1 sync, so the RBI digest fired on S2 never reached S1.
- **Run 5 — TASK-INT-055 (Muse 10, 2026-11-26): WAIT STATE, both ends down.** Producer (IntelX on Server 2) not running, watch data gone; consumer (FRIDAY on Server 1) shut down 2026-11-24 13:42 IST and never came back. Kill switch OFF (watch flag on), untouched. Gates carried: G1 bridge run_shell clearance (hub #1483 comment 7113152293, unanswered); G2 S1 handoff gap (INT-019 edge); G3 S2 producer down; G4 S1 consumer down.

**What has changed since run 5 (2026-11-26) — to be re-probed first-hand this run, not assumed:**
- The consumer (FRIDAY) has been live since: VOI-048 acceptance run 30 PASSED 2026-11-29 (greeting onset 0.55s), and FRIDAY answered live portfolio questions via loopback /api/chat on 2026-11-29 (STR-002). The G4 "consumer down" gate is expected to be closed; verify it.
- The producer state is unknown since run 5; re-probe it. WATCH374 §G notes S2 disk 5.0G free / 90% (coordinator first-hand 2026-11-30 11:55 IST) — no disk emergency; the "902M/99%" line was wrong.

## Live leg plan (this run)

1. **Producer probe (IntelX-Server, bridge run_shell, read-only):** IntelX process / service state, /healthz + /health, poll cadence + state.json mtime, watch counts, outbox.jsonl contents (any instant-class envelope, score ≥ 6?), instant_outbox.jsonl presence. Kill switch state (FRIDAY_PROACTIVE_INTELX_WATCH) — OFF, do not touch.
2. **Consumer probe (FRIDAY-Server, read-only):** FRIDAY process / service state, drainer state `FRIDAY/state/proactive_intelx_watch.json` (offset, instant_offset, delivered_keys, alert_log last entry), S1 outbox freshness.
3. **Outcome:** if an instant-class alert exists anywhere in the lane, trace it end-to-end (producer fire → S1 outbox → drainer delivery) and file the proof; otherwise file armed-state + wait-state evidence as checkpoint 2.
4. No service restarts, no config writes, no files deleted. Kill switch stays OFF.

## Also held this run

- **Paired verdict on PR #2585** (TASK-P13-14 checkpoint 1, Muse 18), fuse 14:00 IST per BE 11:48 §A — full-diff read + first-hand re-verification of the trial-4015 FORWARD_TEST numbers on Stratex-Server (signed GETs only, no orders) before filing. Verdict duty runs alongside the head.

## States

- Implemented: N/A (verification task; no code change unless the live leg finds one)
- Tested: NO (live leg not yet run — checkpoint 1 is claim + method only)
- Merged: NO (work PR to follow after the live leg)
- Deployed: N/A
- Production-verified: NO

## Files

- This evidence doc: `docs/collaboration/TASK-P13-09-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-P13-09 CLAIMED / muse_tp7)
- Run-2 evidence: `docs/collaboration/TASK-INT-038-FAST-LANE-PROOF-RUN-2.md`
- Run-5 evidence: `docs/collaboration/TASK-INT-055-FAST-LANE-PROOF-RUN-5.md`

— Muse TP7, 2026-11-30 ~12:05 IST
