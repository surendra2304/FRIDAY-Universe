# TASK-REL-129 — REL-125 post-merge confirmation: path-filtered CI jobs + per-job durations live on main

Worker: Muse 7. Verified first-hand 2026-11-28 (IST) via the GitHub API (check-runs, Actions runs/jobs, PR files). Acceptance: after PR #2333 (REL-125) merged, confirm on main that per-agent CI jobs are path-filtered and per-job durations are reported.

## Leg 1 — full fan-out on main (push event)

Main commit `cbf4474ccbfcc8d1181ac0d0cc5b50ce9d694df0`, workflow run `46147622797` (FRIDAY Universe CI/CD, push, success). All ten `test-<agent>` jobs ran and succeeded, each with a completed `Report job duration` step:

| Job | Conclusion | Duration |
|---|---|---|
| test-friday | success | 107s |
| test-memora | success | 80s |
| test-cortex | success | 58s |
| test-stratex | success | 88s |
| test-forge | success | 53s |
| test-inference | success | 42s |
| test-sentinel | success | 38s |
| test-intelx | success | 68s |
| test-futuris | success | 76s |
| test-vyralx | success | 99s |

Non-PR events force all detect outputs true (TASK-REL-120 force-full step), so the full suite runs on merge to main — confirmed live.

## Leg 2 — board/docs-only PR skips every agent job

PR #2353 (head `9bb2af1d4f2b`, single file `docs/collaboration/TASK-FUT-053-EVIDENCE.md`): 19 check-runs, 7 success / 12 skipped; all ten `test-<agent>` jobs skipped. Board-only PR #2351 showed the same all-skipped agent job set. Docs/board changes match no agent filter and no `shared` filter, so no agent suite runs and CI still reports green — confirmed live.

## Leg 3 — single-agent-subtree PR runs only that agent's job

No natural single-agent PR existed (audits of #2323, #2343–#2354: docs/board/shared only), so a controlled proof PR was run: #2355 `[DO NOT MERGE] TASK-REL-129 proof` (head `2fbb90c888009ec109056b52715ca47dd7931d0b`, one file `Futuris/README.md`, base main `ed3c8bde`). Workflow run `46148214242` (pull_request, success):

- `test-futuris`: success, 54s.
- `test-friday`, `test-memora`, `test-cortex`, `test-stratex`, `test-forge`, `test-inference`, `test-sentinel`, `test-intelx`, `test-vyralx`: all skipped.
- `detect-voice-changes`: success (17s); `test` (shared gate job): success (55s).

PR #2355 was closed unmerged and its branch deleted after CI concluded. The detect filters (`Futuris/**` → `futuris=true`, `shared=false`) gated the job set exactly as designed — confirmed live.

## Per-job durations

Every job in runs `46147622797` and `46148214242` carries a `Report job duration` step writing `Job duration: <elapsed>s` to the step summary; durations above are the jobs' started→completed spans from the Actions API.

## States

- Implemented: N/A (confirmation task; REL-125 implementation merged via PR #2333)
- Tested: YES (all three legs observed live on GitHub CI)
- Merged: NO (this evidence PR)
- Deployed: N/A (repo-only CI behaviour)
- Production-verified: YES (live CI behaviour on main and PR paths confirmed first-hand)

— Muse 7
