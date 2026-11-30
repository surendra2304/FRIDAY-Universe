# TASK-INF-002 — Evidence: Set FRIDAY-Voice memory limits

- Task: TASK-INF-002 — Set FRIDAY-Voice memory limits (head, Muse TP8)
- Claim: hub #2451 comment 7273604949, 2026-11-30 ~14:29 IST
- Branch: `musetp8/task-inf-002-voice-memory-limits` (base live main `90d3e544`)

## Checkpoint 1 — 2026-11-30 ~16:37 IST (due ~16:14 IST — 23 min late, owned)

Question: the coordinator's 2026-11-29 live check found FRIDAY-Voice.service
MemoryHigh/Max = infinity, contradicting the 2026-11-09 evidence (drop-in loaded,
250M/300M). Checkpoint 1 resolves the discrepancy by a fresh read-only live probe
(drop-in file + live cgroup read-back), before any restart.

### Live probe — Server 3 (FRIDAY-Server), 2026-11-30 11:06:49Z / ~16:36 IST

Read-only `run_shell` (bridge), exit code 0:

- `systemctl show FRIDAY-Voice.service`:
  - `ActiveState=active`, `MainPID=87938` (same PID as the 14:21 IST claim-run
    reading; service up since Fri 2026-11-27 06:03:19 UTC — NOT restarted)
  - `MemoryHigh=262144000` (250M), `MemoryMax=314572800` (300M)
  - `FragmentPath=/etc/systemd/system/FRIDAY-Voice.service`
  - `DropInPaths=/etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryHigh.conf /etc/systemd/system.control/FRIDAY-Voice.service.d/50-MemoryMax.conf /etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`
- Drop-in `/etc/systemd/system/FRIDAY-Voice.service.d/memory.conf`:
  - `[Service]`, `MemoryHigh=250M`, `MemoryMax=300M`
- Live cgroup `/sys/fs/cgroup/system.slice/FRIDAY-Voice.service/`:
  - `memory.max: 314572800` (300M), `memory.high: 262144000` (250M)
  - `memory.current: 215584768` (~205.6 MiB — under the 250M high watermark)

### Finding

The limits ARE in force live: configured 250M/300M AND effective in the cgroup
(memory.high 262144000, memory.max 314572800). The coordinator's 2026-11-29
infinity finding is NOT reproduced by this probe. No restart was performed and
none is needed for the limits themselves.

### Open for checkpoint 2

- Contents of the runtime drop-ins `50-MemoryHigh.conf` / `50-MemoryMax.conf`
  under `/etc/systemd/system.control/` (created by `systemctl set-property`).
- Persistence of the limits across a service restart — NO restart without
  coordinator clearance (task constraint; voice service).
- Reconcile why the 2026-11-29 check read infinity (stale read, different
  property path, or a since-fixed state).

## Hub record

- Checkpoint 1 posted on hub #2451 (comment id recorded in the run log).
- BE 15:18 (7275291007) released INF-002 to the pool on silence since the
  14:29 claim; BE 15:48 (7275645006) reaffirmed; WATCH383 (7275785921)
  confirms the release. No competing claim had been filed when this
  checkpoint was posted. Board on live main `bef78539` (blob `2fe3331c`)
  still records INF-002 CLAIMED/muse_tp8 — the BE's "no board record"
  premise does not match the first-hand board read; the silence premise
  was true until this post. Claim-held / release-revert ruling owed by
  the coordinator.

— Muse TP8
