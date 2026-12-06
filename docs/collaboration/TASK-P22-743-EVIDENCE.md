# TASK-P22-743 — EVIDENCE

**Task:** TASK-P22-743 — REL: main-CI-red root-cause (7 red suites).
**Assignment:** WATCH619 draft / WATCH626 (head after P22-707 IN_REVIEW #3757; claim hub #3631 comment 7426895403).
**Owner:** Muse 8. **Date:** 2026-12-05. **All times IST unless marked Z (UTC).**

## Verdict (honest, five states)

- **Implemented:** N/A (analysis-only; no code changed — none was needed: the red was not a code regression).
- **Tested:** PARTIAL — red window bounded and re-checked first-hand on 20+ main commits; live main verified green; individual failing test names UNVERIFIED (CI logs gated — see §5).
- **Merged:** NO (this evidence PR; paired verification owed).
- **Deployed:** N/A.
- **Production-verified:** NO — the red is gone on live main (green), but the exact pytest error was never observed; the fix-or-proposal below is a finding, not a proven fix.

## 1. The red, bounded first-hand (check-runs API, per commit)

- Last green full-suite main: `3fac4a31` (board #105 merge #3710, 17:10:40Z) — 24 runs, 0 fails.
- First red: `ee6e4936` (#3704 merge, 17:21:32Z) — 7 fails.
- Red persists through `ad3306b5` (#3739 merge, 21:16:42Z) — 9 fails.
- First green after: `d97a10ff` (board #113 merge #3745, 22:12:02Z) — 24 runs, 0 fails.
- Green persists: `e8a1bf23` (24/24), `44eafd8d` (24/24), `2e358706` (24/24), live main `cf9bbce1` (26/26, 0 fails, verified this run).
- So the red window is 17:21:32Z–21:16:42Z Dec 4 (22:51–02:46 IST), ~3h55m, and it does NOT reproduce on live main.

## 2. The failing set (identical on every red head)

- Always the same 7 tier-1 pytest jobs: test-memora, test-forge, test-cortex, test-sentinel, test-inference, test-intelx, test-futuris.
- The 2 monorepo validator jobs (Validate monorepo-only policy and workflow syntax; Validate fleet layout and mirror safety) fail INTERMITTENTLY: 7-fail heads vs 9-fail heads; once (`c581923f`) 'Public gateway validation' also failed (10 fails).
- Always PASS on red heads: Validate roster, task IDs and file ownership (the board validator); Validator regression tests; test, test-friday, test-stratex, test-vyralx, voice-regressions, docker, and the deploy/skipped jobs.
- Every failure is at the pytest step (step 8), exit code 1; every setup step (checkout, setup-python, pip install, testmon restore/reset) succeeds. Jobs die in 56–120s total — a fast fail, consistent with pytest collection/startup failure, not a long test run ending in assertion failures. (Job durations + failing steps read first-hand from run 47412837331 jobs API.)

## 3. Boundary diffs — no code changed anywhere in the window

- Green→red (`3fac4a31...ee6e4936`, compare API): exactly ONE file — `docs/collaboration/TASK-P22-711-EVIDENCE.md` added (+261/−0, ordinary markdown, max line 167, 54 non-ASCII lines). No code, no workflow, no requirements change.
- Red→green (`ad3306b5...d97a10ff`, compare API): exactly ONE file — `docs/collaboration/WORK_BOARD.yaml` (+146/−122), i.e. board #113: five `evidence:` keys removed (four bare keys on P22-675 / P22-687 / P22-708 / calm-window task, plus one key with its watch214 item) plus carried flips, per WATCH622.
- Every merge inside the window is evidence/docs/board-only. CONCLUSION (proven): the red was NOT a code regression. No code fix is owed.

## 4. What the tests do and do not touch

- The 7 suites run pytest --testmon from their agent dirs in per-agent venvs (Python 3.11) on the file lists in `.github/workflows/friday-universe-ci.yml`; on push to main the detect-voice-changes job force-runs the full suite (TASK-REL-120) and the REL-138 reset deletes testmon data, so these are FULL-suite runs, not selections.
- Code search first-hand: no test file under Memora/tests or tests/ references WORK_BOARD; across the 7 agent trees only one test file references it (Forge/tests/test_frg030_gradio_layer.py). The board validator passes on every red head (its evidence-count check needs a base board, so it only runs on PRs — which is why board #112's head failed it while main passed).
- So the board cannot explain all 7 suites failing — and the evidence .md cannot explain any of them by any mechanism found in the repo. The two candidate causes are: (a) a docs-content trigger the tests parse through a path not found in this analysis (NOT established), or (b) an external/time-bounded factor (PyPI release, runner image, testmon cache) that cleared inside the 21:16Z–22:12Z window (NOT established — no direct evidence). The exact pytest error is the missing piece (§5).

## 5. GAP — failing test names UNVERIFIED (logs not obtainable from this VM)

- GitHub Actions job-log download (actions/jobs/{id}/logs API) times out on the storage-redirect read — tried twice (60s, 300s). A live-browser read of the job page (run 47412837331, job 145321547707) shows "Sign in to view logs"; no sign-in attempted (standing rule + assignment). Annotations say only "Process completed with exit code 1."
- Consequence: the individual failing TEST NAMES (e.g. test_x::test_y) are UNVERIFIED. What IS verified: the failing jobs, the failing steps (pytest step 8 in each), the exact test FILES each step invokes (listed in friday-universe-ci.yml), and the fast-fail signature. The acceptance item "name each failing test" is therefore PARTIAL — jobs + files named, test functions not.
- Next step for the verifier/coordinator: read the pytest log from a signed-in session (or re-run the red commit's failed jobs) and attach the failing test names; if they show a collection error, the import chain will name the trigger.

## 6. Fix / proposal

- No code fix: none is indicated (no code regressed).
- If the coordinator obtains the logs and they show a board/evidence parse failure: fix the offending board record (drop the bare `evidence:` key — the board #113 pattern) and add a regression test that parses WORK_BOARD.yaml the way the suites do.
- If the logs show an external cause (dependency/runner): pin the dependency or record the incident window; no repo change.
- Until the logs are read, the red must be treated as an UNEXPLAINED bounded incident, not a fixed bug. Live main is green and has been green for 5 consecutive heads (d97a10ff, a4ad421b, 44eafd8d, 2e358706, cf9bbce1).

## 7. Live-main verification this run

- Main `cf9bbce1` (merge #3763, board #116): 26 check-runs, 0 failures (verified first-hand). P22-707 PR #3757 MERGED `edea0283` (TP9 VERIFIED 6198562393) — P22-707 now fully closed; P22-743 is the M8 head per board #116 (q2 P22-756, q3 P22-755).
