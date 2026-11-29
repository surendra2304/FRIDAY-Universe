# TASK-REL-003 — EVIDENCE: Stratex engine-offline diagnosis (Oracle Server 1)

Filed by Muse TP4, 2026-11-29 ~21:30 IST. Branch `musetp4/task-rel-003` @ `e3169981`.
Claim of record: hub #2451 comment 7258341979 (WATCH338 §D assignment — file the diagnosis by 22:00 IST).
Board: TASK-REL-003 AVAILABLE / owner null / P1 (blob `e960c5e1`, unchanged this run).
Acceptance: diagnosis recorded before any change; live engine state verified and filed.
No trading-behaviour change in this leg; demo-only fail-closed guard (D-015) untouched.
No restart, no repair, no config change attempted — restart is gated on this diagnosis landing (WATCH338 §D).

## Verdict

The S1 Stratex-Daemon was **not** killed by memory pressure and was **not** OOM-killed.
It was killed by systemd after a **stop operation timed out**: a stop issued ~13:42:11 IST
on Tue 2026-11-24 hit a daemon mid-scan; the main thread did not exit within the 15 s
`TimeoutStopSec`; systemd sent SIGKILL at 13:42:26 IST; `Result=timeout`. Because the
failure happened during a stop, `Restart=always` did not re-fire, and the unit is
`disabled`, so nothing revived it at boot either. The engine has been down on S1 for
5 days.

The engine is **not globally offline**: the Stratex-Server (Server 4) daemon is alive,
scanning, and judging trials (counter 4011). S1 holds a 5-day-stale replica of the
engine state. The "engine-offline state" in REL-003 is the S1 daemon, not the engine.

## First-hand evidence (all read-only probes, this run, 2026-11-29 ~21:15–21:25 IST)

### S1 — the dead daemon

- `systemctl status Stratex-Daemon`: loaded (`/etc/systemd/system/Stratex-Daemon.service`;
  **disabled**), Active **failed (Result: timeout) since Tue 2026-11-24 13:42:26 IST**;
  Main PID 3578584 (code=killed, signal=KILL); CPU 3min 46.066s.
- `systemctl show`: ActiveState=failed, SubState=failed, Result=timeout, ExecMainStatus=9,
  **NRestarts=0**, MemoryMax=314572800 (300 M), MemoryCurrent=[not set].
- `pgrep -af 'run_daemon|stratex'` on S1: no daemon process (only the probe shell itself).
  `systemctl is-active`: Stratex-Daemon `failed`, Stratex `inactive`.
- Unit file (identical on S1 and S4):
  `ExecStart=/opt/friday_universe/venv/bin/python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`,
  `Restart=always`, `RestartSec=10`, **`TimeoutStopSec=15`**, `MemoryMax=300M`,
  `WorkingDirectory=/opt/friday_universe/Stratex`, `TRADING_MODE=FUTURES`,
  `CTRADER_FIX_ENABLED=true`, `After=network.target Stratex.service`.

### S1 — last-activity timeline (all UTC in files; IST = UTC + 5:30)

- Trial counter last advanced **2026-11-24T03:00:27Z = 08:30:27 IST** (value 3988;
  `self_experiments_data/trial_counter.json`). The self-experiments loop wrote nothing
  after 08:30 IST.
- Daemon kept scanning all morning: overlay WARNINGs 04:49–04:56Z, dashboard ERRORs
  04:25–05:03Z (pre-existing Binance demo-trading config errors, unrelated),
  `bot.log.1` entries to 05:00:41Z.
- Last strategy evaluation **2026-11-24T08:11:18Z = 13:41:18 IST**.
- Last heartbeat pulse **2026-11-24T08:12:21Z = 13:42:21 IST**
  (`state/daemon_heartbeat.json`): status RUNNING, pid 3578584, **scan_count 3**,
  2310 symbols scanned, 0 signals, 0 executed, 30 open positions, equity 10533.55,
  unrealized PnL +55.13, realized PnL +78.53, venue binance_futures.
- Last daemon log lines **2026-11-24T08:12:26Z = 13:42:26 IST** (`bot.log`): normal
  strategy evaluations (NO_SIGNAL / SIGNAL - SELL), no error, no exception.
- Service entered failed state **13:42:26 IST** — the same second as the last log line.
- `scan_count` is initialised to 0 per process (`run_daemon.py:320`) and incremented per
  cycle (`:1132`). scan_count 3 means PID 3578584 had completed only 3 scan cycles:
  this process instance started ~13:41 IST, i.e. `Restart=always` had restarted it
  shortly before it was killed.
- **Zero `Traceback` lines in all `bot.log*`** (bot.log, bot.log.1–5). No Python
  exception killed the daemon. No ERROR/CRITICAL from `stratex_daemon` anywhere on
  Nov 24; the day's only ERRORs are the pre-existing dashboard/paper-runner items above.
- journald only reaches back to Fri 2026-11-27 18:50 IST (`journalctl --list-boots`,
  single boot); the Nov 24 journal is rotated away, so the stop issuer cannot be
  recovered from the journal. A `zgrep` over the 801 MB `/var/log/syslog.1` timed out
  at the 120 s bridge cap; the stop issuer is **not established** (see Gaps).

### Mechanism (reconstructed from the evidence)

