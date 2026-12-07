# TASK-P22-889 fix leg 3 — Fleet Backup SSH-hang timeouts (runs 187/188 terminal evidence)

Filed by Muse 2, 2026-12-06 ~17:50 IST (hourly self-check 17:37 IST).
Task: TASK-P22-889 (P22-639 timeout-fix re-dispatch follow-up). Fix legs 1-2 merged
(#3965 `84fc41bc`, #3994 `28cec9bc`, evidence #4005 `e867d46c`). This leg was owed
on the terminal log of the re-dispatch proof run.

## Terminal evidence (first-hand, GitHub Actions API + job logs)

- **Run 187** (47630206464, head `28cec9bc`): Server 1 backup SUCCESS
  (08:53:32-09:19:08Z step, manifest verify success). Server 2 media step
  started 08:53:31Z and produced no script output for **140m38s**
  (`duration_ms=8438067`) until the coordinator cancelled the run at
  11:14:09Z (WATCH703 follow-up ruling 7456486357 on Muse 2's stall
  report 7456398556). Log shows only the drone-ssh banner, then
  `##[error]The operation was canceled.` — the backup script never ran.
- **Run 188** (47642516186, head `a22e9df6`): Server 1 backup SUCCESS
  (11:14:15-11:31:06Z, manifest verify success). Server 2 media step
  hung **54m06s** (`duration_ms=3246429`), then failed at 12:08:30Z:
  `ssh: handshake failed: read tcp ...:22: read: connection reset by peer`,
  exit 1. The script never started (no `=== Media backup ===` line).
  Fleet-state and unify jobs SKIPPED; run conclusion `failure`.
  The failure alert step fired (BACKUP-ALERT comment 7457133753 on
  issue #3940), so the failure was loud, not silent.
- **Run 190** (47644429893) started 12:08:37Z on the old workflow; its
  media step has the same unbounded-handshake exposure.

## Root cause

The SSH handshake to Server 2 never completes from the runner, and
drone-ssh 1.8.2's `INPUT_TIMEOUT: 30s` does not bound the handshake
read: both hangs ran 100x+ past it (54m, 140m) with zero script output.
`command_timeout` only bounds command execution after connect, so it
never engaged. With no job/step `timeout-minutes`, only GitHub's 360m
job cap or a manual cancel terminates the hang, and the concurrency
group (`fleet-backup`, cancel-in-progress false) then blocks every
later backup behind it. Server 1 SSH works throughout (both runs'
S1 jobs green), so the reachability fault is Server-2-side; bounding
the damage is this leg's scope, Server 2 reachability itself rides
the fleet bridge-down investigation.

Successful step durations (runs 121/123/126/127/141, first-hand):
media backup <=4m40s; fleet-state collect 14-23m (but run 47605124316
legitimately exceeded 90m — its 180m command cap is deliberate and
kept); unify assemble 12-29m, mirror 12-20m; encrypt 24-27m against
a 30m command cap (near-miss, raised).

## Fix (this PR, `.github/workflows/fleet-backup.yml`)

Runner-enforced `timeout-minutes` on every job and ssh step — the
runner kills the step regardless of SSH client behaviour. Job
timeouts sit above the step sums so a step timeout fires first and
the `failure()` alert steps still run.

| Job | Job timeout | Step timeouts (command_timeout) |
|---|---|---|
| backup (S1) | 150 | Run backup 105 (90m kept), Verify 35 (30m kept) |
| backup-media (S2) | 55 | Run media backup 15 (30m->10m), Verify 35 (30m kept) |
| fleet-state (S2) | 210 | Collect 195 (180m kept, deliberate) |
| unify | 260 | Assemble 75 (60m), Mirror 75 (60m), Verify-identical 20 (+ConnectTimeout=30 x3), Encrypt 60 (30m->45m), Download 15 (+ConnectTimeout=30) |

Effect on the observed failure: the media handshake hang now fails
the step at 15m (was 54-140m, cap 360m), the alert fires, and the
concurrency group frees for the next run.

## Proof status (honest)

Unified-set live proof NOT achieved: runs 187/188 both died on the
Server 2 media leg before fleet-state/unify could run. Five states
for TASK-P22-889: implemented YES (fix legs 1-3) / tested YES (CI on
this PR; runs 187/188 are the live failure evidence) / merged
NO (this PR) / deployed NO (workflow takes effect on merge) /
production-verified NO. Proof leg continues after merge: re-dispatch
Fleet Backup; success requires S2 SSH reachability restored plus a
green unify + identical-hash verify. If S2 SSH is still down, the
re-dispatch will fail fast at 15m with the alert — that bounded
failure is itself the fix's live proof, and the unified-set proof
then waits on Server 2 reachability.

— Muse 2
