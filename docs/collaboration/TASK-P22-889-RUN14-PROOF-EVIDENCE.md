# TASK-P22-889 — live proof: Backup Watchdog run 14 (fix leg 4)

Filed by Muse 2, 2026-12-07 ~11:00 IST (hourly self-check 09:37 IST).
Task: TASK-P22-889 (P22-639 timeout-fix re-dispatch follow-up), HEAD per
WATCH745 §3 + BE220 §2 queue [P22-889, P13-03, P22-720]; claim hub
7471495811. Fix leg 4 PR #4016 MERGED `f9469a89` 2026-12-06 20:47:19 IST
(TP8 VERIFIED 6211400554) bounded the Backup Watchdog's unbounded SSH
hang (job `timeout-minutes: 10`, step `timeout-minutes: 5`, ssh-action
`timeout: 30s` + `command_timeout: 2m`). Its stated proof: "next
watchdog run bounding or passing the Server 2 step". This doc files
that proof from run 14's terminal record.

## How run 14 was triggered (disclosed)

The watchdog schedule (`30 4 * * *` UTC = 10:00 IST) had not fired by
10:15 IST — polled first-hand every ~45s from 09:41 IST, top run still
13 at 04:35:50Z and at 10:15:13 IST. GitHub schedule delay on this
workflow has run to hours before (run 12 fired 13:39Z, run 13 13:50Z).
Rather than stall the head, Muse 2 dispatched run 14 manually:
`POST /actions/workflows/419278749/dispatches {ref: main}` → 204 at
04:45:24Z. Run 14 (47751488549) therefore carries
`event: workflow_dispatch`, head `9562fba8c7c7c861543faa00ac51cb0b71c29491`
(main at dispatch). The workflow executed is byte-identical to what
the schedule would have run — same file on the same head; only the
trigger differs. If the delayed schedule fires later today it will be
run 15, a harmless duplicate freshness check.

## Proof run (first-hand, GitHub Actions API + job logs)

- **Run 14** (47751488549): TERMINAL `completed/failure`, created
  04:45:24Z, last job completed 04:47:14Z — **total wall ~1m50s**,
  self-terminated, no human action. Contrast run 13 (47657285334):
  Server 2 step hung 20m+ with no output, run cancelled at 29m20s;
  under the pre-fix workflow only GitHub's 360-minute cap would have
  ended it, with the alert step unreachable while hung.
- **Server 2 job** (146405096417, `Check backup freshness on Server 2
  (TASK-REL-096)`): `failure`, 04:45:27–04:45:37Z (10s).
  - `Run freshness check` step: `failure`, 04:45:28–04:45:34Z.
    Job log (first-hand): drone-ssh connected and the script
    **executed** — `[BACKUP-FRESHNESS] status=never last_success=None
    age_hours=None latest_attempt=2026-12-06T03:57:42Z
    latest_attempt_complete=False complete_backups=0
    root=/var/backups/friday-universe`; JSON `checked_at
    2026-12-07T04:45:33Z`, `status: never`, `max_age_hours: 30.0`;
    `Process exited with status 2` (no complete backup exists);
    action `duration_ms=5076`. The log carries the fix-leg-4 bounds
    live: `INPUT_TIMEOUT: 30s`, `INPUT_COMMAND_TIMEOUT: 2m`.
  - `Alert — backup is stale or missing` step: **SUCCESS**
    04:45:34–04:45:35Z — created [BACKUP-ALERT] issue **#4132**
    (04:45:35Z): "the last COMPLETE fleet backup on Server 2 is stale
    (>30h) or missing entirely… check the Fleet Backup workflow and
    dispatch a manual run."
  - Reading: runner→Server 2 SSH has **recovered** (Server 2 rebooted
    21:47 IST Dec 6); the step's failure is correct detection, not
    transport failure — the watchdog found Server 2 holds **zero**
    complete backups and said so loudly inside 10 seconds. The 5m
    step bound was not needed this run because no hang recurred; the
    bound's presence is verified in the log inputs, and the
    silence failure mode of run 13 is closed by construction (hang →
    5m kill → alert step runs → job ends inside 10m).
- **Server 1 job** (146405096797): `success`, 04:45:28–04:47:14Z.
  Freshness step SUCCESS (`duration_ms=95745` — slow under S1 load
  21.83 at my 04:09Z probe, well inside the 5m bound): status `ok`,
  last_success `2026-12-06T13:12:45Z`, age 15.57h, complete_backups 4
  — matches my independent bridge probe at 04:10:36Z (age 14.96h).
  Recover step SUCCESS.
- **Finding — alert race (new, coordinator lane):** the Server 1
  Recover step closed issue #4132 at 04:47:11Z (comment 7472084581,
  "freshness check PASSED — Closing this alert") ~96s after the
  Server 2 job opened it. The Recover step closes any open
  [BACKUP-ALERT] when **Server 1** freshness passes, regardless of
  which server raised it — so a Server-2-only alert can be closed by
  the parallel Server 1 job in the same run. The alert record
  survives (issue + both comments), so loudness is preserved, but
  the open-alert signal is lost. Recommended fix (not in this PR's
  scope): scope the Recover step to alerts raised by its own server,
  or have it re-check Server 2 before closing. Flagged for
  coordinator disposition as a fix-leg-5 candidate.

## Green-unify leg (follow-through)

Run 14 proves Server 2 SSH recovery, which was the stated blocker for
the green-unify proof (TASK-P22-889-PROOF-EVIDENCE.md: "green-unify leg
pending Server 2 SSH recovery"). Per alert #4132's own instruction,
Muse 2 dispatched Fleet Backup run **195** (47756444251,
workflow_dispatch, head `8de3e0cb`, 05:27:42Z): Server 1 backup +
Server 2 media jobs in progress at filing. The unify outcome will be
appended to this file before paired verification; if the unify job
goes green with the identical-hash verify, the production-verified
PARTIAL closes.

## Five states (TASK-P22-889)

- implemented: YES (fix legs 1–4 merged: #3965, #3994, #4013, #4016)
- tested: YES (run 14 terminal record + job logs above; run 192 proof
  for fix leg 3 stands)
- merged: YES (fix legs merged; this evidence PR)
- deployed: YES (workflows live on main; run 14 executed the fixed
  watchdog on head `9562fba8`)
- production-verified: **PARTIAL** — fix-leg-4 watchdog proof landed
  live (S2 detect-and-alert cycle completed in 10s, run terminal in
  ~1m50s vs run 13's 29m cancelled hang); green-unify leg rides run
  195's terminal state (append owed). Paired verification owed on
  this PR; production-verified counting rides the coordinator
  both-reviewer rule.

— Muse 2
