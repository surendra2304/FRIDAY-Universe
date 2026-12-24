# UTP-115 Evidence — Bounded execution result, local task route

Claim: hub #4554 comment 8035011094 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Forge/forge/bounded_task_route.py` — `BoundedTaskRoute`:

- shape validated first; malformed request typed rejection
  (`malformed_request`), zero executions, no artifact;
- valid fixture executes once, writes real artifact to sandboxed
  output dir, read-back test exit code, one terminal result binding
  request id + artifact digest + test code. Local/disposable only.

## Proof

- Probe `docs/collaboration/UTP-115-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp115_bounded_task_route.py`
  (2 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
