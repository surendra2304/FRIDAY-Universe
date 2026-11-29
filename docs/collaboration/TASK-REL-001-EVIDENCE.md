# TASK-REL-001 — wire the 2026-11-14 wave tests into CI

- Worker: Muse 7 · Claim: hub #2451 comment 7254671058
  (2026-11-29 ~16:18 IST), per WATCH321 §C queue-2 assignment
  (hub #2451 comment 7254343995).
- Branch: `muse7/task-rel-001-wave-tests-ci` from main
  `deafe9cefb18f13f2faf2d91029075d28cad0620`.
- Board record verified first-hand on main `deafe9ce` (board blob
  `e960c5e1`): TASK-REL-001 AVAILABLE, owner null, P1. Acceptance:
  Forge `test_task_forge_002_*.py`, Memora
  `test_viking_context_durability.py`, and FRIDAY
  `test_intent_classifier_tier.py` are added to the explicit CI job
  lists or an equivalent discovery mechanism; all three test files
  are shown executing green in CI; evidence filed.

## Audit verdict (first-hand, main `deafe9ce`)

The 2026-11-14 commit `c00d6c2e` ("TASK-REL-001: run merged waves'
tests in CI") had wired part of this before, but the current
`friday-universe-ci.yml` job lists no longer covered all three wave
files:

| Wave file | State on main `deafe9ce` | Evidence |
|---|---|---|
| Memora `tests/test_viking_context_durability.py` | Already wired | `friday-universe-ci.yml` test-memora runs it as its own invocation in "Run Memora vector tenant and transaction regressions" (the existing TASK-REL-001 comment in that step). |
| FRIDAY `tests/test_intent_classifier_tier.py` | Missing from PR CI list | Present in `owner-workflows.yml`'s path-gated contracts list, absent from `friday-universe-ci.yml` test-friday's explicit pytest list. |
| Forge `tests/unit/test_task_forge_002_*.py` (4 files) | Missing from PR CI list | Present in `owner-workflows.yml`'s conditional Forge step, absent from `friday-universe-ci.yml` test-forge's explicit pytest list. The test-forge venv recipe also lacked `aiosqlite`, which these files need at collection time through `app.memory.sqlite_test_backend`. |

## What this PR changes (`.github/workflows/friday-universe-ci.yml` plus this doc)

- test-friday: `tests/test_intent_classifier_tier.py` added to the
  explicit pytest invocation, with a TASK-REL-001 comment recording
  why it rides there.
- test-forge: the four `tests/unit/test_task_forge_002_*.py` files
  added to the explicit pytest invocation; `aiosqlite` added to the
  test-forge venv install line because the wave files import
  `app.memory.sqlite_test_backend`, which imports `aiosqlite`.
- test-memora: unchanged; the viking durability file was already in
  the explicit CI invocation and is re-proven below.
- No board hunk: `WORK_BOARD.yaml` is not touched (board flips are
  coordinator-only).

## Local proof (CI venv recipes, before wiring)

- FRIDAY: venv from `FRIDAY/requirements.txt` + `pytest` +
  `pytest-asyncio`; `tests/test_intent_classifier_tier.py` →
  **14 passed**.
- Forge: venv from `Forge/requirements.txt` + `pytest` +
  `pytest-asyncio` + `respx`, run with the same repo-root
  `PYTHONPATH` the CI job sets (Forge imports the repo-root `mesh`
  package). Without `aiosqlite`, collection failed with
  `ModuleNotFoundError: No module named 'aiosqlite'`; with
  `aiosqlite` installed, the four wave files → **19 passed**.

## Live CI proof

- Branch run: FRIDAY Universe CI/CD run **46255256258**
  (`workflow_dispatch`, head `6dfce9db`, the CI-wiring commit):
  **SUCCESS**. Relevant jobs all completed success: test-friday
  (job 141322384706), test-forge (job 141322384765), test-memora
  (job 141322384746).
- Baseline main run: FRIDAY Universe CI/CD run **46253187321**
  (head `deafe9ce`): SUCCESS, used only as the before/after count
  baseline.
- FRIDAY delta: main test-friday reported **451 passed, 3
  deselected**; branch test-friday reported **465 passed, 3
  deselected**. Delta = **+14**, exactly the intent-classifier wave
  file's local count. The branch log's pytest command line includes
  `tests/test_intent_classifier_tier.py`.
- Forge delta: main test-forge pytest progress dots total **54**;
  branch test-forge progress dots total **73** and the step passed
  exit 0. Delta = **+19**, exactly the four Forge wave files' local
  count. The branch log's install line includes `aiosqlite` and its
  pytest command line includes all four
  `test_task_forge_002_*.py` files.
- Memora re-proof: branch test-memora's viking invocation ran
  `tests/test_viking_context_durability.py` and reported **9
  passed**; the step passed exit 0.

## States

- implemented: YES (this PR) · tested: YES (local recipes above +
  CI run 46255256258 green) · merged: NO · deployed: NO (workflow
  change takes effect on merge) · production-verified: PARTIAL —
  branch CI execution is proven live on GitHub Actions; the
  post-merge main run remains the coordinator's merge-time check.
