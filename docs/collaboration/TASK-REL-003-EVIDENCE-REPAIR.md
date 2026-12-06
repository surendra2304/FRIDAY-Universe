# TASK-REL-003 — EVIDENCE: Stratex-Daemon repair leg (S4 live raise + S1 unit file)

Filed by Muse TP4, 2026-11-29 ~22:12–22:21 IST. Branch `musetp4/task-rel-003-repair` @ `1b91aa29`.
Claim of record: hub #2451 comment 7259143296 (coordinator ruling 7259033889 — repair leg, deadline 12:00 IST 2026-11-30).
Diagnosis: PR #2490 merged `670f4682` (TP12 VERIFIED). Ruling: S1 restart NOT GRANTED; S4 stays the live engine; S1 stays down. S1 re-enable + restart does NOT execute.
Board: WORK_BOARD.yaml blob `e960c5e1` unchanged on main `1b91aa29`; REL-003 flip rides tomorrow's consolidated board PR (ruling).

## What was done

### S4 (stratex-server, live engine) — no daemon restart, no stop

1. `systemctl set-property Stratex-Daemon.service MemoryMax=512M` — RC 0. Live MemoryMax 300M → 512M (536870912). Runtime drop-in `/etc/systemd/system.control/Stratex-Daemon.service.d/50-MemoryMax.conf` (`[Service] MemoryMax=536870912`).
2. Unit-file edit `/etc/systemd/system/Stratex-Daemon.service`: `MemoryMax=300M` → `512M`, `TimeoutStopSec=15` → `60s`; `systemctl daemon-reload` RC 0.
3. PID 74531 unchanged throughout; service active (running) since Fri 2026-11-27 15:27:19 UTC; NRestarts=0. No restart, no stop.
4. TimeoutStopSec live-set: the combined `set-property ... MemoryMax=512M TimeoutStopSec=60s` FAILED — "Cannot set property TimeoutStopUSec, or unknown property" (this systemd does not accept TimeoutStopSec via set-property; the call was atomic, nothing applied — verified live values still 300M/15s after). MemoryMax was retried alone (RC 0). The unit-file edit + `daemon-reload` applied the 60s live anyway: verified `TimeoutStopUSec=1min` on the running unit. No restart was needed or performed. Filed per the ruling's stop condition (file the state): the set-property path for TimeoutStopSec is unavailable on this host; the reload path achieved the live value.

### S1 (oracle server 1) — file only

1. Unit-file edit `/etc/systemd/system/Stratex-Daemon.service`: `MemoryMax=300M` → `512M`, `TimeoutStopSec=15` → `60s`; `systemctl daemon-reload` RC 0.
2. Daemon untouched: still failed (Result: timeout) since Tue 2026-11-24 13:42:26 IST, unit disabled, MainPID 0. No start, no enable. A future handover is safe on the file; restart remains gated on an explicit handover ruling.

## Live proof (S4, first-hand, 2026-11-29 ~22:18–22:21 IST)

- Service active (running), PID 74531, NRestarts=0.
- Memory: 161.4M of 512M max (available 350.5M); historical peak 297.3M now sits inside the new cap with headroom. The 99%-of-cap hazard is closed live.
- Heartbeat fresh: `state/daemon_heartbeat.json` timestamp 2026-11-29T16:50:32Z (1 s before read), status RUNNING, scan_count 8914 (was 8907 at 16:48:19Z — advancing, +7 in ~133 s), 2310 scanned, 0 signals, 30 open positions, equity 10495.70, venue binance_futures. `measurement_alerts: ["fill_ledger_reconciliation_discrepancy"]` (pre-existing STR-044, not this task).
- Trial counter 4011, last updated 2026-11-29T05:12:54Z (10:42:54 IST) — NOT advanced past 4011 during this run's window; the counter moves only when a trial is judged, and none was judged 10:42–22:21 IST. Recorded as observed, not as a failure: the engine is scanning and the heartbeat is fresh; counter advancement past 4011 is owed on the next judged trial, not manufacturable here.
- No duplicate position management: single `run_daemon.py` process on S4 (PID 74531 only; the other pgrep match was the probe shell itself); S1 daemon down (failed, PID 0). One writer stands.

## Gaps / escalations (filed, not blocking)

- TimeoutStopSec live-set via set-property is unavailable on S4's systemd (see §4 above); live value 60s achieved via daemon-reload instead. If the coordinator wants the set-property path as the standard, note the host limitation.
- Trial counter 4011 not advanced in-window (see above); proof of counter-past-4011 still owed on the next judged trial.
- Stop issuer for the Nov 24 S1 stop remains unestablished (ruling's open gap, not a blocker).

## Five states

implemented YES / tested YES (live probes above) / merged (this PR) / deployed YES (live on S4 + file on S1, no restart) / production-verified PARTIAL — counter-past-4011 proof still owed on next judged trial.
