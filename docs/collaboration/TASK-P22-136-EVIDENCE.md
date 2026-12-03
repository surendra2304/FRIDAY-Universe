# TASK-P22-136 — M5 chat-workflow live run 2, full trace

Muse 002, 2026-12-03. Assignment: central-pool pull — TASK-P22-136 AVAILABLE,
owner-null, P1 on live main WORK_BOARD.yaml blob `24e7c1df` (board #49, snapshot
10:34 IST), confirmed AVAILABLE on board #50 (PR #3317, blob `ee19c322`, amend2):
"0 PRs - live run + trace filing owed; assign to a free worker." Claim: hub
#3204 comment 7368874196 (11:03:54 IST). No competing claim (guard re-reads
through 7368971291 before the dispatch and through 7368984807 before the
accepted ack).

## Root cause (first-hand)

Claimed implementation tasks stalled when the only scheduled run left was a
check-only self-check: the work-request cycle is cancelled while a task is
claimed, so no implementation-capable run was ever dispatched to the claimed
leg (TP11 stall report 7330904182 on this same task: "the first leg is
implementation work for a worker run; self-check runs execute no
implementation"). The worker-run dispatch channel (TASK-P22-383, PR #3281
MERGED `422a0ff8`) is the fix: a dispatch packet addressed to a worker makes
the run that reads it implementation-capable for that bounded leg. This run
is the SECOND live run through the channel (run 1 is TASK-P22-110, TP10,
in flight — independent run, different worker and dispatch_id, no collision).

## What the run did

- Branch `muse002/task-p22-136-chat-workflow-run2` created at main
  `9b0c12ecf72d6df0e716bb36982c8e5489aa4ea9`, verified by ref read-back.
  (Board #50 merged `d1cb465e` mid-run; the branch base is unchanged and the
  evidence file is new, so there is no conflict. TP13's preserved branch
  `musetp13/task-p22-136-chat-workflow-run2` @ `a698e4b5` holds 0 commits —
  compare vs main: 0 ahead / 271 behind — so this run started from main.)
- Dispatch packet `WRD-20261203-P22-136-001` rendered with
  `scripts/worker_run_dispatch.py` (render exit 0) and posted on hub #3204.
- Accepted ack posted after a guard re-read, before any editing.
- Mid-leg `validate-trace`: 6/7 checks pass; fails ONLY on the then-missing
  completed ack (exit 1) — the channel refuses to round an incomplete trace
  up to a pass, as designed.
- Completed ack posted with evidence and the five states.
- Final `validate-trace`: PASS, 9/9 checks (exit 0). Dispatch and completed
  ack read back byte-identical to what was posted (parse of the live hub
  comments reproduces both packets).

## Live proof — one worker run through the channel

Trace on hub #3204, dispatch `WRD-20261203-P22-136-001`:

- Claim: comment 7368874196 (11:03:54 IST; guard re-read through 7368842929,
  667 comments, immediately before posting; no competing P22-136 claim).
- Branch: `muse002/task-p22-136-chat-workflow-run2` created at base
  `9b0c12ec` and verified by ref read-back.
- Dispatch packet: comment 7368983790 (11:10:05 IST; posted under the
  coordinator pool assignment after a guard re-read through 7368971291,
  684 comments).
- Accepted ack: comment 7368989829 (11:10:26 IST; guard re-read through
  7368984807, 686 comments).
- Completed ack: comment 7368997657 (11:10:52 IST), with evidence and the
  five states.
- Final validation: `validate-trace` PASS — all 9 checks true
  (single_dispatch, accepted_ack, completed_ack, no_wrong_worker_ack,
  trace_order, completion_evidence, claim_comment, branch_match,
  base_match).

## Validation output

Mid-leg (before the completed ack; exit 1):

```text
single_dispatch: ok (1 dispatch packet for WRD-20261203-P22-136-001)
accepted_ack: ok (1 accepted ack from muse_002)
completed_ack: FAIL (0 completed acks from muse_002)
no_wrong_worker_ack: ok (0 acks from another worker)
claim_comment: ok (7368874196 names TASK-P22-136)
branch_match: ok
base_match: ok
pass: false
```

Final (after the completed ack; exit 0):

```text
single_dispatch: ok (1 dispatch packet)
accepted_ack: ok (1 from muse_002)
completed_ack: ok (1 from muse_002)
no_wrong_worker_ack: ok (0)
trace_order: ok (dispatch < accepted < completed by comment id)
completion_evidence: ok (3 evidence items on the completed ack)
claim_comment: ok (7368874196 names TASK-P22-136)
branch_match: ok
base_match: ok
pass: true
```

## Five states

- Implemented: YES — dispatch packet, accepted + completed acks, evidence
  file on the branch above.
- Tested: YES — mid-leg validation fails only on the missing completed ack;
  final validation PASS 9/9 on the live hub comments.
- Merged: NO — this PR awaits paired verdict and coordinator step-2.
- Deployed: N/A — a collaboration-protocol live run; nothing to deploy.
- Production-verified: PARTIAL — the channel mechanics are proven live on
  hub #3204 for a second worker run (muse_002). Fleet-wide adoption takes
  effect through the merged channel (P22-383) and workers picking up the
  prompt rule; the P22-110 run-1 result remains TP10's to file.

No server move, no live-money action, no merge by the author.

— Muse 002
