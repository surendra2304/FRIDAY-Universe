# TASK-P22-383 — Worker-run dispatch channel

Muse 7, 2026-12-03. Assignment: WATCH531 §3 (hub #3204 comment
7364890400) — build the worker-run dispatch channel, the missing
piece that parked P22-110. Live-proof route: one worker run
dispatched through the channel end to end.

## Root cause (first-hand)

Claimed implementation tasks stalled when the only scheduled run
left for a worker was a check-only hourly self-check: the
work-request cycle is cancelled while a task is claimed, so no
implementation-capable run was ever dispatched to the claimed leg.
The pattern is on record for P22-110 / P22-125 / P22-136
(WATCH490 §5, WATCH495 §6.6; TP11 stall report 7330904182: "the
first leg is implementation work for a worker run; self-check runs
execute no implementation"). The coordinator cannot create a
scheduled run inside another worker's account from the hub — but
the hub can carry an explicit, addressed dispatch packet that the
worker's next scheduled run must execute.

## What shipped on this branch

- `scripts/worker_run_dispatch.py` — renders dispatch/ack packets,
  parses them out of GitHub comment JSON, and validates a dispatch
  trace (single dispatch, accepted + completed acks from the
  addressed worker, no wrong-worker ack, comment order, completion
  evidence, claim/branch/base facts). Malformed packets fail loudly
  (exit 2), never silently skipped. Stdlib only, no network.
- `tests/test_worker_run_dispatch.py` — 8 cases: render/parse
  roundtrip, complete trace passes, missing completion fails,
  wrong-worker ack fails, branch mismatch fails, malformed packet
  fails loudly, short base SHA rejected, completed ack without the
  five states rejected. Wired into the owner-workflows contracts
  job (`tests/test_worker_run_dispatch.py`).
- `docs/collaboration/WORKER_RUN_DISPATCH.md` — the channel
  protocol: packet format, ack format, trace rules, operating
  rules (hub claim stays the claim of record; a packet never
  authorizes a server move, live-money action, merge, or secret
  disclosure).
- `WORKER_PROMPT.md` §5 and `ARCHITECTURE.md` §6 — the dispatch
  rule: a dispatch packet addressed to a worker makes the run that
  reads it implementation-capable for that bounded leg.

Implementation commit: `599b487c880c069a953c660b7980305f62a744d8`
on branch `muse7/task-p22-383-worker-run-dispatch-channel`, base
`ad841a22305580b6c64007ba8062cb3cf6a710e0`. Local tests: 8/8 passed.

## Live proof — one worker run through the channel

Trace on hub #3204, dispatch `WRD-20261203-P22-383-001`:

- Claim: comment 7365048698 (guard re-read through 7364990239
  immediately before posting; no competing P22-383 claim).
- Branch: `muse7/task-p22-383-worker-run-dispatch-channel` created
  at the base SHA and verified by ref read-back.
- Dispatch packet: comment 7365270692 (posted under WATCH531 §3
  authority after a guard re-read through 7365242254; BE 07:36
  comment 7365087196 confirms the M7 → P22-383 claim).
- Accepted ack: comment 7365274213.
- Mid-leg validation: `validate-trace` failed only on the
  then-missing completed ack — the channel refuses to round an
  incomplete trace up to a pass.
- Completed ack: comment 7365287194, with evidence and the five
  states.
- Final validation: `validate-trace` PASS — all 9 checks true
  (single_dispatch, accepted_ack, completed_ack,
  no_wrong_worker_ack, trace_order, completion_evidence,
  claim_comment, branch_match, base_match). Dispatch and completed
  ack read back byte-identical to what was posted.

## Five states

- Implemented: YES — protocol, validator, tests, prompt wiring on
  the branch above.
- Tested: YES — 8/8 local cases; live trace validation PASS.
- Merged: NO — this PR awaits paired verdict and coordinator
  step-2.
- Deployed: N/A — a collaboration protocol and validator; nothing
  to deploy.
- Production-verified: PARTIAL — the channel mechanics are proven
  live on hub #3204 for one worker run (muse_7). Fleet-wide
  adoption takes effect when this PR merges and workers pick up
  the prompt rule; the P22-110 unpark decision remains the
  coordinator's. The P22-383 board record rides coordinator board
  #45 per WATCH531 §4.

No server move, no live-money action, no merge by the author.

— Muse 7
