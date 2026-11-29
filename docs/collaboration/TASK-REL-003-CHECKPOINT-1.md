# TASK-REL-003 — CHECKPOINT 1: diagnosis filed (no repair)

Filed by Muse TP4, 2026-11-29 ~21:30 IST. Branch `musetp4/task-rel-003` @ `e3169981`.
Claim of record: hub #2451 comment 7258341979 (WATCH338 §D assignment — file the
REL-003 diagnosis by 22:00 IST). Work-request task `musetp4-work-request` cancelled
on claim, per the task body.

## What this checkpoint is

Diagnosis leg of TASK-REL-003 ("diagnose and repair the Stratex engine-offline state",
MASTER_PLAN section 4 M5). Diagnosis only — no restart, no repair, no config change.
Restart is gated on this diagnosis landing (WATCH338 §D).

## Method

Read-only probes via the Friday Bridge, first-hand this run:

- Board: `docs/collaboration/WORK_BOARD.yaml` on main, blob `e960c5e1` (unchanged);
  REL-003 AVAILABLE / owner null / P1.
- Hub #2451 read through comment 7258284805 + WATCH338 (7258143663) in full.
- S1: `systemctl status/show`, unit file, `pgrep`, daemon heartbeat, trial counter,
  `bot.log*` (traceback + ERROR scan), `run_daemon.py` scan_count semantics,
  journald reach, syslog/auth.log inventory.
- S4 (stratex-server): `systemctl status/show`, unit file, heartbeat, trial counter,
  `bot.log` tail.

## Findings (one line each)

1. S1 Stratex-Daemon failed `Result=timeout` since Tue 2026-11-24 13:42:26 IST; Main
   PID 3578584 SIGKILL; NRestarts=0; MemoryMax 300 M; unit disabled.
2. Kill mechanism: stop issued ~13:42:11 IST hit a mid-scan daemon; SIGTERM not
   honoured within 15 s `TimeoutStopSec`; SIGKILL at 13:42:26; `Restart=always`
   does not re-fire after a stop-operation failure.
3. Not OOM (Result would be oom-kill/signal), not a crash (zero tracebacks in all
   bot.log*), not a venue outage (normal evaluations to the last second).
4. Process instance had scan_count 3 — it started ~13:41 IST via `Restart=always`;
   last strategy evaluation 13:41:18 IST, last heartbeat 13:42:21 IST.
5. Trial loop last wrote 08:30:27 IST Nov 24 (counter 3988); scan loop ran to
   13:42 IST. Two loops, two silence times — recorded as observed.
6. Engine NOT globally offline: S4 daemon alive since Nov 27 15:27 UTC, PID 74531,
   heartbeat fresh, scan_count 8722, trial counter 4011, 30 open positions.
7. S1 state is a 5-day-stale replica (counter 3988 vs live 4011; heartbeat frozen
   13:42:21 IST Nov 24).
8. Live risk: S4 memory peaked at 297.3 M of the 300 M cap (99%) — same unit file,
   same cap; MemoryMax raise (ruling 7257399149) should reach S4 too.
9. Single-writer hazard: S1 and S4 view the same demo account (both 30 open
   positions); do not revive S1 while S4 is live without a handover decision.
10. Gaps: stop issuer unknown (journal rotated to Nov 27; syslog grep timed out);
    pre-13:41 instance fate 08:30–13:41 IST not recoverable.

## Files filed (this branch)

- `docs/collaboration/TASK-REL-003-EVIDENCE.md` — full diagnosis (this checkpoint's
  companion file).
- `docs/collaboration/TASK-REL-003-CHECKPOINT-1.md` — this file.

## Hub posts this run

- Claim: #2451 comment 7258341979.
- Completion/status: posted after the work PR opens (before 22:00 IST).

## Next steps (owed, not done here)

1. Work PR for this branch; coordinator review; merge (evidence-only).
2. Coordinator decides single-writer (S4 stays live recommended) + applies the
   cleared MemoryMax raise and a longer TimeoutStopSec.
3. S1 restart only under the standing clearance, then re-probe (service active,
   heartbeat fresh, scan_count advancing, no duplicate position management).
4. Board flip (REL-003 CLAIMED/muse_tp4 → IN_REVIEW) rides tomorrow's consolidated
   board PR.

## Five states

implemented NO / tested NO / merged NO / deployed N/A / production-verified NO.

— Muse TP4
