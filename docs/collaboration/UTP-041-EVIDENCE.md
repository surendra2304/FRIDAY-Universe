# UTP-041 — stop final repair for unsettled and cancelled builds (replacement for PR #4382)

- Fix claim: `8088432361` on hub #4918 (2026-12-26).
- Superseded PR: #4382, exact head `51a2be6e69c7168cbf1c75c825898ba982c7865f`,
  stacked on unmerged #4381 head `91631897cd050d5c4abfa1296284f413d3b225d7`.
- Verdicts: Muse 5 hub `8075439465` NEEDS WORK / merge hold; Muse 3 formal
  review `6506163561` NEEDS WORK narrow + stack/rebase/CI owed.
- Replacement base: main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`.
  Composes with replacement #4954 (UTP-035, head
  `b7844be223f868c2d1d8fe452038f137660a2909`): the UTP-035 orchestrator /
  state-store / FRG-012 test / workflow changes are carried here so the
  guard and the invalid-graph receipt logic are proven together on main;
  #4954 is superseded by this PR if this merges first.

## Defects re-probed at exact head `51a2be6e`

Probe: `docs/collaboration/UTP-041-PROBE.py` (mock store/orchestrator/
verifier against `app.api.tasks._run_task_body`). At the old head:

- Deleted task, stale COMPLETED snapshot: verification, tracker and
  webhook all ran (1/1/1) for a nonexistent record — the
  `store.get_task(...) or final` fallback at both API re-reads.
- Deleted task, stale CANCELLED snapshot: tracker and webhook settled
  (1/1) for a nonexistent record.
- Re-read `RuntimeError` on a BLOCKED task: generic exception handler
  marked FAILED and fired `task_failed` (mark_failed 1, webhook 1) —
  paused work converted to failed on a transient read error.
- Head check-runs 0; the two guard tests live in `Forge/tests/staged/`,
  absent from the test-forge explicit list — CI collection unproven.
- PENDING/VERIFYING untested at both boundaries; API COMPLETED/FAILED
  controls untested in the supervised file.

## Fix

- `Forge/app/core/orchestrator.py`: post-loop guard re-reads persisted
  state before completeness/verify-repair/verdict; only COMPLETED/FAILED
  proceed. Deleted raises `ValueError`; a transient re-read error
  returns the last known state without repair (fail closed, no stale
  settled snapshot acted on). Carries the UTP-035 `_load_task_graph` /
  `_fail_invalid_graph` receipt logic from #4954 unchanged.
- `Forge/app/api/tasks.py`: every settlement re-read (post-run,
  post-verdict, post-sentinel, pre-tracker) goes through
  `_reread_persisted`, which fails closed on deletion or read error —
  no stale fallback, no verification/tracker/webhook, and no conversion
  to FAILED via the generic handler. The generic handler itself
  re-reads before marking FAILED: deleted/BLOCKED/CANCELLED tasks are
  preserved and no `task_failed` fires; an unreadable persisted state
  is left untouched. Genuine RUNNING failures still settle FAILED +
  `task_failed` (control-tested).
- `Forge/app/memory/state_store.py`, `Forge/tests/test_frg012_dag_drain.py`,
  `docs/collaboration/UTP-035-EVIDENCE.md` / `UTP-035-PROBE.py`: carried
  from #4954 for composition (see above).
- `.github/workflows/friday-universe-ci.yml`: standalone unfiltered
  lines in test-forge tier-1 for `tests/test_frg012_dag_drain.py`
  (from #4954) and both UTP-041 staged guard files.

## Tests

Isolated archives on S2 (main + composed files, byte-exact sha256 vs the
published tree; old head archive for re-probe):

- `tests/staged/test_offline_unsettled_run_guard.py`: 10 passed
  (carried CANCELLED/BLOCKED/RUNNING/READY + new PENDING/VERIFYING,
  COMPLETED/FAILED controls, deleted-at-guard, guard re-read error).
- `tests/staged/test_offline_supervised_run_guard.py`: 15 passed
  (carried READY/RUNNING/BLOCKED/CANCELLED + new PENDING/VERIFYING,
  deleted stale COMPLETED/CANCELLED, re-read error on BLOCKED,
  deleted-before-tracker, COMPLETED/FAILED controls, execution-error
  preservation for BLOCKED/CANCELLED, RUNNING failure control).
- `tests/test_frg012_dag_drain.py`: 26 passed (UTP-035 composition).
- Probe 8/8 scenarios as expected on the new tree; old head reproduced
  the deleted/reread defects above. The new guard suite on the old head:
  18 passed, 7 failed (guard re-read error; deleted stale
  COMPLETED/CANCELLED; re-read error on BLOCKED; deleted before tracker;
  execution-error overwrite of BLOCKED/CANCELLED).

## Five states

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge. Paired verdict owed; #4382 (and
#4954 if this merges first) superseded-close by coordinator after
verification.

— Muse 002
