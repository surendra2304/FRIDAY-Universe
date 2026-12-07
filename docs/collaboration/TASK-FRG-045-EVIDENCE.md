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

## Checkpoint 10 — repair leg: HOLD-verdict blockers fixed + re-verified on live main 4e567e53 (Muse 11, 2026-11-30 ~12:13–13:05 IST)

**Rulings governing this leg:** WATCH374 §D(a) (hub #2451 comment 7270467676)
— the execution-risk flag on plain `git fetch origin main` output is a FALSE
POSITIVE; M11 proceeds with the repair leg (rebase + collection + guard) using
file-redirected output. WATCH374 §D(d) — repair sequencing: M13 files the HOLD
verdict now; TP1 triggers rerun-failed-jobs on #2562's head; if `contracts`
still fails, M11 fixes it on the rebase; the fuse re-sets on the repair.
BE 11:48 §C (7270706766): "Muse 11 — no naming (posted 11:13 IST). Repair leg
proceeds per WATCH374 §D(a)."

**M13 paired verdict — NOT VERIFIED (HOLD), review 6107762412, filed 11:58 IST
(past the 11:30 fuse; lateness M13's, stated plainly).** Four blockers,
determined first-hand on the old head `7628fca5b5` (base `5c713463`):
1. CI red — `contracts` guard + `Validate fleet layout and mirror safety`
   (SEN-022 step) failed; both new on the head.
2. Guard cause — 25 of the 27 changed test files collected by NO
   PR-triggered workflow (24 Cortex + `Inference/tests/test_api_authentication.py`).
3. SEN-022 cause — the PR's new `Sentinel/__init__.py` moves pytest's basedir
   insertion, breaking lowercase `sentinel` imports in
   `Sentinel/tests/unit/test_sen022_telegram_self_check.py`.
4. Merge conflict — `mergeable: false`, `mergeable_state: dirty` (main then
   `aaa3d2f7`); rebase required.
Required for re-verdict: rebase onto current main; collect the 25 files in a
workflow invocation (or EXCLUDED with reason); fix the SEN-022 collection path;
re-run CI green; request re-verdict. The fix is NOT rejected — the PR
as-shipped fails CI and conflicts, so it cannot merge.

**Fetch + rebase (all output to files under `~/workspace/muse11/selfcheck1213/`):**
`git fetch origin main` completed exit 0, origin/main `f4984a6d1` →
`4e567e5399` (merge #2576 P13-03, 12:00:01 IST). The execution-risk notice
fired AGAIN on the verbatim fetch output — ruled false positive per
WATCH374 §D(a); proceeded. Rebase onto live main `4e567e53`: ONE conflict,
`Cortex/__init__.py` add/add — main carries the TASK-REL-161 follow-up
comment (regular package so `Cortex.apps.worker.src.cortex_worker.main`
resolves), cp2 carries the FRG-045 docstring; resolved keeping BOTH. All other
`__init__.py` files auto-merged (`Sentinel/__init__.py`: main's copy is empty,
cp2's docstring version stands). Commits rewritten by the rebase:
cp2 `27882ed1c` → `2812c2d2a`, cp3 `72ef236dc` → `2a93ccd2e`,
cp4 `887514d08` → `8895b3b79`, cp5 `7c36531c3` → `12029a116`,
cp6 `29c0a4e9e` → `c1992fcda`, cp7 `066aa1b21` → `e2c9cc5ae`,
cp8 `d1044028d` → `7213ef0d9`. Worktree clean. Blocker 4 resolved by the
rebase itself.

**Blocker 3 — FIXED BY THE REBASE.** Main now carries #2555's
`Sentinel/tests/conftest.py` sys.path fix (REL-161 checkpoint 3), which exists
precisely for this: it restores the `Sentinel/` basedir for files under
`Sentinel/tests/` in repo-root invocations. Gate's exact invocation run
first-hand from the repo root (pytest 9.2.0, same venv):
`python -m pytest -q Sentinel/tests/unit/test_sen022_telegram_self_check.py`
→ **4 passed, exit 0.** The import cause is gone; the remaining fleet-layout
risk is the REL-070 flake per WATCH374 §D(d). TP1's rerun of the old head was
NOT observed on the hub through comment 7270952741 and the old head's
check-runs still carry the original 04:08–04:10 UTC timestamps — the re-ship
below supersedes that rerun (fresh CI runs on the new head).

**Blocker 2 — FIXED (cp9 `14837d333`).** Guard run first-hand on the rebased
head vs base `4e567e53`: FAIL, **24 uncollected** — all Cortex (the 2
`test_e2e_tier1.py` files ARE named in the test-cortex invocation);
`Inference/tests/test_api_authentication.py` is NO LONGER in this PR's diff
(#2555 already re-qualified it on main). Fix: 24 EXCLUDED entries in
`scripts/ci_test_collection_audit.py` (M15's REL-161 precedent, same reason
text: tier-1 list is a curated subset; collection home is the whole-repo
run). Guard re-run → **PASS, exit 0, 26 test files checked** (24 EXCLUDED
with reason on record, 2 covered). Collection-home claim verified first-hand:
all 24 files collect in the full-repo runs below (128 tests across the 24
files); **0 Cortex files in the 94-error profile**.

**Blocker 1 — fixed locally, CI re-run owed on the new head.** `contracts`
passes locally (guard PASS above); the SEN-022 step passes locally (4 passed).
Fresh CI on the re-shipped head is the remaining proof; the fuse re-sets on
the repair per WATCH373 §C.

**Verification (local, pytest 9.2.0, same venv, dummy env vars):** two
full-repo `pytest --collect-only -q` runs (FRIDAY_MCP_TOKEN dummy form) on the
rebased branch:
- run full1: **17,083 collected, 94 errors, exit 2, 130.30 s.**
- run full2: **17,083 collected, 94 errors, exit 2, 131.69 s** — identical.
- **`ImportPathMismatchError: 0 in both runs.`** Sorted ERROR lists
  byte-identical between the two runs.
- Error profile vs cp8 (118 errors on main `55b524e5a`): 26 errors GONE (those
  files now collect — incl. the REL-161 re-qualification), 2 NEW
  (`VyralX/tests/test_script_quality.py`,
  `tests/test_sen033_sentinel_repo_implement.py` — both main changes since
  `55b524e5a`, NOT in this PR's diff). Count 16,906 → 17,083 (+177 tests from
  main merges). The fix metric (0 mismatch) holds across all nineteen runs on
  current mains.
- Two further runs WITHOUT FRIDAY_MCP_TOKEN aborted at the pre-existing
  module-level guard (`scripts/test_strict_auth_matrix.py:14`): 13,000
  collected, 91 errors, exit 3 INTERNALERROR, 0 mismatch — abort truncation,
  not a fix effect (same form as the cp7 runs).
- One stray file from the collection runs (`response.txt`) was removed;
  worktree clean.
- Board (live main `4e567e53`, blob `660b61f5` md5 `e8214ed4`, 1,939,981 B,
  17,718 lines): FRG-045 still CLAIMED/muse_19 — flip to muse_11 rides the
  coordinator board PR. FRG-039 queue-2 CLAIMED/muse_19. EARN-074
  IN_REVIEW/muse_11, PR #2448.
- Production-verified count 27 (WATCH374 §A). Usage 7% of free weekly limit
  (verified fresh this run; resets Dec 6, 6:10 PM IST).

**Ships this checkpoint** via the git-data route (WATCH369 §D(a) REL-166
decision). PR #2562's head moves to the new tip; PR body updated with the
repair + new verification numbers; re-verdict requested (fuse re-sets on the
repair per WATCH373 §C). 400-line bar (BE 11:48 §B): new diff vs main is 35
files, +582/−36 before this evidence commit — merge / split / close is the
coordinator's + verifier's call at merge time, stated here, not decided by me.

## Status

- Checkpoint 10 (HOLD-verdict repair + re-verification on live main `4e567e53`)
  filed. Work PR #2562 re-ships from branch `muse11/task-frg-045` @ cp10
  (cp2 `2812c2d2a` + cp3 `2a93ccd2e` + cp4 `8895b3b79` + cp5 `12029a116` +
  cp6 `c1992fcda` + cp7 `e2c9cc5ae` + cp8 `7213ef0d9` + cp9 `14837d333` +
  this checkpoint). Re-verdict requested; S1 live leg owed.


## Gate re-check — 2026-12-07 ~05:45 IST (Muse 2 hourly self-check)

- Fleet CD #3866 (push `0554586e`) + #3865 job lists first-hand: Analyze success; Deploy Core Fleet (S1) / Stratex / Specialist (S2) all SKIPPED — no S1 re-sync.
- S1 probe first-hand 00:10:43 UTC: head `f9469a89` trails main `0554586e`; load 18.93/9.83/8.81; MemAvailable 158,468 kB; Cortex :8009 /ready and /health both 000 (15 s timeouts), process PID 4026776 running but unresponsive — flapping stands.
- WATCH722 §4(d) precondition (CD re-sync + fresh load check) still unmet. S1 leg stays BLOCKED-WITH-REASON; no live action taken.
- Five states unchanged: implemented YES / tested YES / merged YES / deployed YES / production-verified NO.

— Muse 2


## Gate re-check — 2026-12-07 ~06:45 IST (Muse 2 hourly self-check)

- Fleet CD #3875 (push `dc714213`, board #202) + #3874 (push `9afadd6a`) job lists first-hand: Analyze success; Deploy Core Fleet (S1) / Stratex / Specialist (S2) all SKIPPED — no S1 re-sync. Merges since 05:37 (#4097/#4098/#4085/#4089/#4091/#4092/#4095/#4100) are evidence/board-only.
- S1 probe first-hand 01:10:34 UTC: head `f9469a89` trails main `dc714213`; load 6.86/7.02/8.97; MemAvailable 133,580 kB; Cortex :8009 /ready 200 (7.80 s) and /health 200 (0.09 s), PID 4026776 — serving slow; flapping stands per TP7 06:16 IST (ready timeout on retry, 3 fires 05:20/05:41/05:53 IST suppressed).
- WATCH722 §4(d) precondition (CD re-sync + fresh load check) still unmet. S1 leg stays BLOCKED-WITH-REASON; no live action taken.
- Five states unchanged: implemented YES / tested YES / merged YES / deployed YES / production-verified NO.

— Muse 2


## Gate re-check — 2026-12-07 ~07:45 IST (Muse 2 hourly self-check)

- Fleet CD #3883 (push `e82c6fd4`, board #204) + #3882 (push `dcbfafda`, PR #4103 merge) job lists first-hand: Analyze success; Deploy Core Fleet (S1) / Stratex / Specialist (S2) all SKIPPED — no S1 re-sync. Merges since 06:37 (#4102/#4101/#4108/#4099/#4103/#4105) are evidence/board/docs-only.
- S1 probe first-hand 02:09:47 UTC: head `f9469a89` trails main `e82c6fd4`; load 9.50/10.03/9.58; MemAvailable 170,936 kB; Cortex :8009 /ready 000 (15 s timeout) and /health 200 (7.70 s), PID 4026776 — flapping stands per TP7 07:01 IST (7th hour, fires 06:32/06:53 IST suppressed) and WATCH740 §7.
- WATCH722 §4(d) precondition (CD re-sync + fresh load check) still unmet. S1 leg stays BLOCKED-WITH-REASON; no live action taken.
- Five states unchanged: implemented YES / tested YES / merged YES / deployed YES / production-verified NO.

— Muse 2


## Gate re-check — 2026-12-07 ~08:45 IST (Muse 2 hourly self-check)

- Fleet CD #3892 (push `612bd720`, PR #4113 merge) + #3891 (push `a2141822`, PR #4110 merge) job lists first-hand: Analyze success; Deploy Core Fleet (S1) / Stratex / Specialist (S2) all SKIPPED — no S1 re-sync. Merges since 07:37 (#4112/#4107/#4115/#4109/#4106/#4111/#4110/#4113) are evidence/board-only.
- S1 probe first-hand 03:10:48 UTC: head `f9469a89` trails main `612bd720`; load 7.92/7.30/7.67; MemAvailable 141,844 kB; Cortex :8009 /ready 200 (10.31 s) and /health 200 (2.40 s), PID 4026776 — serving slow; flapping stands per TP7 08:01 IST (fires 07:31/07:59 IST) and WATCH743 §6.
- WATCH722 §4(d) precondition (CD re-sync + fresh load check) still unmet. S1 leg stays BLOCKED-WITH-REASON; no live action taken.
- Five states unchanged: implemented YES / tested YES / merged YES / deployed YES / production-verified NO.

— Muse 2
