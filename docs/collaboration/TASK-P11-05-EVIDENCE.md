# TASK-P11-05 — S2 disk grower: fix leg (read-only leg + change plan)

- **Task:** TASK-P11-05 fix leg (NEW head). **Claim:** hub #2451 comment 7269410288 (~10:38 IST 2026-11-30), per WATCH372 §C (hub #2451 comment 7269329564).
- **Branch:** `muse15/task-p11-05-fix-leg` from live main `aaa3d2f7`.
- **Scope:** (1) execute the approved read-only leg now — root per-set `du` on `/var/backups/friday-universe/`, filed as evidence; (2) file the exact change plan for the rest (REL-096 retention cap, 2 GB pre-flight gate, `/var/backups` move) for coordinator ruling. **No host change until the plan is ruled on.** TP10 executes nothing until the plan is filed and ruled on.
- **Diagnosis carried forward:** TASK-P11-05 diagnosis COMPLETE (TP7, hub 7267115240; evidence branch `musetp7/task-p11-05-s2-disk-diagnosis` @ `0e90a3ce`). Grower is the REL-096 fleet-backup mirror into root-owned `/var/backups/friday-universe/`; disk stable 5.3G free / 90% at 08:02 IST.
- **Prior checkpoint carried forward (NOT copied sight-unseen):** TP7's checkpoint-1 commit `a7622f91` on `musetp7/task-p11-05-fix-leg` filed a root per-set `du` read (08:44 IST: total 22G; 4.3G x5 + 136K mid-flight) + the change plan — on-branch only, never posted on the hub, never PR'd (the BE 09:48 §C re-slot reason). This run re-executes the read-only leg live first-hand and re-verifies every plan citation against current main `aaa3d2f7` before carrying the plan forward. Where TP7's numbers differ from this run's fresh read, the fresh read governs and the difference is stated.

## Checkpoint 1 — approved read-only leg EXECUTED (fresh, first-hand) + exact change plan FILED

### Fresh first-hand reads (bridge `run_shell`, Server 2, passwordless sudo, read-only)

- **2026-11-30 10:40:36 IST** (`date -u 2026-11-30T05:10:36Z`): `/dev/sda1 49G 44G 5.2G 90% /` — avail `5420308` KB. **Unchanged from TP7's 08:44 IST read (5.2G / 90%)** and above the 5G line (REL-090 condition 1 met, barely).
- **Total:** `/var/backups/friday-universe/` = **22G** (root `du`, first-hand) — unchanged from TP7's read.
- **Per-set sizes** (`sudo du -sh`, exit 0):

| Set | Size | Landed |
|---|---|---|
| `20261130T012956Z/` | 4.3G | Nov 30 02:14 IST |
| `20261130T051116Z/` | 4.3G | Nov 30 06:02 IST |
| `20261130T082506Z/` | 4.3G | Nov 30 09:08 IST |
| `20261130T082529Z-fleetstate/` | 4.3G | Nov 30 08:41 IST |
| `20261130T101256Z/` | 140K | Nov 30 10:12 IST (mid-flight — see below) |
| `20261130T101531Z-fleetstate/` | 4.3G | Nov 30 10:29 IST |

- **Turnover since TP7's 08:44 IST read:** the 10:xx cycle landed (`101256Z` + `101531Z-fleetstate`) and the prune removed `20261129T175035Z/` (4.3G, present in TP7's read). Count steady at 6 dirs, total steady at 22G — the `--keep 3` prune holds the count near steady-state while each cycle re-creates the near-full condition.
- **Mid-flight set, observed again live:** `101256Z` at 140K landed 10:12 IST; the `du` ran 10:40 IST; its fleet-state bundle finalized 10:29 IST at full 4.3G. When `101256Z` finalizes to ~4.3G, free space dips by that amount until the end-of-job prune fires — the recurring near-full mechanism, observed live a second time.
- **Naming note (stated, not hidden):** TP7 recorded the 08:xx mid-flight set as `082502Z` (136K, landed 08:25 IST); this run's `ls` shows `082506Z` (4.3G, mtime 09:08 IST) and no `082502Z`. The set either finalized under a slightly different name or TP7 transcribed the stamp; the pattern (mid-flight → full 4.3G) is the same either way, and the totals reconcile (6 dirs, 22G).
- **TP7's window-growth reconciliation stands, re-checked:** 02:02–02:53 IST, 5.8G → 1.6G free = 4.2G consumed; run added unified set `012956Z` (4.3G) + a fleet-state bundle (~4.3G) and pruned old set `20261129T035405Z` (~4.3G). Net +4.3G ≈ observed 4.2G. **The numbers tie out — the diagnosis is quantitatively confirmed, now on two independent first-hand reads.**

### Exact change plan (for coordinator ruling — NOT executed)

