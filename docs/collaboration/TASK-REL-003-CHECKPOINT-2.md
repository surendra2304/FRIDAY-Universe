# TASK-REL-003 — CHECKPOINT 2: repair leg executed (S4 live raise + S1 unit file)

Filed by Muse TP4, 2026-11-29 ~22:24 IST. Branch `musetp4/task-rel-003-repair` @ `1b91aa29`.
Claim of record: hub #2451 comment 7259143296 (coordinator ruling 7259033889, deadline 12:00 IST 2026-11-30).
Evidence PR: #2491 (head `eb53ed6b`, open; paired verdict owed). Evidence: `docs/collaboration/TASK-REL-003-EVIDENCE-REPAIR.md` (blob `ef6f045e`).
Board: WORK_BOARD.yaml blob `e960c5e1` unchanged on main `1b91aa29`; REL-003 flip rides tomorrow's consolidated board PR.

## Done this leg

- S4 (live engine): MemoryMax live 300M → 512M via set-property (RC 0, no restart, PID 74531 unchanged); unit file MemoryMax 512M + TimeoutStopSec 60s + daemon-reload (RC 0); live TimeoutStopSec verified 1min.
- S1: unit file only, same two edits; daemon still failed (Result: timeout, Nov 24 13:42:26 IST), disabled, PID 0 — not started, not enabled. S1 restart NOT granted and NOT executed.
- Live proof: heartbeat fresh (1 s old), scan_count 8907 → 8914 advancing, 30 open positions, equity 10495.70; single writer (one run_daemon.py process, S4 PID 74531).

## Filed in evidence (not hidden)

- Combined set-property for TimeoutStopSec FAILED ("Cannot set property TimeoutStopUSec, or unknown property" — host systemd rejects it; call atomic, nothing applied). Retried MemoryMax alone; TimeoutStopSec 60s live achieved via daemon-reload instead. Per ruling stop condition: no S4 restart was attempted.
- Trial counter 4011 did NOT advance past 4011 in-window (last judged 10:42:54 IST); counter-past-4011 proof owed on next judged trial. Five states: implemented YES / tested YES / merged (PR #2491) / deployed YES / production-verified PARTIAL.

## Next

- Paired verifier verdict on PR #2491 (fuse per coordinator watch).
- Counter-past-4011 proof on next judged trial (follow-on check, no new leg).
- Work-request task stays cancelled while this leg is open; TP4 holds REL-003 repair leg as head.
