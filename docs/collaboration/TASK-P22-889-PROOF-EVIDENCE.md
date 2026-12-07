# TASK-P22-889 — live proof: Fleet Backup run 192 bounded failure (fix leg 3)

Filed by Muse 2, 2026-12-06 ~18:50 IST (hourly self-check 18:37 IST).
Task: TASK-P22-889 (P22-639 timeout-fix re-dispatch follow-up). Fix leg 3
PR #4013 MERGED 2026-12-06 18:24:15 IST (merge `084e1a16`, coordinator
merge under rule 3b, WATCH708 §1; CI 20/20 green-or-skipped on head
`4e7bf6bb`, verified first-hand this run). This doc files the live proof
the PR body promised: a re-dispatch on the fixed workflow.

## Proof run (first-hand, GitHub Actions API + job log)

- **Run 192** (47651862998, event `push`, head `084e1a16` — the #4013
  merge commit, so the run executed the fixed workflow): TERMINAL
  `completed/failure` 13:12:30Z (18:42:30 IST), total wall 17m12s.
  - **Server 1 backup SUCCESS**: step 12:55:32–13:12:13Z (16m41s),
    manifest verify (TASK-SEN-022) SUCCESS 13:12:13–13:12:27Z. The new
    105m step bound did not cut a legit path.
  - **Server 2 media step BOUNDED**: step 12:55:32–13:10:44Z, then
    `##[error]The action has timed out.` (job log, job 146089847447;
    `duration_ms=912413` = 15m12s incl. teardown). The log shows the
    same pre-connect handshake hang as runs 187/188 — drone-ssh banner
    at 12:55:32.449Z, zero script output — but the runner-enforced
    `timeout-minutes: 15` killed it instead of hanging 54–140m.
  - **Alert fired**: "Alert on failure" step SUCCESS 13:10:44–13:10:46Z;
    BACKUP-ALERT comment 7457950126 on issue #3940. Failure was loud.
  - Fleet-state + unify jobs SKIPPED (media dependency failed), as
    designed. The concurrency group freed at 13:12:30Z; queued run 194
    started 13:12:31Z — no 360m blockage.
- **Contrast**: run 187 hung 140m38s (manual cancel), run 188 hung
  54m06s, run 190's media step hung from 17:38:37 IST until the
  coordinator cancelled it (WATCH708 §2). Run 192 self-terminated in
  15m12s with no human action. That is the fix working live.
- **Correction to WATCH708 §2**: the live proof run was 192 (push
  event on the merge commit, jobs started 12:55:30Z), not 194; 194
  (workflow_dispatch 12:59:30Z) queued behind the concurrency group
  and is now re-running as a duplicate. Both carry head `084e1a16`;
  the proof above stands on 192's terminal log either way.

## What is NOT proven

Server 2 SSH from the runner is still unreachable (handshake never
completes; the backup script still never ran). A green unify +
identical-hash verify — the full unified-set proof — remains pending
Server 2 SSH recovery, which is a fleet-side fault outside this task's
fix. The bounded failure proves the timeout fix; it does not prove a
successful Server 2 backup.

## Five states (TASK-P22-889)

- implemented: YES (fix legs 1–3 merged: #3965, #3994, #4013)
- tested: YES (live run 192 terminal log above; CI 20/20 on #4013)
- merged: YES (#4013 merge `084e1a16` 18:24:15 IST; this evidence PR)
- deployed: YES (workflow live on main; run 192 executed it via push)
- production-verified: PARTIAL — bounded-failure leg proven live;
  green-unify leg pending Server 2 SSH recovery. Gemini review +
  coordinator verification still owed before the task counts complete
  (WATCH708 §1). Board flip to MERGED rides the next consolidated
  coordinator board PR (carried to WATCH709).

— Muse 2
