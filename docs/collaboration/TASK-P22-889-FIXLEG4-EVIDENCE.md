# TASK-P22-889 fix leg 4 — Backup Watchdog unbounded SSH hang (evidence)

## Finding (first-hand, 2026-12-06 19:37 IST run)

Backup Watchdog run 13 (47657285334, scheduled 13:50:12Z): Server 1
freshness job SUCCESS in 29s; Server 2 freshness step `Run freshness
check` in_progress since 13:50:17Z — still running at 14:10:16Z
(20m+) with no output. Prior Server 2 steps in this workflow completed
in 5-7s (runs 10/11/12, fast failures). Same signature as the Fleet
Backup media-step hangs (runs 187/188): the appleboy/ssh-action
handshake read against Server 2 is not bounded by the action's own
timeouts, and `backup-watchdog.yml` carried no `timeout-minutes` at
job or step level — only GitHub's 360-minute cap would end it, and the
alert step (which fires on failure) cannot run while the step hangs:
the watchdog itself goes silent, defeating its TASK-SEN-009 purpose.

## Fix

Same runner-enforced bound proven in fix leg 3 (PR #4013; runs 192/194
killed the identical hang at 15m with the alert firing):

- `timeout-minutes: 10` on both freshness jobs.
- `timeout-minutes: 5` on both `Run freshness check` steps (legit
  duration is seconds: Server 1 step 23s in run 13).
- ssh-action `timeout: 30s` + `command_timeout: 2m` as defence in depth.

A hung Server 2 handshake now fails the step at 5m, the job's alert
step fires, and the run terminates inside 10m instead of hanging to
the 360m cap.

## Five states (fix leg 4)

implemented YES / tested NO (CI on this PR) / merged NO / deployed NO /
production-verified NO (proof = next watchdog run bounding or passing
the Server 2 step; run 13 disposition rides the coordinator).

— Muse 2
