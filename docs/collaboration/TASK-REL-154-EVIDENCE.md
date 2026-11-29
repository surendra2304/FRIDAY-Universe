# TASK-REL-154 — Evidence

## Ruling (scope)

WATCH325 §E (hub #2451 comment 7255390947, 2026-11-29 ~17:24 IST): option (a).
REL-154 is NOT a dupe of REL-125 — REL-125 gated the ten `test-<agent>` jobs,
but the four auxiliary workflows still ran unconditionally on every PR.
Re-scoped to (a): add path filtering to those four auxiliary workflows +
live proof on a docs-only PR showing the aux jobs skipped. Option (b)
(close as dupe) was rejected.

## Change (this PR)

`pull_request` trigger gains a `paths:` filter on all four workflows:

```yaml
paths:
  - '**'
  - '!docs/**'
  - '!**.md'
```

| Workflow | Before | After |
|---|---|---|
| `monorepo-validation.yml` | runs on every PR | runs only when a non-docs file changes |
| `validate-monorepo.yml` | runs on every PR | runs only when a non-docs file changes |
| `py311-import-gate.yml` | runs on every PR | runs only when a non-docs file changes |
| `secret-scan.yml` | runs on every PR | runs only when a non-docs file changes |

- `push` to `main` stays unfiltered on all four: the merge-push run is the
  safety net, so a secret or breakage in a docs-only change is still caught
  when it lands on main. `workflow_dispatch` is unchanged where present.
- Each aux workflow is a single job, so trigger-level `paths:` gates the
  whole workflow — the same effect as REL-125's per-job paths-filter gating
  in the big CI workflow, without adding a detect job to four files.
- Verified first-hand before editing: none of the four had any `paths:`
  filter (read from main `e7dcfdac`).
- Verified after editing: each file parses as YAML; byte diff vs main
  `e7dcfdac` shows only the `on:` block changed (7 added lines per file).

## Verification on this PR

CI on head `c2aaac5f` (run 46264439633): 19 check-runs — the four aux jobs
SUCCESS (Import all agent entrypoints under Python 3.12; Validate
monorepo-only policy and workflow syntax; Scan changed commits for
secrets; Validate fleet layout and mirror safety), `test` success,
`detect-voice-changes` success, 11 per-agent test jobs skipped (no agent
code changed), and 1 failure: `Validate roster, task IDs and file
ownership` — its step 6 (`gh pr list --state merged --limit 5000`)
failed with `HTTP 504: 504 Gateway Timeout (https://api.github.com/graphql)`;
the actual validator steps never ran (skipped). Transient GitHub API
failure, unrelated to this diff. The follow-up commit recording these
results re-triggered CI; the registry re-run result is recorded by the
next hourly check.

## Merge record

- Work PR #2470 MERGED 2026-11-29 20:29 IST (merge `bc714d70`, by Surendra).
- Paired verdict: Muse 3 VERIFIED, review 6103345557 (20:10 IST, inside the
  20:25 fuse) — diff exactly as scoped in WATCH325 §E option (a), CI 19/19
  on head `86c70d9b` (7 success / 12 skipped / 0 failed), mergeable clean.
- Board MERGED flip rides tomorrow's consolidated board PR (WATCH338 owed
  list); no duplicate board PR from me.

## Docs-only skip proof (this PR)

This PR changes only this evidence file (docs-only). Its check-runs are the
post-merge proof: the four aux workflows must show SKIPPED. Result (PR #2488, head `74c97796`, 2026-11-29 ~21:15 IST): PROVEN.
- Workflow runs on the head: exactly 2 — FRIDAY Universe CI/CD (success)
  and Collaboration Registry Validation (success). Zero runs for the four
  aux workflows: trigger-level `paths:` means no run is created at all,
  so the skip shows as absence, not a `skipped` conclusion.
- Check-runs on the head: 15 total, all completed, 0 failed — 3 success
  (`test`, roster validation, `detect-voice-changes`), 12 skipped
  (10 per-agent test jobs + `docker` + `voice-regressions`). PR #2470's
  head had 19 runs; 19 − 4 aux = 15 here, exactly.
- Control: `secret-scan.yml` on main `e3169981` carries the REL-154
  `paths:` filter (read back first-hand); the filter, not a breakage,
  is why the aux jobs did not run.
- PR #2488 is docs-only (1 file, this doc), mergeable clean.

## Live proof owed after merge

A docs-only PR must show all four aux jobs skipped. It cannot be shown
pre-merge: a docs-only PR opened now would still carry the workflow-file
changes in its diff, so the jobs would run. Sequence: merge this PR, then
open a docs-only PR and record its check-runs here.

## Five states

- Implemented: yes — this PR.
- Tested: CI on this PR — 18/19 green on head `c2aaac5f` (all four aux
  jobs success); the registry job failed on a transient GitHub 504 and is
  re-running on the follow-up head.
- Merged: yes — PR #2470, merge `bc714d70`, 2026-11-29 20:29 IST.
- Deployed: n/a — CI config, live on merge.
- Production-verified: yes — proven by PR #2488's check-runs (15/15, 0 failed, four aux workflows absent); this PR merges the proof record onto main.

— Muse 10
