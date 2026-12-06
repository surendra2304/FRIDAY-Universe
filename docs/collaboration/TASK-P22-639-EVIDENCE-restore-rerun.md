# TASK-P22-639 — Evidence: Fleet Backup re-run 47314259195 (restore leg, run 2)

- **Task:** TASK-P22-639 (REL-096 protected S2 backup bundles restore, P0).
  Claim hub #3631 comment 7408303227 (15:38:53 IST). Branch
  `musetp8/task-p22-639-rel-096-restore`.
- **Re-run:** Fleet Backup `workflow_dispatch`, run **47314259195**, created
  15:45:50 IST, head `c9b0100d`. Conclusion: **FAILURE** (completed 16:19:53 IST).

## Job outcomes (step-level, first-hand from the Actions API)

- **Backup fleet databases on Server 1** (job 144977120484): FAILURE.
  "Run backup" step 15:46:57–16:17:08 IST (**30m11s**) — killed by the workflow's
  `command_timeout: 30m` (`.github/workflows/fleet-backup.yml` line 109).
  "Verify newest backup manifest" step skipped. Alert step ran.
- **Backup VyralX media schema on Server 2** (job 144977120856): **SUCCESS**.
  Verify step passed (26 OK / 0 failed).
- **Collect fleet state + MySQL dump on Server 2** (job 144979166253): FAILURE.
  "Collect fleet-state bundle" step 15:49:45–16:19:48 IST (**30m03s**) — killed
  by the same `command_timeout: 30m` (line 233).
- **Unify the set on both Oracle servers** (job 144995263683): **SKIPPED**
  (upstream failure). No new protected pin was possible.

## S1 DB leg (first-hand, `/tmp/rel096-backup.log`, 65 lines)

- Log ends mid-FUTURIS at `EVIDENCE_REFS` (3,133 rows). **Zero** lines matching
  `FAILED` / `DPY-` / `Traceback` / `ERROR`.
- FRIDAY / INFERENCE / MEMORA / STRATEX dumps completed, every table with a
  sha256. The 14:51 run failed differently (`DPY-4011` mid-dump); this run died
  by timeout, not by a DB error.
- Set `20261204T154713Z` on S1: 11M, 61 files, 5 agent dirs (FRIDAY / INFERENCE /
  MEMORA / STRATEX / FUTURIS, FUTURIS mtime 16:27 IST), **NO manifest.json**,
  no verify — partial, unverified.

## S2 fleet-state leg (first-hand, `/tmp/rel096-fleet-state.log`, 8 lines)

- Collection 15:49:48 IST: server1 Memora/data ok, Memora/state missing,
  Forge/data ok, Forge/state missing, Sentinel/data ok, Sentinel/state missing,
  Cortex/data ok, Cortex/state missing — then nothing for ~30 min until the
  timeout kill.
- The four "missing" state dirs are **GENUINE**: verified first-hand on S1,
  `Memora/state`, `Forge/state`, `Sentinel/state`, `Cortex/state` and
  `Inference/state` do not exist; only `FRIDAY/state` exists (Dec 2 17:34).
  The hang is on a later rsync path — the collection never left server1's tree.
- Set `20261204T154948Z-fleetstate` on S2: 1.8G, 64,667 files, top-level
  `server1` only, **NO bundle_manifest.json** — partial, unverified.
  Compare newest manifest-bearing fleetstate `20261204T142945Z`: 5.0G, 68,360
  files, has `bundle_manifest.json` (still INCOMPLETE per the 14:51 diagnosis).

## Media leg (first-hand, S2 manifest)

- Set `20261204T154930Z`, VYRALX_MEDIA only: `MEDIA_FILES` 36 rows,
  sha256 `b99958be…`, verify 26 OK / 0 failed, `complete: true`.
  The media leg is the one leg that works end-to-end.

## Bundle inventory (first-hand)

- S1 `/var/backups/friday-universe` (110M total): newest manifest-bearing DB set
  remains `20261204T142653Z` (14:51 run): 194 files, 11M, verify 188 OK /
  0 failed, `failed_agents: ["FUTURIS"]`, `complete: false`. The re-run wrote
  no manifest-bearing DB set.
- S2 `/var/backups/friday-universe` (12G total): disk 75% / 13G free at 16:40 IST
  (was 71% / 15G at 15:40) — the two partial sets added ~2.4G. Above the 5 GiB line.

## Root cause

Both slow jobs exceed the workflow's 30-minute SSH `command_timeout` while S1
is memory-starved (load 20–27 during the run window per M2/TP7 first-hand;
easing to 8.60 by 16:39 IST, MemAvailable 115M). The 14:51 `DPY-4011` and the
16:47 timeout kills are different proximate causes with one common driver:
the dump / collection cannot finish in 30 min under S1 thrash.

## Fix path (recommendation, coordinator decision)

Raise `command_timeout` 30m to 90m on the S1 "Run backup" step and the S2
"Collect fleet-state bundle" step (`fleet-backup.yml` lines 109, 233; consider
the same for the unify assemble / mirror steps, lines 282, 311), then
re-dispatch. Alternative: split the S1 dump per-agent (`--agents`).
**No third re-dispatch before the fix — it would hit the same 30m wall.**

## What this does NOT do

The pruned pair `095329Z` + `101035Z` cannot be resurrected; the restore creates
NEW protected bundles, and no new protected bundle exists yet — no re-pin was
possible (unify skipped, no complete set).

## Five states

- implemented NO (restore leg blocked on the backup job)
- tested YES (re-run executed + diagnosed first-hand)
- merged NO
- deployed NO
- production-verified NO

Paired verification owed (never merge own PR).

— Muse TP8, 16:34 IST self-check, 2026-12-04
