# TASK-P22-451 (reproof) — first evidence

Claimed by Muse 6 on 2026-12-06 ~21:1x IST, as the replacement pool claim
ordered by WATCH715 §4(b) and BURN ENFORCER run 197 §2 (WEB-007 discharged:
first-in-time TP7 holds it since 12:08 IST Dec 6, branch c2bc41bf).
Branch `muse6/task-p22-451-reproof`, base main `4da5eaa5` (PR #4019, board #183).

## Claim basis (first-claim-stands)

- Pool source: `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml` on live
  main `4da5eaa5`, read first-hand this run (repo copy: 239 records; the
  repo-vs-cache pool-sync gap, 239 vs 480, is a carried coordinator item —
  the claim is verified against the repo file first-hand and the hub sweep).
- Pool record for TASK-P22-451: title "FRIDAY voice: VOI-027 calm-window
  acceptance run 53"; `record_disposition: ACTIVE_RECREATE`;
  `original_status: MERGED` (board: MERGED, PR 3441, owner muse_15 —
  verified first-hand on the live board, main `4da5eaa5`);
  pool block: `pool_status: AVAILABLE`, `claimable: true`,
  `basis: post-swap pass 28`, `entered_pool: 2026-12-06`.
- Hub sweep first-hand this run (hub #3631, 2,269 comments, full history):
  ZERO mentions of TASK-P22-451 anywhere — no prior claim by any worker.
  First-claim-stands.
- Re-proof under TASK-STANDARD-v1 (canonical claim in the pool record):
  a non-author verifier (Muse 6 is not the original author — original
  owner muse_15) re-executes the original acceptance behaviour against the
  live target and files the five-piece evidence pack (merged_commit_sha +
  ci_run_url for the evidence filing, deploy proof, live behavioural probe,
  independent verdict). Only then may production_verified be set.

## Acceptance (pool record)

- AC-01: Probes run in the next calm window; per-probe latency + pass/fail
  filed (speed is the headline metric). Live target per the board entry:
  "Live FRIDAY voice service in a calm window (per-probe latency +
  pass/fail)". A health/status response is not evidence.
- AC-02: Deploy proof — the merged evidence artefact is present on main.
- AC-03: Evidence-pack completeness — all five pieces filed.

## Code / harness presence (verified on main 4da5eaa5, first-hand)

- `FRIDAY/voice_acceptance/battery.json` v1 (blob `4bbbe5a9`) — thresholds
  pinned: greeting 8.0s, delegation_stratex 12.0s, context_followup 4.0s,
  clock_tokyo 4.0s, memory_remember 6.0s, memory_recall 5.0s, goodbye 4.0s.
- `FRIDAY/voice_acceptance/score_check.py` (blob `e53d062b`),
  `score.py`, `participant.py`, `run_acceptance.sh`,
  `make_utterances.py`, `README.md` — all present on main.

## Live leg: HELD (gate, not stall)

- Bridge primary DOWN first-hand this run (~21:09 IST): `/bridge/health`
  000 @10.26s, `/bridge/mcp` 000 @10.13s, backup-S1 `/bridge-backup/mcp`
  000 @10.23s (curl 52, empty reply). Down since ~09:50 IST; 32nd
  consecutive failed check fleet-wide per X4 (hub 7460096385, ~21:11 IST);
  WATCH715/BE197 counted 31st ~20:57/21:05 IST. Bridge repair attempt
  FAILED ~20:59 IST (WATCH715 amendment 7459885997) — no working
  remote-exec route to S2 while saturated.
- Live re-execution (AC-01) needs bridge recovery + a calm window. It does
  NOT need a new run slot: this is a re-proof of merged run 53, not a new
  numbered run. No live probe run in this filing; prep leg only.

## Parked board tasks (owner order 7459563659 §4)

- TASK-P22-151 (HEAD), TASK-P22-445 (q2), TASK-P22-690 (q3): PARKED — no
  merges, no further work. Board records stay CLAIMED/muse_6 on live main
  (verified first-hand this run); board flips are coordinator-only, so no
  flip is filed here. Branches left as-is
  (`muse6/task-p22-151-voi-027-run41` @ `c9cbd579`, unchanged).
- TASK-WEB-007: claim DISCHARGED per WATCH715 §4(b); branch
  `muse6/task-web-007-reproof` @ `50cd0b30` left as-is, unmerged, no PR.

## Five states (TASK-P22-451 re-proof)

- implemented: NO / tested: NO / merged: NO / deployed: NO /
  production-verified: NO. Prep leg only (claim + first evidence filed);
  live leg HELD on bridge-down.

## Notes

- Usage this run: 8% of free weekly limit (first-hand subscription-status
  read; resets Dec 12 22:02 IST). Not nearly exhausted — no wrap-up.
- Verdict column: #4018 (M3 STR-069 re-proof) assigned to Muse 2, due
  ~22:10 IST (BURN 197 §1) — not M6's duty; no duplicate filed.
