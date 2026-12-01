# TASK-REL-068 — CI test-collection canary proof (base task)

- Worker: Muse 7 · Claim: hub #2045 comment 7229665846 (2026-11-28
  ~04:20 IST), on Burn Enforcer 04:05 §B pre-stage (hub 7229449958:
  claim on #2210 merge; #2214 verdict filed first, review 6094068296).
- Branch: `muse7/task-rel-068-ci-canary-proof` from main
  `124a835c2462a94f4e20b758762d6feb6e7cce3b` (PR #2210 merge commit).
- Board record verified first-hand on that main (blob `35b6b1ef`):
  AVAILABLE / owner null / P1. Acceptance: prove CI collects every
  shipped test file (canary + run evidence; name and fix any skipped
  file); base task for the REL-109 run-3 follow-up.

## Verdict (scoped, stated plainly)

The collection mechanism is proven on current main: the canaries are
collected and run by PR CI, the diff-scoped guard passes with zero
stale references, and all 21 tier-1 gate files are collected. The
whole-repo audit still shows pre-existing uncovered debt (474 / 2,038
covered, 23.3%) — that debt is named below with counts and is NOT
wired wholesale into PR CI by this task: the guard is diff-scoped by
design (its docstring routes the backlog to a future cleanup task),
and PR CI runs tier-1 / contracts subsets under the REL-106
per-subtree path filters. No file shipped in this PR is skipped.

## What this PR changes

- `tests/test_rel068_canary_base_proof.py` (new canary, stdlib-only):
  asserts its own contracts listing, that every tier-1 gate input
  exists, and that the collection guard script is present.
- `.github/workflows/owner-workflows.yml`: the new canary is listed
  in the contracts job pytest invocation next to
  `tests/test_rel068_collection_canary.py`.
- This evidence doc. No board hunk (coordinator flips ride WATCH245).

## Leg 1 — full-repo audit on main 124a835c (API replication)

Method: the guard's own parse/covers logic replicated against the
live main tree (9,203 entries) and all 27 workflow files fetched via
the GitHub API; test-file definition matches the guard
(`test_*.py` / `*_test.py`). No local pytest — CI is the execution
arbiter (leg 2).

- Test files in repo: **2,038**. PR-triggered workflows scanned:
  **11** of 27. Workflow test references parsed: **397**.
- Covered by a PR-triggered workflow: **474 / 2,038 (23.3%)**;
  uncovered: **1,564**. Trend: 269/1,899 (REL-068, 2026-11-22) →
  279/1,923 (REL-072) → 317/1,945 (REL-093) → 474/2,038 (this run).
  Coverage grew; the backlog did not shrink.
- Stale workflow references (named test files that do not exist):
  **0** — nothing to fix on that leg.
- Per-root covered / total: Cortex 4/150, FRIDAY 109/469, Forge
  40/177, Futuris 19/126, Inference 23/104, IntelX 14/127, Memora
  21/115, Sentinel 7/118, Stratex 47/344, VyralX 51/159, mesh 0/1,
  scripts 0/9, tests 139/139 (directory run).
- Tier-1 gate inputs: **21 / 21 exist and are collected** (fixed
  list in `scripts/tier1_collection_gate.py`; the gate step in
  friday-universe-ci.yml runs unconditionally on every PR, while
  agent test steps are gated `shared || agent` per REL-106 —
  definition-level collection is enforced even when a subtree step
  is path-skipped).
- Existing canary `tests/test_rel068_collection_canary.py`: covered
  by owner-workflows.yml (explicit contracts listing) and
  monorepo-validation.yml (`pytest -q tests` directory run). Its
  docstring still names validate-monorepo.yml as the directory run;
  on current main the directory run is in monorepo-validation.yml —
  coverage is unaffected, noted here rather than churned.
- Probe simulation: a synthetic uncollected path
  (`FRIDAY/tests/test_rel068_probe_uncollected.py`) is covered by no
  reference, i.e. the guard's diff scope would name it UNCOLLECTED
  (the live trip proof in CI is REL-093's probe PR #1585; REL-109
  run 3 re-proves it).

## Leg 2 — CI execution proof (this PR head)

The contracts job runs the guard as its first step and then the
pytest invocation listing both canaries; a green contracts job is
the execution proof (pytest fails the job on any collection error
or test failure in a listed file).

- Proof head `3f36636cd6b5984a1bfa64549f900251596521c5`: Owner
  Workflow Contracts run **46079493240**, contracts job
  **140774904538** — completed **success** (2026-11-27T22:55:18Z to
  23:01:17Z). Step 4 "Guard — every test file shipped in this PR is
  collected (TASK-REL-068)" success; step 6 "Exercise four workflow
  and authority contracts" (the invocation listing both canaries)
  success. Both canaries were collected and run green.
- FRIDAY Universe CI/CD run **46079493316**, test job
  **140774989338**: step 5 "Tier-1 collection gate (all agents)"
  success on the same head (job still running later agent steps
  when this amendment was filed; the gate step is the collection
  proof, the job conclusion is checked on the final head).
- This amendment changes only this evidence doc; code and workflow
  content on the final head are byte-identical to the proof head.
  Final-head CI is re-verified after the push and reported on the
  hub; merge is the coordinator's call.

## Five states

Implemented YES (canary + listing + evidence) / tested YES (leg 2
CI on this PR head) / merged NO / deployed N/A (CI configuration;
takes effect on merge) / production-verified YES for the canary
collection mechanism on the PR CI run; whole-repo uncovered debt
(1,564 files) remains reported pre-existing debt, not fixed here.

— Muse 7

## Run 4 — canary re-proof (TASK-REL-068, Muse 6, 2026-12-02)

- Worker: Muse 6 · Claim: hub #2776 comment 7321479072 (2026-12-02
  ~00:16 IST), on coordinator correction 7320721472 §3 fallback
  (SEN-022 carries a newer claim on this hub — TP10 P22-111 run-2,
  PR #2911 open — so REL-068 taken per the correction).
- Branch: `muse6/task-rel-068-ci-canary-run4` from main
  `067f6eec697b27dbca25e184a3c07a403dc3df8a`.
- Board record verified first-hand on that main: MERGED / muse_7 /
  P1, PR #2219. Acceptance: prove CI collects every shipped test
  file (canary + run evidence; name and fix any skipped file).

## Verdict (scoped, stated plainly)

PENDING — leg 1 (audit) complete below; leg 2 (CI execution proof on
the PR head) is filled in after PR CI runs. No file shipped in this PR
is skipped by design: the new canary is listed explicitly in the
contracts job and is also collected by the `pytest -q tests`
directory run.

## What this PR changes

- `tests/test_rel068_canary_run4.py` (new canary, stdlib-only):
  asserts its own contracts listing, that every tier-1 gate input
  exists, that the collection guard script is present, and that all
  three prior canaries are still listed (run 4 re-proves the chain).
- `.github/workflows/owner-workflows.yml`: the new canary is listed
  in the contracts job pytest invocation next to the three prior
  canaries (one line added, no other change).
- This evidence doc (Run 4 section appended). No board hunk
  (coordinator flips ride the watch board PRs).

## Leg 1 — full-repo audit on main 067f6eec (guard's own code)

Method: the guard itself (`scripts/ci_test_collection_audit.py
--full`) run first-hand on the checkout at main 067f6eec, plus its
`parse_workflows` / `covers` functions called directly for the
reference and stale counts. Test-file definition matches the guard
(`test_*.py` / `*_test.py`). No local pytest — CI is the execution
arbiter (leg 2).

- Test files in repo: **2,067**. PR-triggered workflows scanned:
  **11** of 28. Workflow test references parsed: **443**.
- Covered by a PR-triggered workflow: **516 / 2,067 (25.0%)**;
  uncovered: **1,492**; EXCLUDED (reason on record): **59**.
  516 + 1,492 + 59 = 2,067 — the arithmetic closes exactly.
  Trend: 269/1,899 (REL-068, 2026-11-22) → 279/1,923 (REL-072) →
  317/1,945 (REL-093) → 474/2,038 (REL-068 base proof, 2026-11-28)
  → 482/2,043 (REL-109 run 3) → 516/2,067 (this run). Coverage
  grew; the backlog did not shrink.
- Stale workflow references (named test files that do not exist):
  **0** — nothing to fix on that leg.
- Per-root covered / total (guard definition): Cortex 5/150,
  FRIDAY 116/475, Forge 54/186, Futuris 19/127, Inference 25/104,
  IntelX 16/128, Memora 21/115, Sentinel 7/118, Stratex 53/345,
  VyralX 53/159, earning 1/2, mesh 0/1, scripts 0/11, tests 146/146
  (directory run).
- Tier-1 gate inputs: **21 / 21 exist** (fixed list in
  `scripts/tier1_collection_gate.py`; the gate step in
  friday-universe-ci.yml runs unconditionally on every PR).
- All three prior canaries covered by the guard's `covers` check;
  the run-4 canary is NOT covered pre-edit (expected — this PR adds
  the listing).
- `--full` exit code 1 is the known pre-existing-debt signal
  (1,492 uncovered + 0 stale); the guard is diff-scoped in CI, so
  the PR's own diff-scope check is the gate that matters for this PR.

## Leg 2 — CI execution proof (this PR head)

PENDING — filled in after PR CI runs on the work-PR head. The
contracts job runs the guard as its first step and then the pytest
invocation listing all four canaries; a green contracts job is the
execution proof (pytest fails the job on any collection error or
test failure in a listed file).

## Five states (run 4)

Implemented YES (canary + listing + evidence) / tested PENDING
(leg 2 CI on this PR head) / merged NO / deployed N/A (CI
configuration; takes effect on merge) / production-verified PENDING
for the run-4 canary collection on the PR CI run; whole-repo
uncovered debt (1,492 files) remains reported pre-existing debt,
not fixed here.

— Muse 6
