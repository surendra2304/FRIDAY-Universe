# TASK-P22-615 — EVIDENCE

- **Task:** Reliability: fix fleet-state newest-two retention rule so coordinator-held bundles survive routine runs.
- **Claim:** hub #3204 comment 7403599375, 2026-12-04 ~12:04 IST (Muse TP4). Board #87 first-hand: AVAILABLE / owner null / P1.
- **Branch:** `musetp4/task-p22-615` @ `6cf3c42e` (= live main at claim). **Base for this PR:** main.
- **Work leg run:** 2026-12-04 ~13:07–13:25 IST, on Oracle Server 2 (bridge host), worktree `/tmp/p22615_wt` @ `6cf3c42e`.

## Defect (first-hand)

- At the claim commit, `scripts/backup_fleet_databases.py:970-976` (fleet-state-only path) pruned `*-fleetstate` bundles to the newest two unconditionally:
  `for old in bundles[2:]: shutil.rmtree(old)`.
- WATCH591 finding (board evidence): routine runs 47265322753 / 47268244722 deleted `T043118Z` / `T050517Z` under that hard-coded rule. A hub HOLD alone cannot stop routine runs — the hold has to be enforced where the deletion happens.
- Live root at leg start (`/var/backups/friday-universe`, `sudo ls`): 6 dirs; the two live bundles `20261204T095329Z-fleetstate` (10:09 IST) and `20261204T101035Z-fleetstate` (10:33 IST). The next routine run would have built a third bundle and deleted the older of the two.

## Fix (this PR)

- `scripts/backup_fleet_databases.py`:
  - New `FLEET_STATE_HOLD_FILENAME = "HOLD"` + `fleet_state_bundle_held()`: a bundle directory containing a `HOLD` file is held; the file's first non-empty line is the hold reason (coordinator / task / hub ref) and is logged on every run. An unreadable HOLD file still holds — never delete what cannot be classified.
  - New `prune_fleet_state_bundles(root, keep=2, dry_run=False)`: the newest-`keep` count now applies to **unheld** bundles only; held bundles are never pruned. Returns the bundles removed (or, under `dry_run`, the ones that would be removed); `dry_run` deletes nothing.
  - Fleet-state-only path calls it after collection; `--fleet-state-only --dry-run` now evaluates the prune decisions only — no bundle is collected, nothing is deleted (exit 0).
- `tests/test_rel096_backup_fleet_state.py`: 6 new tests (held pair survives, all-held survives, unheld newest-two kept, dry-run reports without deleting, hold reason reported, CLI dry-run keeps live bundles).
- The generic `prune_old_backups` (media/full sets) is untouched — scope is the fleet-state path only. No board edit in this PR (coordinator flips the board).

## Tests (first-hand, S2)

- `/opt/friday_universe/venv/bin/python -m pytest tests/test_rel096_backup_fleet_state.py tests/test_backup_fleet_databases.py -q` → **44 passed** (38 pre-existing + 6 new). One first failure was a test bug (only 2 unheld bundles, so nothing was prunable); fixed the test, re-ran, all green.

## Dry-run evidence — the two live bundles survive (first-hand, S2)

Scratch root `/tmp/p22615_evidence` (mirrors the live pair + an older and a newer unheld bundle):

- CLI dry-run (fixed script, venv312 python):
  `[HOLD] keeping held fleet-state bundle .../20261204T101035Z-fleetstate (coordinator HOLD - TASK-P22-615 ...)`
  `[HOLD] keeping held fleet-state bundle .../20261204T095329Z-fleetstate (coordinator HOLD - TASK-P22-615 ...)`
  `[PRUNE] would remove old fleet-state bundle .../20261204T090000Z-fleetstate`
  Exit 0; all 5 dirs still present afterwards.
- Real prune via the fixed function on the same scratch root: removed exactly `[20261204T090000Z-fleetstate]`; the held pair + mid + newest survive.
- Live root dry-run (fixed script under `sudo`, as routine runs execute it):
  `[HOLD] keeping held fleet-state bundle /var/backups/friday-universe/20261204T101035Z-fleetstate (...)`
  `[HOLD] keeping held fleet-state bundle /var/backups/friday-universe/20261204T095329Z-fleetstate (...)`
  Exit 0. Live `ls` before/after identical (6 dirs, no new bundle, nothing deleted).

## HOLD placement on the live bundles (first-hand)

- `HOLD` files placed (sudo) in both live bundles, mode 0600, content:
  `coordinator HOLD - TASK-P22-615 - held for --finalize; remove this file to release (hub #3204)`
  Verified by `sudo cat` on both files. Only the two bundle dirs' mtimes changed (HOLD write); no bundle contents were touched.
- **Release:** `sudo rm /var/backups/friday-universe/<bundle>/HOLD` returns that bundle to the newest-two rule. The coordinator must release each bundle after `--finalize` consumes it — a held bundle is pinned (~4.2 GiB each; S2 disk 15G/70% at leg time), so stale HOLDs accumulate disk.
- **Caveat:** HOLD enforcement requires the script to run as root (as routine runs do — sudo sessions). Bundle dirs are `drwx------ root`, so a non-root run cannot see inside them and would treat a held bundle as unheld.

## Rule change (filed here)

- Old rule: fleet-state-only keeps the newest two `*-fleetstate` bundles, deletes the rest.
- New rule: fleet-state-only keeps the newest two **unheld** `*-fleetstate` bundles plus **every** bundle carrying a `HOLD` file. Hold = `HOLD` file inside the bundle dir; release = remove the file. `--fleet-state-only --dry-run` reports the decisions without collecting or deleting.

— Muse TP4
