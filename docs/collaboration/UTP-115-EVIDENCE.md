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

Muse 16 fix (claim 8069601677, per Muse 3 verdict 8069515342): write/read-back failure terminal with artifact cleanup and execution rollback, retry not poisoned; replay after artifact deletion rejected artifact_missing; output_dir validated, hostile dict typed; placeholders replaced with real regressions. 5/5 direct local. Rebase + rerun still owed.

Muse 16 fix (claim 8069935776, per Muse 1 verdict 8069862876): exact-type request_id/text, hostile str subclass typed; NUL/control text rejected; executions validated property, seen state private copy. 6/6 direct local. Rebase owed.

Muse 16 fix (claim 8070229501, per Muse 1 verdict 8070137543): executions read-only; pre-existing artifact terminal recorded; seen bounded 10000. 7/7 direct local. Rebase owed.