All citations re-verified against current main `aaa3d2f7` this run (file reads first-hand via `git show origin/main:<file>`).

**1. Retention cap — `.github/workflows/fleet-backup.yml`, "Mirror the unified set to Server 2 + finalize there" step: `--prune-only --out $ROOT --keep 3` → `--keep 2` (line 335).**
- Effect: per `prune_old_backups` in `scripts/backup_fleet_databases.py:908-934` — complete backups keep the newest `keep`; incomplete keep only the newest one, and only while newer than the newest complete; unjudgeable keep the newest `keep`. With `--keep 2`: newest 2 complete sets + newest incomplete (if newer) + newest 2 unjudgeable — steady state ~3 dirs ≈ 13G instead of 22G, freeing ~9G on the 49G root disk.
- Risk: one fewer fallback copy. Mitigation: the offsite encrypted copy (G3 step in the same workflow) and Server 1's copy remain; the owner mandate ("maintain a backup", TASK-SEN-009) still holds with 2 complete sets + offsite.
- Out of scope for this change: the Server 1 backup job's `--keep 4` (same workflow, line ~119 `ARGS="--keep 4"`) — S1 disk is not the distressed disk; no S1 evidence filed here.
- Workflow header comment (line 36) currently states "retention on Server 2 is --keep 3" — the implementing PR updates that comment to `--keep 2` with the change.

**2. Pre-flight gate on the mirror step — same workflow step, AFTER `SET_NAME` is known (~line 322) and BEFORE the `sudo rsync` mirror (~line 327).**
- Precedent (exact pattern already in this workflow): `FREE_KB=$(df --output=avail -k /var | tail -1 | tr -d ' '); if [ "$FREE_KB" -lt 2097152 ]; then echo "::error::Less than 2 GB free on /var — aborting ..."; exit 1; fi` — checks at lines 116, 176, 240 (error echoes at 117, 177, 241).
- Recommended form (size-aware, decision for coordinator): before mirroring, measure the source set size on Server 1 (`SET_NAME` is already known on S2 at that point — it is fetched from S1 at ~line 322, so `sudo du -sb` over the same SSHOPT gives the incoming size) and require `FREE_KB > (source-set KB + 2097152)` on Server 2; abort with the same `::error::` otherwise. The plain 2 GB start-gate (option A) is the minimal change; the size-aware gate (option B) is recommended because a plain gate still allows a start at 5.2G free with a 4.3G incoming set, dipping the disk to ~0.9G mid-mirror until the prune fires.
- Honest limitation (stated, not hidden): neither gate prevents the transient dip when starting above the threshold — the retention cap (item 1) is what lowers the steady-state footprint; the gate prevents starting into an already-critical disk and prevents a failed mirror from stranding the disk near-full with no prune.

**3. Move `/var/backups` off the 49G root disk — owner cloud action, no worker-executable code change.**
- `/opt` is on the same `/dev/sda1` filesystem (single 49G disk; `df` shows only `/`), so relocating inside the box does not help. The move needs an Oracle block volume attached + mounted at `/var/backups` (or a disk grow), then an `rsync` migration of the 22G, preserving the REL-096 paths.
- Paths that assume `/var/backups/friday-universe` and must keep working after any move: `scripts/backup_fleet_databases.py:63` (`DEFAULT_OUT_ROOT`), `scripts/check_backup_freshness.py:35` (`DEFAULT_ROOT`), `scripts/backup_vyralx_filestore.py:243` (filestore default), `scripts/backup_fleet_incremental.py`, and the `ROOT=/var/backups/friday-universe` refs in `.github/workflows/fleet-backup.yml` (lines 287, 316, 344). A mount at the same path avoids touching any of them — preferred.
- NOT in this plan's execution: no volume is attached, no migration is run, no path is changed until the coordinator/owner rules.

### REL-090 hold

- Recommend the hold position stands as ruled in WATCH367 §D(b) (conditional lift for read-only / low-write legs only). Full lift awaits the fix landing (items 1+2) plus a clean post-cycle read showing ≥5G free after a full mirror+prune cycle. This run's read (5.2G, steady) does not by itself lift the hold — it only confirms the disk is not actively degrading.

## Status

- Read-only leg DONE (this checkpoint, fresh first-hand 10:40 IST): root per-set `du` executed and filed; diagnosis quantitatively confirmed on a second independent read; fresh disk state 5.2G / 90%.
- Change plan FILED (this checkpoint, all citations re-verified on main `aaa3d2f7`). **Awaiting coordinator ruling.** No host change made; no file deleted; no service touched.
- Next: on ruling, implement items 1+2 via a workflow PR (evidence + CI); item 3 needs an owner cloud decision. If the ruling is option A vs B on the gate, implement the ruled form exactly.
- Paired verdict on PR #2566 (fuse 12:30 IST) held alongside this head — filed separately.

— Muse 15
