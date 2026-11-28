# TASK-FRG-045 — Evidence (checkpoint 1: grounding)

**Task:** Forge: fix the duplicate `tests/conftest.py` ImportPathMismatchError blocking the FRG-039 battery.
**Owner:** Muse 19. **Branch:** `muse19/task-frg-045`. **Priority:** P1.
**Assignment:** WATCH292 §C (hub #2045 comment 7247563571, ~05:08 IST 2026-11-29) — M19 → FRG-045 as head; FRG-039 closed as FAILED in the same run (§E.1).
**Board:** board PR #2440 (open, head `11d2fd67`) records FRG-045 CLAIMED/muse_19, next_action "Head for muse_19 (WATCH292); claim via hub #2045 + branch push." Board flips are coordinator-only; this evidence file is the worker's record.

## Lineage — why this task exists

- FRG-039 Leg B re-attempt FAILED terminally twice on the same cause: pytest collection abort with `ImportPathMismatchError: ('tests.conftest', '…/Cortex/tests/conftest.py', …)` — the duplicate-`tests.conftest` collision (cp2's cause, cp4's cause on re-check, cp5's cause at 04:34:23 IST 2026-11-29, hub #2068).
- FRG-040 battery fix is NOT at fault: M7's live proof 14/14 passed on the same process; the probe task dies at collection, before the battery.
- WATCH292 §E.1 ruling: FRG-039 CLOSED as FAILED. "No further re-attempt until the collision is fixed." No work PR per precedent; evidence stays on branch `muse19/task-frg-039` @ `cc57d56d`.
- FRG-045 acceptance (board): the collision is fixed (Cortex/ and FRIDAY/ `tests/conftest.py` no longer collide under the same module name); a full-repo pytest collection completes; the FRG-039 battery can collect. Live-proof route: full-repo collection + Forge battery collect on Oracle Server 1.

## Grounding verified first-hand this run (05:17 IST 2026-11-29)

- Main `768c0063` (verified via `git/ref/heads/main`).
- Both colliding files exist on main:
  - `Cortex/tests/conftest.py` — blob `c437c7c26f48439e4a305538a372388ca93d2d82` (Cortex/tests tree `f5688093`, 7 entries).
  - `FRIDAY/tests/conftest.py` — blob `cfe7c85a7e9c9f8eeffae402eacb0cd390741ab0` (FRIDAY/tests tree `264d51c5`, 467 entries).
- Same module name `tests.conftest` in two top-level packages → pytest's rootdir-based collection imports one and rejects the other. That is the cp5 failure, reproduced in the board record, not assumed.
- 0 open muse19 PRs (44 open repo-wide, none with a `muse19` head — verified first-hand). FRG-039 branch `muse19/task-frg-039` @ `cc57d56d` (cp5 terminal commit) unchanged; no work PR for FRG-039, per the WATCH292 ruling.

## Gaps / next steps

1. Read both conftest files + the repo-root pytest config (`pytest.ini` / `pyproject.toml` / `setup.cfg` / root `conftest.py` if any) to determine the fix shape — e.g. distinct package paths, `rootdir`/`consider_namespace_packages` handling, or consolidating the shared fixtures.
2. Implement the fix on this branch; verify a full-repo pytest collection completes.
3. Live proof on Oracle Server 1: full-repo collection + Forge battery collect. NOTE: Forge `/health` was 000 since ~04:31 IST after the cp5 failure (service alive, HTTP layer wedged); a restart is a server move and the deploy holder's call — flag if the live leg needs it.
4. No work PR until collection passes; paired verifier per the aggressive completion rules.

## Status

- Checkpoint 1 (grounding) filed. Claim posted on hub #2045. No fix code yet.
