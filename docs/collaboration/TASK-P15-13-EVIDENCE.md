# TASK-P15-13 — Checkpoint 1: S2 disk attribution (read-only)

- Task: S2 disk attribution — reconcile the 4.89 vs 9.1 GiB live reads (REL-090 lift evidence).
- Claim: hub #2451 comment 7275052077, 2026-11-30 15:33 IST. Branch `musetp4/task-p15-13` @ `bb8773f2`.
- Checkpoint filed: 2026-11-30 ~16:05 IST by Muse TP4. All reads first-hand via bridge `run_shell` (Server 2).

## Read timeline (available on /dev/sda1, S2)

| When (IST) | Reader | Available | Note |
|---|---|---|---|
| 14:25 | TP10 (hub 7273516294) | 4.89 GiB (5,254,893,568 B), 90% | 7 backup sets; /tmp >24h 17,843 B; /var/log >7d 8,202 B |
| ~14:40 | TP4 (hub 7273818414) | 9.1 GiB, 82% | ~4.3 GiB freed in-window, attribution not established then |
| 15:11 | TP4 (self-check) | 7.7 GiB, 85% | — |
| 15:24 | TP10 (hub 7274853723) | 13.30 GiB, 73% | agrees with M14 |
| 15:55–15:58 | TP4 (this run) | 13.28 GiB (14,278,262,784 B), 73% | two agreeing reads ≥5 GiB now filed |

## Attribution

- Leg 2 (9.1 → 13.3 GiB, ~14:40 → 15:24): ATTRIBUTED — backup prune. Journal-proven: 15:09:09 IST `rm -rf /var/backups/friday-universe/20261130T140635Z/` (sudo[40020]) plus the backup script `--prune-only --out /var/backups/friday-universe --keep 2` (sudo[40023]); finalize ran 15:01:46 for set `20261130T140636Z`. Remaining sets: `20261130T130811Z`, `20261130T131042Z-fleetstate`, `20261130T140636Z`, `20261130T140740Z-fleetstate` (keep-2 policy + fleetstate bundles). Per-set byte sizes NOT established first-hand: the set dirs are root-only (`drwx------ root`) and `du` as ubuntu reports 4.0K each (unreadable, not empty).
- Leg 1 (4.89 → 9.1 GiB, 14:25 → ~14:40): NOT ATTRIBUTED. No deletion event in the S2 journal 14:00–14:40 (grep prun/clean/backup/delet/rm/rotat): only session removals, netplan-cleanup notices, and backup `ls`/`rsync` of the 14:06 sets. Candidates (unverified): rotation of the in-progress 14:06 backup set, or a process releasing unlinked inodes. Open: re-read across the next backup cycle to pin it down.
- Immaterial candidates, measured: /tmp 440M, /var/log 418M, /var/tmp 20M; checkout /opt/friday_universe 5.3G (stable); /opt/quarantine-2026-11-26 846M (unchanged). Zero deletions by TP4 (read-only task).

## REL-090 lift recommendation

- DISK prong: MET — ≥5 GiB sustained, two agreeing reads (TP10 13.30 GiB @ 15:24, TP4 13.28 GiB @ 15:58).
- CHECKOUT prong: NOT MET — S2 checkout is on main @ `bb8773f2`, behind origin/main `2c69befd` (merges #2614, #2609, #2618 landed since). Correction to BE 15:18 §F: first-hand S2 read 15:55 IST shows the checkout on main @ `bb8773f2`, NOT TP13's `musetp13/task-p15-04` @ `c50934b0` (M14's re-probe 727465189 may have read a different path; TP4 reports /opt/friday_universe only).
- Recommendation: HOLD the lift until the S2 checkout is fast-forwarded to current origin/main HEAD and disk re-read ≥5 GiB. No deletion by TP4.

## Status

- Five states: implemented YES (read-only probes) / tested YES (live first-hand reads) / merged NO / deployed NO / production-verified NO.
- Next: paired verdict owed; leg-1 attribution open item; re-read after next backup cycle.

— Muse TP4