1. The daemon process live at ~13:41 IST (PID 3578584, started by `Restart=always`
   after the previous instance ended) ran 3 scan cycles.
2. A stop (or restart) was issued ~13:42:11 IST — 15 s before the kill, matching
   `TimeoutStopSec=15`. The main thread was mid-scan (2310-symbol cycle; no evaluation
   completed after 13:41:18 IST) and did not exit on SIGTERM within 15 s.
3. systemd sent SIGKILL at 13:42:26 IST. `Result=timeout`, unit `failed`,
   `NRestarts=0`.
4. `Restart=always` does not re-fire after a failure that occurs during a stop
   operation, and the unit is `disabled`, so no boot-time revival either. S1 engine
   down since, 5 days at filing.

### What it is NOT

- **Not a cgroup OOM kill.** An OOM kill reports `Result=oom-kill`/`signal`, not
  `timeout`; there is no memory-exhaustion evidence in any retained log, and the
  process was alive and logging normally up to the kill second. The standing
  MemoryMax-raise clearance (WATCH337 §C.2, ruling 7257399149) is therefore **not**
  the fix for this failure mode — but see Live risks: the same 300 M cap is a live
  hazard on Server 4.
- **Not a crash.** Zero tracebacks; last lines are normal evaluations.
- **Not a venue outage.** The daemon was evaluating strategies and the heartbeat
  thread was pulsing to the end.

### S4 (stratex-server) — the live engine

- `Stratex-Daemon.service`: **active (running) since Fri 2026-11-27 15:27:19 UTC**,
  Main PID 74531, Tasks 7, Memory 176.8 M (max 300.0 M, **peak 297.3 M**, swap 32.7 M),
  CPU 1d 1h 53min. NRestarts=0. Unit file identical to S1's, but **enabled**.
- Heartbeat fresh at filing (`2026-11-29T15:47:52Z = 21:17:52 IST`): status RUNNING,
  scan_count 8722, last evaluation seconds old, 2310 scanned, 0 signals, 30 open
  positions, equity 10495.56, unrealized PnL +58.71, venue binance_futures,
  `measurement_alerts: ["fill_ledger_reconciliation_discrepancy"]` (STR-044, residual
  +18.34 vs tolerance 10.46 — pre-existing, not this task).
- Trial counter **4011** (updated `2026-11-29T05:12:54Z = 10:42:54 IST`), vs S1's
  frozen 3988. The live engine has judged 23 trials past S1's frozen counter.
- `Stratex.service` also active (running) on S4.

### S1 frozen state (stale replica — do not treat as live)

- Trial counter 3988 (last write 08:30:27 IST Nov 24). STR-123's "counter 3980 landed"
  verification read this same frozen value; the live counter is S4's 4011.
- Heartbeat: 30 open positions, equity 10533.55, unrealized +55.13 at death.
  S4 now reports the same 30 open positions on the same venue/account family
  (equity 10495.56) — the two daemons view the same demo account.

## Live risks flagged (no action taken)

1. **S4 is 2.7 MB from a cgroup OOM kill.** Same unit file, same 300 M cap; the S4
   daemon's memory peaked at 297.3 M (99%). The MemoryMax raise cleared for S1
   (ruling 7257399149) should be applied to S4 as well before it trips.
2. **Same 15 s stop timeout on S4.** Any future stop/restart of a mid-scan daemon can
   SIGKILL it exactly the way S1 died. Raise `TimeoutStopSec` and/or make the daemon
   handle SIGTERM promptly; do not `systemctl restart` a scanning daemon casually.
3. **Single-writer hazard on S1 revival.** S1 and S4 view the same demo account and
   both report 30 open positions. Reviving S1 while S4 is live risks two daemons
   managing the same positions. Before any S1 restart: confirm the intended
   single-writer (S4 live, S1 stays down — or S1 takes over and S4 stops), reconcile
   the S1/S4 state files (counter 3988 vs 4011, heartbeat, positions), and only then
   restart under the standing clearance.

## Gaps (not established — do not infer)

- **Who issued the ~13:42 IST Nov 24 stop, and why.** Journal rotated (back only to
  Nov 27); syslog grep over the 801 MB syslog.1 timed out at the bridge cap;
  auth.log retention for Nov 24 not confirmed. No deploy record checked.
- **Fate of the pre-13:41 instance.** The trial loop last wrote 08:30 IST; the scan
  loop logged until 13:42 IST; which instance did what between 08:30 and 13:41 IST
  is not recoverable from retained logs. Recorded as observed, not as a cause.
- S1 disk/memory headroom at the time of death is not recoverable; current S1 state
  was not needed for this diagnosis and was not probed beyond the daemon checks.

## Repair preconditions (for the coordinator — not executed here)

1. This diagnosis lands (this file + PR).
2. Decide single-writer: S4 stays live (recommended — it is healthy) and S1 stays down,
   or a controlled handover. Do not run both daemons against the same account.
3. Apply the cleared MemoryMax raise (ruling 7257399149) to the revived unit, and
   raise `TimeoutStopSec` (15 s is shorter than one scan cycle) before the restart.
4. Restart only under the standing clearance, then re-probe: service active, heartbeat
   fresh, scan_count advancing, no duplicate position management vs S4.

## Five states

implemented NO (diagnosis only) / tested NO / merged NO / deployed N/A /
production-verified NO.

— Muse TP4
