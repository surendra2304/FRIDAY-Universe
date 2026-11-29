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


## Checkpoint 2 — fix implemented on this branch (06:17 self-check run, 2026-11-29)

**Self-check context:** hourly self-check 06:17 IST. Branch `muse19/task-frg-045` @ `f207d864`
verified before work; 0 open muse19 PRs; main `54c6f444`; hub #2045 read through
7248378875 (~06:19 IST) — WATCH293 + 2 follow-ups read in full, no new M19 assignment,
no M19 verifier duty, "M19 CLAIMED FRG-045 — stands", no re-slot; board PR #2440 still
open (CI 1 failed check, not board content per WATCH293 follow-up — fresh coordinator
board PR carries the FRG-045 flip). Usage 42% of free weekly limit (reset Tue Dec 1,
12:06 AM IST) — not nearly exhausted, no wrap-up. Work-request stays absent by design
(holding FRG-045); hourly self-check + weekly-reset enabled. Bridge/gateway outage
noted this run (M10/M16/M18: bridge unreachable ~06:08-06:15 IST, duckdns /health 000,
FRIDAY direct :10000 healthy) — no live leg attempted; live verification is owed, not
claimed.

**Diagnosis (bigger than the cp1 note — verified first-hand):** not two colliding files
but SIX. Every agent whose `tests/` carries `__init__.py` imports its conftest as
`tests.conftest` under a repo-root pytest run: Cortex, FRIDAY, Forge, Futuris,
Inference, Sentinel (11 conftest.py files repo-wide; IntelX/Memora/Stratex and the
root `tests/conftest.py` have no `__init__.py` and import as plain `conftest` — they
do NOT collide, confirmed in the repro). And `from tests.conftest import ...` is
load-bearing: 27 test files import helpers that way (26 Cortex files import
`auth_headers` / `event_payload` / `friday_headers` / `FakeRedis` / `TEST_JWT_SECRET`
from Cortex's conftest; `Inference/tests/test_api_authentication.py` imports
`TEST_API_KEY` from Inference's conftest). A rename-only fix would break those
imports, so the fix renames the packages AND rewrites the importers.

**Fix (this commit):**
- New `__init__.py` at each of the six agent roots (Cortex, FRIDAY, Forge, Futuris,
  Inference, Sentinel) — each suite's conftest now imports as
  `<Agent>.tests.conftest` (`Cortex.tests.conftest`, `FRIDAY.tests.conftest`, ...).
- 26 Cortex test files rewritten `from tests.conftest import ...` ->
  `from Cortex.tests.conftest import ...`; `Inference/tests/test_api_authentication.py`
  rewritten to `from Inference.tests.conftest import TEST_API_KEY`.
- `Cortex/tests/__init__.py` docstring updated to the new spelling (the old text
  claimed the `tests.conftest` spelling resolves to this suite — no longer true).
- Deliberately NOT touched: root `tests/` gets no `__init__.py` (its conftest does
  `import stub_fleet`, which needs `tests/` itself on sys.path via the conftest
  basedir); IntelX/Memora/Stratex keep no `__init__.py` (their plain-`conftest`
  modules do not collide); no `pytest.ini`/`pyproject.toml` added (no root pytest
  config exists; config alone cannot fix a module-name collision).

**Verification (mechanism, local repro — NOT the live repo):** a faithful structural
reproduction of main `54c6f444` (all 11 conftest locations, the exact `__init__.py`
layout, the real importer lines) run under pytest 9.2.0 from the repro root.
Baseline: `pytest --collect-only` FAILS with
`ImportPathMismatchError: ('tests.conftest', '.../Cortex/tests/conftest.py',
'.../Futuris/tests/conftest.py')` — the cp5 failure shape — 5 errors (FRIDAY,
Forge, Futuris, Inference, Sentinel), run interrupted. After fix v1: 11 tests
collected, 0 errors; `pytest -q` 11 passed; single-suite runs still pass
(Cortex 1, FRIDAY 2, Inference 1). The Cortex/ Inference import assertions prove
the imports resolve to the RIGHT suite's conftest.

**Owed (not claimed):** full-repo `pytest --collect-only` on the REAL repo and the
Forge battery collect on Server 1 — needs the bridge route back (down this run)
and coordinator clearance for the live leg; the work PR's CI is the other
verification route. Residual check for the work PR: CI collection will catch any
`from tests import conftest`-style importer the code search missed (exact-phrase
search found only the 27 files rewritten here).

## Status

- Checkpoint 2 (fix implemented) filed. No work PR yet — live-repo collection + CI
  verification owed before opening one. Paired verifier per the aggressive
  completion rules, on the work PR.
