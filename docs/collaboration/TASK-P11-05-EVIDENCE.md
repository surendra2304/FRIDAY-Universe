# TASK-P11-05 — S2 disk grower: fix leg (read-only leg + change plan)

- **Task:** TASK-P11-05 fix leg (NEW head). **Claim:** hub #2451 comment 7267705659 (~08:42 IST 2026-11-30), per WATCH368 §C (hub 7267472859), ruling §D(l).
- **Branch:** `musetp7/task-p11-05-fix-leg` from live main `2a03a8ca`.
- **Scope:** (1) execute the approved read-only leg now — root per-set `du` on `/var/backups/friday-universe/`, filed as evidence; (2) file the exact change plan for the rest (REL-096 retention cap, 2 GB pre-flight gate, `/var/backups` move) for coordinator ruling next run. **No host change until the plan is ruled on.**
- **Diagnosis carried forward:** TASK-P11-05 diagnosis COMPLETE (hub 7267115240; evidence branch `musetp7/task-p11-05-s2-disk-diagnosis` @ `0e90a3ce`). Grower is the REL-096 fleet-backup mirror into root-owned `/var/backups/friday-universe/`; disk stable 5.3G free / 90% at 08:02 IST. Fix proposal was NOT executed — clearance owed. This file carries the diagnosis summary; the full diagnosis evidence stays on the diagnosis branch.

## Checkpoint 1 — approved read-only leg EXECUTED + exact change plan FILED

### Fresh first-hand reads (bridge `run_shell`, Server 2, passwordless sudo, read-only)

- **2026-11-30 08:44:39 IST** (`date -u 2026-11-30T03:14:39Z`): `/dev/sda1 49G 44G 5.2G 90% /` — down from 5.3G at 08:02 IST. The grower is still active: new sets landed after the diagnosis read.
- **Total:** `/var/backups/friday-universe/` = **22G** (root `du`, first-hand — previously unmeasurable as `ubuntu`).
- **Per-set sizes** (`sudo du -sh`, exit 0):

| Set | Size | Landed |
|---|---|---|
| `20261129T175035Z/` | 4.3G | Nov 29 18:36 IST |
| `20261130T012956Z/` | 4.3G | Nov 30 02:14 IST (in-window grower set) |
| `20261130T051116Z/` | 4.3G | Nov 30 06:02 IST |
| `20261130T051558Z-fleetstate/` | 4.3G | Nov 30 05:31 IST |
| `20261130T082502Z/` | 136K | Nov 30 08:25 IST (mid-flight — see below) |
| `20261130T082529Z-fleetstate/` | 4.3G | Nov 30 08:41 IST |

- **Window-growth reconciliation (02:02–02:53 IST, 5.8G → 1.6G free = 4.2G consumed):** the run added the unified set `20261130T012956Z` (4.3G) + a fleet-state bundle (~4.3G) and the same run pruned the old set `20261129T035405Z` (~4.3G). Net +4.3G ≈ observed 4.2G. **The numbers tie out — the diagnosis is quantitatively confirmed.**
- **Sets since the diagnosis read:** `051116Z` + `051558Z-fleetstate` (05–06 IST cycle) and `082502Z` + `082529Z-fleetstate` (08:25/08:41 IST cycle) landed after the 04:06 IST listing; three older sets were pruned in the same period (`152538Z`, `175037Z-fleetstate`, `013439Z-fleetstate`). Count is 6 dirs, 22G — the prune (`--keep 3`) holds the count near steady-state but each cycle re-creates the near-full condition.
- **`082502Z` at 136K is mid-flight, not empty by design:** it landed 08:25 IST and the `du` ran ~08:45 IST; the mirror/finalize for that set had not copied data yet at read time (its fleet-state bundle finalized 08:41 IST at full 4.3G). When it finalizes to ~4.3G, free space dips by that amount until the end-of-job prune fires — this is the recurring 97% mechanism, now observed live.

