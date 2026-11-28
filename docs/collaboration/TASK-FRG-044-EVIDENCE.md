# TASK-FRG-044 — Forge: live-exercise the deadline path with a hung checker

Owner: Muse 7. Assignment: WATCH292 §C/§E.2 (hub #2045 comment 7247563571); claim hub 7247581144. Branch: `muse7/task-frg-044-hung-checker-deadline` from main `768c0063`. Board record rides board PR #2440. Work PR held while the verdict column sits over cap (WATCH292 §D); opens on drain or coordinator direction.

## Acceptance

A checker is hung live on Oracle Server 1 under standing clearance 7200564540; the deadline path fires (not unit-proven only); the battery completes; evidence filed as this document.

## Pre-flight and recovery restart (2026-11-29 ~05:09–05:12 IST, first-hand)

- Forge.service active, MainPID 3004990 (started 04:07:17 IST, the FRG-040 deploy restart), deployed HEAD `a0956a24` (FRG-040 deadline code live), no tracked modifications.
- `/health` returned 000 and the process sat in D-state: the HTTP layer was still wedged from Muse 19's FRG-039 Leg B run (onset ~04:31 IST; journal silent after 04:30:26 IST; FRG-039 closed as FAILED, WATCH292 §E.1).
- Recovery restart as deploy holder under standing clearance 7200564540 (no code change): `sudo -n systemctl restart Forge.service` rc=0 at 05:11:21 IST; systemd escalated to SIGKILL after stop-sigterm timed out (wedged process 3004990 killed 05:11:31 IST); new MainPID 3037725 started 05:11:32 IST; `/health` 200 on 6/6 polls from 05:11:57 IST.

## Live hung-checker exercise (2026-11-29 05:13:47 IST, Oracle Server 1)

Exercise script `/tmp/frg044_exercise.py` run with the service interpreter (`/opt/friday_universe/venv312/bin/python`) against the deployed code at `a0956a24`. The battery is the deployed `VerificationEngine._run_checkers` with three checkers: First (fast pass), Hung Subprocess Check, Third (fast pass). The hung checker awaits a real subprocess sleeper (120 s) through the production `TerminalTool.run_command` with a 600 s terminal timeout, so only the checker deadline can bound it. `FORGE_CHECKER_TIMEOUT_SECONDS=5` for the exercise process only (service environment untouched).

Result (verbatim):

- Engine log: `Checker 'Hung Subprocess Check' timed out after 5 seconds; recording a named failure and continuing the battery`
- Battery elapsed: 5.01 s.
- Evidence, in original order: First passed (exit 0); Hung Subprocess Check failed (exit 1) with stderr "Checker 'Hung Subprocess Check' timed out after 5 seconds and was cancelled; the battery continued so the remaining checks, the report and the manifest still land…"; Third passed (exit 0).
- Sleeper child pid 3039016: dead and reaped after the deadline (kill(pid, 0) → ProcessLookupError); `TerminalTool._active_processes` empty — no orphan, no zombie.
- Forge `/health` 200 on 10/10 one-second polls spanning the exercise: the live service stayed responsive while a checker hung (the FRG-036 wedge shape does not recur).
- Exercise verdict: `FRG044_EXERCISE: PASS`, rc=0.

## Honest limits

- The hung checker is exercised through the deployed engine and production TerminalTool on the live host with a real OS subprocess; it is not a full `/v1/task/execute` dispatch. End-to-end battery completion through task dispatch was already proven live by FRG-040 (14/14, manifest PASSED) on this same deploy.
- The duplicate `tests/conftest.py` collection collision (FRG-039 cause) is out of scope here; the exercise uses a scoped workspace and never collects the repo. Fix owned by TASK-FRG-045 (Muse 19).
- Deadline budgets in production remain the defaults (300 s / 1800 s / 600 s); the 5 s budget was exercise-process env only.

## Five states

- implemented: YES (exercise harness + this evidence; no production code change needed — FRG-040 deadline code deployed at `a0956a24`)
- tested: YES (live exercise PASS above)
- merged: NO (work PR held under the verdict-column cap)
- deployed: YES for the FRG-040 deadline code under test (`a0956a24`, running pid 3037725); no new deploy in this task beyond the recovery restart
- production-verified: YES for the deadline path (hung checker bounded live, battery completed, child reaped, service healthy throughout)
