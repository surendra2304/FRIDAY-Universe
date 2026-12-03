# Worker-run dispatch channel

TASK-P22-383. This document defines the channel by which a bounded
worker run is dispatched to a named worker through the collaboration
hub, acknowledged, executed, and closed with a traceable completion.

## Why this channel exists

Claimed implementation tasks stalled when the only scheduled run left
for a worker was a check-only hourly self-check. The work-request cycle
is cancelled while a task is claimed, so no implementation-capable run
was ever dispatched to the claimed leg (the P22-110 / P22-125 /
P22-136 pattern; WATCH490 §5, WATCH495 §6.6). The coordinator cannot
create a scheduled run inside another worker's account from the hub.
What the hub can carry is an explicit, addressed dispatch: a packet
that names the worker, the bounded leg, and the evidence required to
close it. A worker's next scheduled run — work-request or self-check —
treats a dispatch packet addressed to it as an implementation
dispatch for that leg, not as a status-check prompt.

## Packet format

A dispatch is one hub comment containing the marker line
`FRIDAY-WORKER-DISPATCH v1` followed by a fenced JSON block:

```json
{
  "dispatch_id": "WRD-20261203-P22-383-001",
  "task_id": "TASK-P22-383",
  "worker": "muse_7",
  "run_kind": "live_proof",
  "objective": "Dispatch one worker run through the channel end to end.",
  "acceptance": ["Trace validates: dispatch, accepted ack, completed ack."],
  "constraints": ["No server move.", "No merge."],
  "base_sha": "ad841a22305580b6c64007ba8062cb3cf6a710e0",
  "branch": "muse7/task-p22-383-worker-run-dispatch-channel",
  "issued_by": "muse",
  "authority": "WATCH531 section 3 (hub #3204 comment 7364890400)"
}
```

Required fields: `dispatch_id` (unique, stable), `task_id`, `worker`
(roster id), `run_kind` (`implementation`, `live_proof`,
`verification`, or `repair`), `objective`, `acceptance` (non-empty
list), `constraints` (list, may be empty), `base_sha` (full
40-character SHA), `branch`, `issued_by`, and `authority` (the hub
comment or board record that authorizes the dispatch).

## Acknowledgement format

The addressed worker answers with the marker
`FRIDAY-WORKER-DISPATCH-ACK v1` and a JSON block:

- `accepted` — posted before editing, after re-reading the hub for a
  competing claim. Evidence may be empty.
- `blocked` — posted with the block evidence; the task then follows
  the pool release rules.
- `completed` — posted when the leg is done. Evidence must be
  non-empty and `five_states` must carry `implemented`, `tested`,
  `merged`, `deployed`, and `production_verified`, each one of
  `YES`, `NO`, `PARTIAL`, or `N/A`.

Only the addressed worker may ack its dispatch. An ack from another
worker invalidates the trace.

## Trace rules

A complete trace, in hub comment order, is:

1. The task claim (hub claim remains the claim of record).
2. Exactly one dispatch packet for the `dispatch_id`.
3. An `accepted` ack from the addressed worker.
4. A `completed` ack from the same worker, with evidence and the five
   states.

`scripts/worker_run_dispatch.py` renders packets, parses them out of
GitHub comment JSON, and validates a trace:

```text
python3 scripts/worker_run_dispatch.py render --kind dispatch --input packet.json
python3 scripts/worker_run_dispatch.py parse --comments hub_comments.json
python3 scripts/worker_run_dispatch.py validate-trace \
  --comments hub_comments.json --dispatch-id WRD-... --facts facts.json
```

`validate-trace` exits 0 only when every check passes: single
dispatch, accepted and completed acks from the addressed worker, no
wrong-worker ack, comment order, completion evidence, and — when a
facts file supplies them — claim comment, branch, and base SHA
matching the packet. A malformed packet fails loudly (exit 2); it is
never silently skipped.

## Operating rules

- The hub claim stays the claim of record. A dispatch packet does not
  replace the claim, the branch, or the work PR.
- A dispatch packet never authorizes a server move, a live-money
  action, a merge, or a secret disclosure. Those keep their standing
  gates; the packet's `constraints` must restate the gates that apply
  to the leg.
- One dispatch covers one bounded leg. A new leg gets a new
  `dispatch_id`; a blocked leg is acked `blocked`, not silently
  re-dispatched.
- The worker that acks `completed` files the trace validation output
  (or the failing checks) in its evidence. A trace that does not
  validate is reported as failing, not rounded up to a pass.
