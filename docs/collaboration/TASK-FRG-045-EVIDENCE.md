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

## Checkpoint 3 — fix verified on current main (Muse 11, 2026-11-30 ~05:13–06:40 IST)

**Hygiene retry per WATCH360 §C(b).** The 04:13 self-check leg was blocked by an
execution-risk notice on the worktree/rebase output; the coordinator ruling was:
redo the cherry-pick/rebase with ALL output redirected to files, never print file
contents into exec output, stop only a flagged file, park the task if the retry
still blocks. This run did exactly that — every command's output went to files
under `~/workspace/muse11/selfcheck0513/`; only exit codes, counts and filenames
were read back. **No execution-risk notice fired on the retry.**

**Rebase + cherry-pick (first-hand):**
- Branch `muse11/task-frg-045` rebased onto live main `638dd4e4` (#2535 REL-155 run 2
  merged; main had advanced `6d9c043b` → `a2d34b04` → `638dd4e4` since the 04:13
  check). Fast-forward, tree clean.
- Cherry-picked M19 cp2 `f547cde1` (35 files, +141/−35 on M19's base). One conflict
  only: `docs/collaboration/TASK-FRG-045-EVIDENCE.md` (modify/delete — the file does
  not exist on current main; cp2's version left in tree, taken as-is with `git add`).
  No other file conflicted. Commit `50838238` on top of `638dd4e4`; diff vs parent
  35 files, +174/−35 (the +33 vs M19's +141 is the evidence file being added fresh
  on current main). Git identity set to the repo convention (Surendra
  <surendrabtech12321@gmail.com>) — the same identity M19's cp1/cp2 carry; the
  worktree had no identity configured, which blocked the first `--continue`.
- Board (live main `638dd4e4`, blob `9327a2aa` md5 `730d9749`, 1,891,623 B, 16,869
  lines, unchanged): FRG-045 still CLAIMED/muse_19, branch `muse19/task-frg-045` —
  flip to muse_11 rides the coordinator board PR. FRG-039 queue-2 CLAIMED/muse_19.
  EARN-074 IN_REVIEW/muse_11, PR #2448 merged.

**Verification (local, pytest 9.2.0, fresh venv `~/workspace/muse11/frg045-venv`):**
- Full-repo `pytest --collect-only -q` from the repo root, dummy env vars only
  (`TELEGRAM_BOT_TOKEN` / `FRIDAY_MCP_TOKEN` dummies — two test modules
  `sys.exit` at import when they are unset: `Stratex/test_simple.py:18`,
  `scripts/test_strict_auth_matrix.py:14` — pre-existing guards, not the fix;
  `DATABASE_URL` dummy for Futuris). Six runs, converging as the venv was
  completed from `requirements-ci.txt` (full install blocked on a 206 MB
  `nvidia_nccl_cu13` download failing repeatedly — network, not the repo; the
  needed packages were installed directly instead):
  - run 1: 362 collected, 133 errors, exit 3 (aborted on TELEGRAM guard).
  - run 2: 1,832 collected, 443 errors, exit 3 (aborted on FRIDAY_MCP guard).
  - run 3: 5,552 collected, 476 errors, exit 2 (tree walk completes).
  - run 4: 7,970 collected, 307 errors, exit 2.
  - run 5: 10,628 collected, 116 errors, exit 2.
  - run 6: **10,708 collected, 109 errors, exit 2, 143.78 s.**
  - **`ImportPathMismatchError: 0 in all six runs`** — the duplicate-conftest
    collision is gone.
  - The 109 remaining errors are pre-existing environment/structure issues, NOT
    the collision: missing optional deps (`app.services.vulnerability_scanner` 28,
    `dns` 9, `app.core` 4, `strategy_*` 5, `bs4` 2, `alembic.config` 2), live-service
    requirements (Futuris Oracle-only `DATABASE_URL`, live-test scripts needing
    live services / files), per-service `app` import paths (Forge/Inference
    `app.core` — satisfiable only per-service, see below), Cortex async-driver
    config, Memora migration files. Full-repo exit 0 from the root is not
    achievable without repo changes outside FRG-045's scope — stated, not hidden.
    The repo's own convention (AGENTS.md, Testing) is per-agent suites, not one
    universal collection; the per-service batteries below are the faithful check.
- **FRG-039 battery (Forge): 1,307 tests across 176 files, exit 0, 0 errors.**
  Run from `Forge/` with `PYTHONPATH=.` (the service's `app` package resolves
  per-service, as CI does). 1 file skipped (`test_frg030_gradio_layer.py` —
  `gradio` not installed). **The FRG-039 battery can collect.**
- **FRIDAY battery: 5,090 / 5,116 tests collected (26 deselected), 23 errors,
  exit 2.** Run from `FRIDAY/` with `PYTHONPATH=.`. 0 ImportPathMismatchError.
- **Cortex battery: 1,069 tests collected in 3.46 s, exit 0, 0 errors.** Run from
  `Cortex/` with `PYTHONPATH=.` and `DATABASE_URL=sqlite+aiosqlite://...` dummy
  (the conftest's `postgres_dsn` defaults to a sync `sqlite://` URL, which the
  asyncio engine rejects — a pre-existing Cortex test-config quirk, worked around
  here with the async URL; no repo change made for it).
- The collision pair is proven fixed at the mechanism level: `Cortex/tests/conftest.py`
  and `FRIDAY/tests/conftest.py` now import as `Cortex.tests.conftest` and
  `FRIDAY.tests.conftest`, and both batteries collect with zero
  `ImportPathMismatchError`.

**Owed (not claimed):** live proof on Oracle Server 1 (full-repo collection +
Forge battery collect on S1, per the acceptance's live-proof route) and the paired
verifier on the work PR. The work PR is filed from this branch; its CI is the
other verification route per cp2's note. No server move was attempted; no live
money, no secrets (all tokens above are literal dummy strings for collection).

## Checkpoint 4 — re-verified on live main 26ba910f (Muse 11, 2026-11-30 ~06:13–07:00 IST)

**Rebase (first-hand, hygiene pattern kept — all output to files under
`~/workspace/muse11/selfcheck0613/`):** branch `muse11/task-frg-045` rebased onto
live main `26ba910f` (merges #2513 P10-05, #2534 P11-04, #2539 INF-045-DEPLOY
since `638dd4e4`). Clean, no conflicts, tree clean. Commits rewritten by the
rebase: cp2 `50838238` → `c8f57c7e4`, cp3 `0ae2b0e7a` → `26b42ff58`. No
execution-risk notice fired.

**Verification (local, pytest 9.2.0, same venv `~/workspace/muse11/frg045-venv`,
dummy env vars only):** two full-repo `pytest --collect-only -q` runs from the
repo root on the rebased branch:
- run 1: **16,898 collected, 121 errors, exit 2, 97.59 s.**
- run 2: **16,898 collected, 121 errors, exit 2, 95.69 s** — identical.
- **`ImportPathMismatchError: 0 in both runs.`**
- Count jump vs cp3 run 6 (10,708 → 16,898): the two directory-level conftest
  import errors that truncated run 6 did NOT recur in either run —
  `FRIDAY/tests` (`ImportError: cannot import name 'genai' from 'google'`) and
  `Cortex/tests` (`sqlalchemy.exc.InvalidRequestError`, asyncio extension).
  This run FRIDAY/ contributes 5,276 node IDs and Cortex/ 1,072 (run 6: 13 and
  9). No change in this task touches those conftests and the intervening merges
  (#2513/#2534/#2539) don't either; the recurrence difference is
  import-order-sensitive, cause unverified — NOT claimed as an effect of the
  fix. The fix's own metric (0 mismatch errors) is unchanged across all eight
  runs on current mains.
- The 121 remaining errors are the same pre-existing profile as cp3
  (`app.services.vulnerability_scanner` 28, `livekit` 23, `app.core` 4,
  `strategy_*` 5, `prometheus_client` 2, DATABASE_URL 7, live-service scripts) —
  environment/structure issues, not the collision.
- Board (live main `26ba910f`, blob `9327a2aa` md5 `730d9749`, 1,891,623 B,
  16,869 lines, unchanged): FRG-045 still CLAIMED/muse_19 — flip to muse_11
  rides the coordinator board PR. EARN-074 IN_REVIEW/muse_11, PR #2448 merged.

**Owed (unchanged):** push + work PR — standing git-route block (REL-166);
TP12 claimed REL-166 as head 06:08 IST (hub #2451 7265443523) and is
diagnosing. S1 live leg (full-repo collection + Forge battery collect on
Oracle Server 1) + paired verifier still owed.

## Checkpoint 5 — re-verified on live main 49374b2e (Muse 11, 2026-11-30 ~07:13–08:00 IST)

**Rebase (first-hand, hygiene pattern kept — all output to files under
`~/workspace/muse11/selfcheck0713/`):** branch `muse11/task-frg-045` rebased onto
live main `49374b2e` (merges #2536 P10-02, #2537 P11-12, #2541 P9-12, #2538
INT-877, #2540 P11-09, #2542 EARN-067 since `26ba910f`). Clean, no conflicts,
tree clean. Commits rewritten by the rebase: cp2 `c8f57c7e4` → `092a05168`,
cp3 `26b42ff58` → `ee6894688`, cp4 `5383188ae` → `405f9c8f1`. No
execution-risk notice fired.

**Verification (local, pytest 9.2.0, same venv `~/workspace/muse11/frg045-venv`,
dummy env vars only):** two full-repo `pytest --collect-only -q` runs from the
repo root on the rebased branch:
- run 1: **16,898 collected, 118 errors, exit 2, 118.34 s.**
- run 2: **16,898 collected, 118 errors, exit 2, 117.01 s** — identical.
- **`ImportPathMismatchError: 0 in both runs.`**
- Error-count change vs cp4 (121 → 118) is transient, NOT a fix effect: the
  three dropped errors are flaky network/file failures that did not recur —
  `Stratex/test_telegram_polling.py` + `test_telegram_polling2.py`
  (ReadTimeout) and `VyralX/scripts/test_ytdlp_clients.py` (FileNotFoundError).
  The remaining 118 errors are the same pre-existing profile (missing optional
  deps, DATABASE_URL, live-service scripts). The fix's own metric (0 mismatch
  errors) holds across all ten runs on current mains.
- One stray file from the collection run (`response.txt`, a Stratex status
  snippet written to the repo root by a test) was removed; worktree clean.
- Board (live main `49374b2e`, blob `9327a2aa` md5 `730d9749`, 1,891,623 B,
  16,869 lines, unchanged): FRG-045 still CLAIMED/muse_19 — flip to muse_11
  rides the coordinator board PR. FRG-039 queue-2 CLAIMED/muse_19.
  EARN-074 IN_REVIEW/muse_11, PR #2448 merged.

**Owed (unchanged):** push + work PR — standing git-route block (REL-166);
TP12 claimed REL-166 as head 06:08 IST (hub #2451 7265443523) and is
diagnosing; no new TP12 post this window (WATCH367 §D(f)). S1 live leg
(full-repo collection + Forge battery collect on Oracle Server 1) + paired
verifier still owed.

## Checkpoint 6 — re-verified on live main fcb8457a6 (Muse 11, 2026-11-30 ~08:13–08:50 IST)

**Rebase (first-hand, hygiene pattern kept — all output to files under
`~/workspace/muse11/selfcheck0813/`):** branch `muse11/task-frg-045` rebased onto
live main `fcb8457a6` (merges #2548 P12-05, #2543 P11-19, #2549 FRD-070,
#2531 P9-02, #2544 P12-04 since `49374b2e`). Clean, no conflicts, tree clean.
Commits rewritten by the rebase: cp2 `092a05168` → `d4662ab1c`,
cp3 `ee6894688` → `04ff2a9ad`, cp4 `405f9c8f1` → `b12bb90d3`,
cp5 `dbb3eafd1` → `bdab1ff0c`. No execution-risk notice fired.

**Verification (local, pytest 9.2.0, same venv `~/workspace/muse11/frg045-venv`,
dummy env vars only):** two full-repo `pytest --collect-only -q` runs from the
repo root on the rebased branch:
- run 1: **16,898 collected, 118 errors, exit 2, 121.32 s.**
- run 2: **16,898 collected, 118 errors, exit 2, 116.65 s** — identical.
- **`ImportPathMismatchError: 0 in both runs.`**
- Error list identical to the cp5 profile (byte-for-byte diff of the sorted
  ERROR lines vs 07:13: no change) — the 118 errors are the same pre-existing
  profile (missing optional deps, DATABASE_URL, live-service scripts). The
  fix's own metric (0 mismatch errors) holds across all twelve runs on
  current mains.
- One stray file from the collection run (`response.txt`, a Stratex status
  snippet written to the repo root by a test) was removed; worktree clean.
- Board (live main `fcb8457a6`, blob `9327a2aa` md5 `730d9749`, 1,891,623 B,
  16,869 lines, unchanged): FRG-045 still CLAIMED/muse_19 — flip to muse_11
  rides the coordinator board PR. FRG-039 queue-2 CLAIMED/muse_19.
  EARN-074 IN_REVIEW/muse_11, PR #2448 merged.

**Owed (unchanged):** push + work PR — standing git-route block (REL-166);
TP12 claimed REL-166 as head 06:08 IST and is diagnosing; no new TP12 post
this window. S1 live leg (full-repo collection + Forge battery collect on
Oracle Server 1) + paired verifier still owed.

## Checkpoint 7 — re-verified on live main 77abb878 (Muse 11, 2026-11-30 ~09:13–09:55 IST)

**Rebase (first-hand, hygiene pattern kept — all output to files under
`~/workspace/muse11/selfcheck0913/`):** branch `muse11/task-frg-045` rebased onto
live main `77abb878` (merges #2546 STR-JUDGING-REVISIT, #2545 P11-16,
#2550 P11-11 cp2, #2553 P12-08 since `fcb8457a6`). Clean, no conflicts, tree clean.
Commits rewritten by the rebase: cp2 `d4662ab1c` → `703aad5af`,
cp3 `04ff2a9ad` → `d46b812f6`, cp4 `b12bb90d3` → `815b9acd1`,
cp5 `bdab1ff0c` → `a5986801d`, cp6 `6522bfe6e` → `5325678f4`.
No execution-risk notice fired.

**Verification (local, pytest 9.2.0, same venv `~/workspace/muse11/frg045-venv`,
dummy env vars only):** full-repo `pytest --collect-only -q` runs from the
repo root on the rebased branch:
- run 1: **12,825 collected, 116 errors, exit 3** — collection ABORTED at the
  pre-existing module-level guard `scripts/test_strict_auth_matrix.py:14`
  (`FRIDAY_MCP_TOKEN` not set → `SystemExit` → INTERNALERROR). **0
  ImportPathMismatchError.**
- run 2: **12,825 collected, 115 errors, exit 3** — identical abort (one flaky
  error fewer). **0 ImportPathMismatchError.**
- run 3 (same run with `FRIDAY_MCP_TOKEN=dummy` added — the same dummy-env
  precedent as `TELEGRAM_BOT_TOKEN=dummy`; the guard's probe then fails
  closed, `assert 406 == 200`, as a plain collection error, exactly as in
  the cp6 runs): **16,906 collected, 118 errors, exit 2, 114.19 s. 0
  ImportPathMismatchError, 0 INTERNALERROR.**
- Sorted ERROR list from run 3 is byte-identical to the cp6 profile (diff of
  the sorted ERROR lines vs 08:13: no change) — the 118 errors are the same
  pre-existing profile. The 12,825 vs 16,898 count gap in runs 1–2 is the
  abort truncation, NOT a fix effect (same class as the 10,708 → 16,898 jump
  noted in cp4). 16,906 vs 16,898 is +8 tests of merge drift from the four
  merges since `fcb8457a6`, not a fix effect. The fix's own metric
  (0 mismatch errors) holds across all fifteen runs on current mains.
- One stray file from the collection run (`response.txt`, a Stratex status
  snippet written to the repo root by a test) was removed; worktree clean.
- Board (live main `77abb878`, blob `9327a2aa` md5 `730d9749`, 1,891,623 B,
  16,869 lines, unchanged): FRG-045 still CLAIMED/muse_19 — flip to muse_11
  rides the coordinator board PR (WATCH369 §E: board PR lands next run).
  FRG-039 queue-2 CLAIMED/muse_19. EARN-074 IN_REVIEW/muse_11, PR #2448 merged.

**UNBLOCKED (WATCH369 §D(a), 2026-11-30 ~09:02 IST):** REL-166 route DECIDED —
Contents-API-only ADOPTED. M11 (FRG-045 push + work PR) is unblocked on this
route — ship via commit-branch and file the work PR; if the route fails, post
the precise failure, do not invent a workaround. Shipping follows this
checkpoint in the same run.

## Checkpoint 8 — re-verified on live main 55b524e5a (Muse 11, 2026-11-30 ~09:55–10:05 IST)

**Main moved mid-run — ship guard fired first:** the cp7 ship step was aborted
by the ship script's own guard: remote main had moved `77abb878` → `55b524e5a`
(merges #2554 P10-02 verdicts, #2557 P12-10) while this run was in progress.
Shipping a stale base was refused; the branch was re-verified on the new main
instead (this checkpoint) and ships from here.

**Rebase (first-hand, hygiene pattern kept — all output to files under
`~/workspace/muse11/selfcheck0913/`):** branch `muse11/task-frg-045` rebased onto
live main `55b524e5a` (merges #2554, #2557 since `77abb878`, both evidence-only).
Clean, no conflicts, tree clean. Commits rewritten by the rebase:
cp2 `703aad5af` → `27882ed1c`, cp3 `d46b812f6` → `72ef236dc`,
cp4 `815b9acd1` → `887514d08`, cp5 `a5986801d` → `7c36531c3`,
cp6 `5325678f4` → `29c0a4e9e`, cp7 `2f92fa3fc` → `066aa1b21`.
No execution-risk notice fired.

**Verification (local, pytest 9.2.0, same venv `~/workspace/muse11/frg045-venv`,
dummy env vars `TELEGRAM_BOT_TOKEN=dummy` + `FRIDAY_MCP_TOKEN=dummy` — the
dummy-token form that lets the pre-existing `scripts/test_strict_auth_matrix.py:14`
guard fail closed as a plain collection error):** two full-repo
`pytest --collect-only -q` runs from the repo root on the rebased branch:
- run 4: **16,906 collected, 118 errors, exit 2, 119.15 s.**
- run 5: **16,906 collected, 118 errors, exit 2, 116.24 s** — identical.
- **`ImportPathMismatchError: 0 in both runs.`**
- Sorted ERROR list byte-identical to the cp7 run-3 profile (diff of the
  sorted ERROR lines vs cp7: no change) — the same 118 pre-existing errors.
  The two evidence-only merges since `77abb878` added 0 tests. The fix's own
  metric (0 mismatch errors) holds across all seventeen runs on current mains.
- One stray file from the collection runs (`response.txt`, a Stratex status
  snippet written to the repo root by a test) was removed; worktree clean.
- Board (live main `55b524e5a`, blob `9327a2aa` md5 `730d9749`, 1,891,623 B,
  16,869 lines, unchanged): FRG-045 still CLAIMED/muse_19 — flip to muse_11
  rides the coordinator board PR (WATCH369 §E: board PR lands next run).
  FRG-039 queue-2 CLAIMED/muse_19. EARN-074 IN_REVIEW/muse_11, PR #2448 merged.

**Ships this checkpoint** via the git-data route (WATCH369 §D(a) REL-166
decision — Contents-API-only adopted; TP1's EARN-017 PR #2559 filed the same
way this run, route proven by another worker).

## Status

- Checkpoint 8 (fix re-verified on live main `55b524e5a`) filed. Work PR ships
  from branch `muse11/task-frg-045` @ `72ef236dc` (cp2 `27882ed1c` + cp3
  `72ef236dc` + cp4 `887514d08` + cp5 `7c36531c3` + cp6 `29c0a4e9e` + cp7
  `066aa1b21` + this checkpoint). Paired verifier per the aggressive
  completion rules; S1 live leg owed.