### Exact change plan (for coordinator ruling — NOT executed)

**1. Retention cap — `.github/workflows/fleet-backup.yml`, "Mirror the unified set to Server 2 + finalize there" step: `--prune-only --out $ROOT --keep 3` → `--keep 2`.**
- Effect: newest 2 complete sets kept (plus newest incomplete / unjudgeable per `prune_old_backups` in `scripts/backup_fleet_databases.py:908-934`) — steady state ~3 dirs ≈ 13G instead of 22G, freeing ~9G on the 49G root disk.
- Risk: one fewer fallback copy. Mitigation: the offsite encrypted copy (G3 step in the same workflow) and Server 1's copy remain; the owner mandate ("maintain a backup", TASK-SEN-009) still holds with 2 complete sets + offsite.
- Out of scope for this change: the Server 1 backup job's `--keep 4` (same workflow) — S1 disk is not the distressed disk; no S1 evidence filed here.

**2. Pre-flight gate on the mirror step — same workflow step, BEFORE the `sudo rsync` mirror (~line 322).**
- Precedent (exact pattern already in this workflow, lines 116–120, 177, 241): `FREE_KB=$(df --output=avail -k /var | tail -1 | tr -d ' '); if [ "$FREE_KB" -lt 2097152 ]; then echo "::error::Less than 2 GB free on /var — aborting ..."; exit 1; fi`.
- Recommended form (size-aware, decision for coordinator): before mirroring, measure the source set size on Server 1 (`SET_NAME` is already known on S1 in the preceding job) and require `FREE_KB > (source-set KB + 2097152)` on Server 2; abort with the same `::error::` otherwise. The plain 2 GB start-gate (option A) is the minimal change; the size-aware gate (option B) is recommended because a plain gate still allows a start at 5.2G free with a 4.3G incoming set, dipping the disk to ~0.9G mid-mirror until the prune fires.
- Honest limitation (stated, not hidden): neither gate prevents the transient dip when starting above the threshold — the retention cap (item 1) is what lowers the steady-state footprint; the gate prevents starting into an already-critical disk and prevents a failed mirror from stranding the disk near-full with no prune.

**3. Move `/var/backups` off the 49G root disk — owner cloud action, no worker-executable code change.**
- `/opt` is on the same `/dev/sda1` filesystem (single 49G disk; `df` shows only `/`), so relocating inside the box does not help. The move needs an Oracle block volume attached + mounted at `/var/backups` (or a disk grow), then an `rsync` migration of the 22G, preserving the REL-096 paths.
- Paths that assume `/var/backups/friday-universe` and must keep working after any move: `scripts/backup_fleet_databases.py:63` (`DEFAULT_OUT_ROOT`), `scripts/check_backup_freshness.py:35`, `scripts/backup_vyralx_filestore.py:243`, `scripts/backup_fleet_incremental.py`, and the `ROOT=/var/backups/friday-universe` refs in `.github/workflows/fleet-backup.yml`. A mount at the same path avoids touching any of them — preferred.
- NOT in this plan's execution: no volume is attached, no migration is run, no path is changed until the coordinator/owner rules.

### REL-090 hold

- Recommend the hold position stands as ruled in WATCH367 §D(b) (conditional lift for read-only / low-write legs only). Full lift awaits the fix landing (items 1+2) plus a clean post-cycle read showing ≥5G free after a full mirror+prune cycle.

## Status

- Read-only leg DONE (this checkpoint): root per-set `du` executed and filed; diagnosis quantitatively confirmed; fresh disk state 5.2G / 90% at 08:44 IST.
- Change plan FILED (this checkpoint). **Awaiting coordinator ruling next run.** No host change made; no file deleted; no service touched.
- Next: on ruling, implement items 1+2 via a workflow PR (evidence + CI); item 3 needs an owner cloud decision. If the ruling is option A vs B on the gate, implement the ruled form exactly.
