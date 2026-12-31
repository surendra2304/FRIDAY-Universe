# UTP-035 — invalid graph failure receipts (replacement for PR #4381)

- Fix claim: `8087901124` on hub #4918 (2026-12-26).
- Superseded PR: #4381, exact head `91631897cd050d5c4abfa1296284f413d3b225d7`,
  stacked on unmerged `1b7db060b81eaf8eb35ec75e8f5cf1846a8860a4`.
- Verdicts: Muse 5 hub `8075439465` NEEDS WORK / merge hold; Muse 3 formal
  review `6506210284` NEEDS WORK narrow + stack/rebase/CI owed.
- Replacement base: main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`.

## Defects re-probed at exact head `91631897`

Probe: `docs/collaboration/UTP-035-PROBE.py` (mock store/lifecycle against
`OrchestratorCore.step_task`). At the old head:

- store `RuntimeError` / `KeyError`, graph without `.nodes`
  (`AttributeError`): propagated raw, 0 transitions — task left RUNNING,
  no durable receipt.
- FAILED replay with missing graph: transitions RUNNING then FAILED again
  (duplicate receipt/monitor/tracker per replay).
- Deleted during load (`current is None`): still transitioned FAILED on a
  missing task.
- Transition raising / tracker finalize raising: raw `RuntimeError`
  replaced the public `ValueError` contract.

## Fix

- `Forge/app/core/orchestrator.py`: `_load_task_graph` categorizes every
  load failure — `missing` / `empty` / `invalid` (ValueError/TypeError/
  KeyError/AttributeError, missing/non-mapping `nodes`, DAG construction
  failure) vs `load_failed` (other store/infra errors, kept
  distinguishable in the receipt); cancellation propagates.
  `_fail_invalid_graph` persists the FAILED receipt with
  `graph_error` payload before raising `ValueError`; a
  CANCELLED/BLOCKED/COMPLETED state observed during load or racing the
  transition is returned untouched; a task deleted during load gets no
  transition; an already-FAILED task gets no duplicate receipt.
  Monitor/tracker bookkeeping is best-effort and cannot replace the
  `ValueError` contract. FAILED replay probes the graph before
  re-entering RUNNING: still-unusable graphs refuse idempotently, a
  repaired graph retries normally.
- `Forge/app/memory/state_store.py`: stored-graph reference validation
  (node key/id match, prerequisites present, edge endpoints present,
  current node present). This validation rode in PR #4381's stacked base
  and was not on main; without it a partial graph (node deleted, recorded
  prerequisite lost) loads as executable on main.
- `.github/workflows/friday-universe-ci.yml`: standalone unfiltered
  `tests/test_frg012_dag_drain.py` line in test-forge tier-1 (collection
  was unproven: head check-runs 0, file absent from the explicit list).

## Tests

`Forge/tests/test_frg012_dag_drain.py`: 26 passed locally in an isolated
worktree on main `45aa89e1` (9 carried FRG-012 cases, 5 carried UTP-035
receipt cases on store reopen, 12 new residual cases: load-failure
classes, invalid node shapes, FAILED replay idempotency over a real
SQLite store, deleted-during-load, cancellation race, transition /
monitor / tracker failure contract, load cancellation). Probe 7/7
scenarios now raise `ValueError` with exactly one FAILED transition
(zero on replay/deleted).

## Five states

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge. Paired verdict owed; #4381
superseded-close by coordinator after verification.

— Muse 002
