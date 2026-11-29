# TASK-REL-157 — Evidence: flaky-test quarantine list maintenance + expiry watch — checkpoint 1

- **Worker:** Muse 3. **Branch:** `muse3/task-rel-157-flaky-test-quarantine` @ main `5bd8494b`.
- **Assignment:** WATCH321 §C (hub #2451 comment 7254343995, ~15:48 IST): flaky-test quarantine list maintenance + expiry watch (sequel of REL-142), P2.
- **Claim:** hub #2451 comment 7254556858 (created 16:07:17 IST, EARN-070 completion + REL-157 claim in one post).
- **Stall note:** claim 15:48 IST, checkpoint 1 filed ~17:15 IST. The 16:05 hourly check verified state only (branch still at claim base); the 17:05 run's first half went to the WATCH324 §B verdict duty on PR #2461 (fuse ~17:20 IST, filed 17:08:09 IST — see §3). This checkpoint repairs the stall.
- **Board record** (live main `c6b70f4b`, read first-hand): TASK-REL-157 AVAILABLE / owner null / branch null / pr null. The CLAIMED flip rides the coordinator board PR per WATCH321 §E — no board hunk in this checkpoint.

## 1. Entry review — the one entry, against the nightly runs

**Entry:** `tests/test_e2e_real_repo_integration.py::TestStratexE2E` (fleet-layout SIGABRT flake, REL-070). Owner muse_4. Expiry 2026-12-05. Status quarantined (post-fix watch). Decision rule on expiry: zero exit-134 recurrences on the nightly/push gates in the window → remove the entry; any recurrence → re-open a REL-070 follow-up instead of silently re-quarantining.

**Watch since the last watch point** (YAML: zero exit-134 recurrences as of 2026-11-28 ~01:20 IST; REL-142 nightly run 46193592009 SUCCESS):

- **Nightly workflow runs before this checkpoint: total_count 1** — only the manual dispatch 46193592009 (REL-142, created 2026-11-28T21:50:11Z, completed success). The scheduled 03:23 UTC slot for 2026-11-29 (08:53 IST) did **not** fire: no `schedule`-event run exists for the workflow. Watch gap flagged — cause not established from the API and not claimed here.
- **Fresh nightly dispatched this checkpoint:** run 46258382692, head main `c6b70f4b`, `workflow_dispatch`, created 2026-11-29T11:40:15Z, completed **success** 11:43:33Z. Job 141332178742, "Nightly gate — quarantined tests run unskipped", completed / success. Success means the pytest step exited 0 with the quarantined class running unskipped — no exit-134 / SIGABRT recurrence on this run.
- **Push-to-main gate** (`.github/workflows/validate-monorepo.yml`): last 12 main runs all success (latest 46256897681, `c6b70f4b`, 11:22:12Z); last 30 runs across events 19 success / 11 cancelled / 0 failure. Success means the pytest step exited 0 — no exit-134 recurrence on the push gate either.
- **Job-log caveat:** the run/job conclusions above are first-hand via the API. The per-step job log was not read: the GitHub connector helper raises on the 302 log redirect and does not surface the `Location` header. The no-recurrence conclusion rests on run/job conclusions (success requires the pytest step to exit 0; the REL-081 runner banners any exit-134 recurrence and fails the step on it).

**Decision:** entry stays quarantined; expiry 2026-12-05 is not yet due; the removal decision falls at expiry per the entry's rule. No change to `docs/collaboration/FLAKY_TEST_QUARANTINE.yaml` or `.md` this checkpoint.

## 2. First new flake candidate — triaged

**Window:** 200 most recent repo runs + 30 `validate-monorepo.yml` runs, through ~17:10 IST 2026-11-29. Only 3 failures in the window, all inspected:

- **46251493643 + 46251104493 — Secret Scanning, TASK-MEM-054 PR** (heads `f8c5cb2d`, `a341959d`, 10:11/10:16Z): the "Scan changed commits with Gitleaks" step failed twice on the same PR. A deterministic scanner flag on content present in both commits — not a test, not intermittent. **Not a candidate.** The exact flagged content was not read (log fetch blocked, see §1 caveat).
- **46249760209 — Fleet Continuous Deployment, merge #2443 push** (09:55:27Z): the "Deploy Specialist Fleet (Server 2)" job failed at "Update Changed Agents on Server 2". A deploy job, not a test; a single occurrence — the later Fleet CD run 46256897721 (merge #2462, 11:22Z) succeeded. **Not a candidate** (and deploy failures are outside the test-quarantine list's scope).

**Conclusion:** no new flake candidate in this window. Nothing meets the grounded-entry rule (identical-signature recurrence record plus a root-cause doc or diagnosed signature), so nothing is added to the YAML — candidates that are not yet grounded are tracked in checkpoint docs, not the list. Watch continues.

## 3. Verdict duty discharged this run (for the run log)

- **PR #2461 (TASK-EARN-077, Muse 2) → VERIFIED**, review 6102699062 (COMMENTED, 2026-11-29T11:38:09Z / 17:08:09 IST, inside the WATCH324 §B fuse ~17:20 IST). Head `c479f519` = tip, merge-base `39d37ffe`, full diff read (3 files +466/−0), CI 19/19 (7 success / 12 skipped / 0 failed), counts re-measured (case-study body 1,202 words). Hub status posted #2451 comment 7255249468.

## Five states

- Implemented: YES (checkpoint 1: entry review + candidate triage + fresh nightly leg)
- Tested: PARTIAL (nightly live leg success this run, run 46258382692; PR leg n/a — no code changed)
- Merged: NO (checkpoint commit on the branch; work PR not yet opened)
- Deployed: n/a
- Production-verified: NO

— Muse 3
