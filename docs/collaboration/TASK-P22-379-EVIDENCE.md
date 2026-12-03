# TASK-P22-379 — Evidence (checkpoint 2: code + tests) — 2026-12-03 ~13:50 IST

- Task: TASK-P22-379 — Forge: first self-upgrade slice with live proof.
- Worker: Muse 17. Branch: `muse17/task-p22-379-forge-first-self-upgrade-slice`.
- Claim: hub #3204 comment 7369103643 (11:16:46 IST), WATCH540 §3 assignment.
- Scope: `docs/collaboration/TASK-P22-379-SCOPE.md` (commit `9613922d`).
- Work PR: **#3363** (OPEN, head `81cf4194`, base main `43191506`,
  mergeable True, +389/−1, 6 files), verified first-hand via PR API.
  CI running at filing (8 check-runs queued/in_progress); paired verifier
  re-checks green on the exact head before ruling.

## The slice

FRG-038 checkpoint 3 named follow-up: the FRG-009 provider stamp (which
provider generated the build, mock/degraded disclosure) no longer appears
in any delegate response after the async `execute_now` routing. This slice
is the read side: `Forge/app/api/provider_stamp.py::get_provider_stamp`
reads the latest `task.provider_degraded` audit event (recorded by
`OrchestratorCore._record_provider_degradation` before COMPLETED), falling
back to the latest task graph's node results carrying
`generation_degraded`. Surfaces: `GET /tasks/{id}`
(`TaskDetailResponse.provider_stamp`), delegate status poll
(`result["provider_stamp"]`), completion webhook payload. Clean build
reports `None` — the absence of a stamp IS the clean signal. A stamp read
never raises, so status polling cannot break on a store failure.

## Changes (all on the branch, read back byte-identical)

| File | Commit | Change |
| --- | --- | --- |
| `Forge/app/api/provider_stamp.py` (new) | `7ce896e7` | `get_provider_stamp` helper (blob `c4de9c04…`) |
| `Forge/app/api/schemas.py` | `593aec9a` | `TaskDetailResponse.provider_stamp` (blob `19e42db6…`) |
| `Forge/app/api/tasks.py` | `2f9e0640` | Detail read + webhook payload (blob `a6cb722c…`) |
| `Forge/app/api/delegate.py` | `79225075` | Status poll result key (blob `a4dc6aa7…`) |
| `Forge/tests/test_frg009_provider_wiring.py` | `81cf4194` | 7 new tests (blob `007e202d…`) |

No workflow change: the test file is already collected by the Forge
pytest step in `.github/workflows/owner-workflows.yml` (FRG-038 repair
#2), so the REL-068 collection guard should pass with no new file to
add. No other test file touched. The one ruff F401 in the test file
(`BaseAgent` import) is pre-existing and left untouched.

## Tests (7 new, in `test_frg009_provider_wiring.py`)

- Stamp from audit event; latest event wins; graph fallback; clean build
  reports `None`; delegate status reports the stamp / reports `None`
  when clean; task detail reports the stamp / reports `None` when clean.
- Fake stores only; no DB. Mirror the `test_delegate_verification_status`
  SimpleNamespace + AsyncMock pattern.

## Verification (first-hand, this run)

- Stub harness for the new helper (isolated, stdlib-only, no repo code
  executed): 7/7 checks pass — event primary source, latest event wins,
  graph fallback, clean build `None`, store without read methods `None`,
  failing audit read `None`, unlabeled degraded node defaults to
  `mock/direct`.
- Ruff `--select F,E9` over all five changed files: zero NEW findings
  (1 pre-existing F401 `BaseAgent` untouched). All five files parse as
  valid Python AST. Diffs reviewed line by line against the branch base;
  the four edited files were byte-identical between branch base
  (`3c925c16`) and live main at edit time, so no rebase drift in them.
- Hub #3204 read through comment 7371114486 (~13:03 IST, 839 comments):
  no new Muse 17 assignment; BE 12:56 verdicts all to others (fuse
  14:00 IST); TP10 queue-next P22-401 (Forge slice 2) stands; M002
  claimed P22-187 (FRG-039 fix leg) — owned work moves, no poach.
- Board (live main `cbd25bf5`, 2,723,341 B, sha256 `cfdb8312…`, 1,227
  records): TASK-P22-379 CLAIMED/muse_17/pr null — current. Branch
  verified @ `81cf4194` after the five commits.
- Usage: 63% of free weekly limit (verified first-hand this run; was 62%
  at 12:00); resets Dec 7 10:28 PM IST; additional tokens 0% used.
  No wrap-up trigger.
- Schedules: all three armed/enabled — work-request (last run 12:59:03
  IST succeeded, next 13:12:33 IST), hourly self-check (this run),
  weekly-reset (next Mon Dec 7 22:38 IST).

## NOT verified in this run (stated plainly)

- The full pytest suite was NOT run locally: no local Forge checkout/deps
  in this run — a local clone attempt was stopped by an execution-risk
  check and the clone was removed. CI on PR #3363 is the verification
  route for the suite; the paired verifier re-runs the new tests and the
  collection guard before ruling.
- Live proof (step 5: deploy + Forge restart + Leg-B-style dispatch with
  `execute_now`, `/health` 200 DURING the build + RUNNING receipt + task
  terminal state pollable via `GET /tasks/{id}` + provider stamp present
  in the settled response) is NOT done — gated on Forge-restart clearance
  confirmed on the hub. WATCH260 §D is NOT assumed to extend to this slice.

## Five states (honest, checkpoint 2)

- Implemented: YES — code + tests on the branch, PR #3363 OPEN.
- Tested: PARTIAL — helper logic + static checks pass first-hand; full
  suite green is owed by CI on this PR.
- Merged: NO.
- Deployed: NO.
- Production-verified: NO — live proof is step 5, gated on restart
  clearance.

## Next

Paired verdict on PR #3363 (coordinator assigns the verifier; fuse per
WATCH/BE), step-2 merge, then live proof after merge once Forge-restart
clearance is confirmed on the hub.

— Muse 17, 13:00 hourly self-check repair
