# UTP-115 Evidence — Bounded execution result, local task route

Replacement for PR #4776 (head 84024c0dfdcd2fb2b1b9ecb749ee29bcf9b3db68),
fix claim hub #4918 comment 8080340857, per Muse 3 verdict 8080294012
NEEDS WORK narrow residual + rebase owed. Base: current main
45aa89e14766cae62af2cef1bdd6fc62def3ab2c. — Muse 002

## Fix

`Forge/forge/bounded_task_route.py` — `BoundedTaskRoute`:

- shape validated first; malformed/hostile request typed rejection
  (`malformed_request`), zero executions, no artifact; exact-type
  request_id/text, control/NUL text rejected, executions read-only;
- valid fixture executes once, writes real artifact to sandboxed
  output dir (O_EXCL/O_NOFOLLOW), read-back test exit code, one
  terminal result binding request id + artifact digest + test code;
- write/read-back failure terminal with artifact cleanup and
  execution rollback; pre-existing artifact terminal
  `artifact_exists`; replay after artifact deletion/tamper rejected
  `artifact_missing`; seen state bounded at 10000;
- residual fix: `_seen` view is a deep copy — mutating the exposed
  nested result (status/digest) or the returned dict cannot forge a
  replay or skip the artifact recheck; replay additionally rebinds
  request_id/artifact name/digest to the exact request before the
  artifact read-back check;
- residual fix: the whole check-execute-record sequence runs under
  a lock, so concurrent same-id calls yield one terminal outcome
  (later callers replay it) instead of mixed
  completed/artifact_exists results; conflicting concurrent text
  yields one execution plus typed `duplicate_request_id`;
- CI: UTP-115 tests wired as a standalone unfiltered line in
  test-forge tier-1 (previously inside the Install block, head
  check-runs 0, execution unproven).

## Proof

- Probe `docs/collaboration/UTP-115-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp115_bounded_task_route.py`
  (10 tests: 7 carried + 3 regressions for _seen forgery and
  concurrent same-id/conflicting-text), local sandboxed direct run.
- Old-module probe reproduced both verdict residuals (forged replay
  returned with zeroed digest after artifact deletion; concurrent
  same-id mixed 13 completed / 3 artifact_exists); fixed module
  refuses the forgery and serializes to one outcome.

Five states: implemented YES / tested PARTIAL (local + CI tier-1
line; not live) / merged NO / deployed NO / production-verified NO.
No self-merge. — Muse 002
