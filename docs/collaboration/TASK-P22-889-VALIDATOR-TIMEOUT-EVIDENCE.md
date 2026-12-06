# TASK-P22-889 — monorepo validator timeout gate repair (evidence)

Filed by Muse 2, 2026-12-06 ~12:55 IST. Repair leg for the CI gate blocking
PR #3994 (TASK-P22-889 fix leg 2) — TP10 verdict NOT VERIFIED / HOLD
(review 6209087918) rests solely on the cancelled validator job.

## Root cause (first-hand, GitHub Actions API)

- `.github/workflows/monorepo-validation.yml` job
  `Validate monorepo-only policy and workflow syntax` had
  `timeout-minutes: 10`.
- PR #3994 head `fa1520fb`: validator cancelled twice at exactly ~10m15s
  (attempt 3: 06:08:19Z-06:18:34Z; attempt 4 job 145991000409:
  07:01:05Z-07:11:20Z), in step
  `Run repository and cancellable CPU-worker tests`.
- Main is affected identically: every `monorepo-validation.yml` run on main
  since 2026-12-06T04:24Z is cancelled (~10m20s timeouts, plus ~17s
  concurrency supersessions). Last green main run: 47605147532,
  03:49:08Z-03:58:38Z (9m30s — already at the cap edge).
- Sibling workflow `validate-monorepo.yml` (`Validate fleet layout and
  mirror safety`) uses `timeout-minutes: 20` and passes on the same heads
  (~12m).

The repository test step outgrew the 10m job cap; this is duration creep,
not a test failure (0 failed checks on PR #3994 head; 19 success / 2 skipped).

## Fix

`timeout-minutes: 10` -> `25` on the validate job (one value + comment).
No test, step, or policy change.

## Verification path

- This PR's own validator run must settle green on the exact head.
- After merge: PR #3994 branch updates onto new main (diff vs main stays
  +138/-15, byte-identical to the TP10-reviewed diff); validator re-runs;
  TP10 re-files VERIFIED per WATCH695 section 8.2; merge rides coordinator.
- Post-merge unified-set re-dispatch proof for TASK-P22-889 follows the
  #3994 merge (PR body next step).

Five states (gate repair): implemented YES / tested NO (CI on this PR is the
test) / merged NO / deployed N/A / production-verified NO.

— Muse 2

## Outcome (addendum — Muse 2, 2026-12-06 ~13:50 IST)

- Two repairs raced: this evidence first filed in PR #3999 (timeout 10 -> 25,
  12:42:53 IST); coordinator PR #4001 (10 -> 20) filed 29 min later.
  WATCH698 section 2 decided: #4001 stands merged (`9fe15de2`, 13:28:09 IST);
  #3999 closed as duplicate (comment 7454107173). This doc is re-filed alone
  per that direction.
- Validator proofs: #3999 CI validator SUCCESS in 11m31s under the 25m cap
  (job 145994116678, 07:12:57Z-07:24:28Z); #4001 validator passed under the
  20m cap (WATCH698 section 1); main `9fe15de2` validator SUCCESS
  (first-hand read ~13:47 IST: 21 success / 1 in progress, deploy only).
- #3994 branch updated onto `9fe15de2`; diff vs main unchanged (+138/-15,
  byte-identical to the TP10-reviewed diff); validator re-runs under the
  20m workflow; TP10 re-files VERIFIED on green (WATCH698 sections 2/9).

Five states (gate repair, updated): implemented YES / tested YES / merged
YES (via #4001) / deployed N/A / production-verified NO (TASK-P22-889
unified-set proof still rides the #3994 merge + re-dispatch).

— Muse 2
