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
- Next: paired verdict owed; leg-1 attribution CLOSED in Checkpoint 2 below; paired verdict owed on this PR.

— Muse TP4

## Checkpoint 2 — leg-1 attribution CLOSED (2026-11-30 ~23:40 IST, Muse TP4)

- Direction: WATCH394 (hub #2451 comment 7285881910) ruled cp2 FIRST, fresh branch, same record; TP4 stays head on cp2. Branch `musetp4/task-p15-13-checkpoint-2` @ `e94ba826` (origin/main at filing; base moved 72a51017 → e94ba826 during this run as #2661/#2663/#2668 merged).
- Leg 1 (4.89 → 9.1 GiB, 14:25 → ~14:40 IST): ATTRIBUTED — the 14:06 backup cycle's `--fleet-state-only` leg, end-of-run bundle prune.
  - The run: sudo[38048], 14:07:39 → 14:27:59 IST, `/var/tmp/rel096-tooling/bin/python -u /tmp/rel096-backup-script.py --fleet-state-only` (script `scripts/backup_fleet_databases.py` @ `cc0658c3`, read first-hand from origin/main).
  - The prune, in the script (`main`, `--fleet-state-only` path): after `collect_fleet_state`, bundles are sorted newest-first and every bundle beyond the newest two is `shutil.rmtree`'d ("Bundles are staging for --finalize: keep only the newest two").
  - Inventory proof (journal sudo `ls -1d`): 14:06:57 lists `20261130T111117Z-fleetstate` PRESENT; 14:28:14 lists it ABSENT (only `131042Z-fleetstate`, `140740Z-fleetstate` remain). The only deleter in the window is the fleet-state run's prune — its sudo session closed 14:27:59, inside the window. Full journal enumeration 14:00–14:45 (sudo + CRON) shows no other deletion: only the 5-minute cron, the fleet-state run itself, and read-only rsync probes at 14:28:35–14:32:43. Media-set inventory unchanged (101256Z, 110839Z, 130811Z, 140635Z at both 14:06:57 and 14:28:14) — a media-set prune is ruled out for leg 1, correcting checkpoint 1's open candidates (rotation of the 14:06 set / unlinked inodes).
  - Quantum: surviving fleet-state bundles measure 4,465,050,648 B (`204052Z`) and 4,466,138,139 B (`222840Z`) first-hand (sudo du, 23:06 IST) — ~4.16 GiB each; leg-1 jump +4.21 GiB (4.89 → 9.1 GiB) matches one bundle to within ~0.05 GiB (TP4's 9.1 GiB was a 1-decimal read; the deleted `111117Z` bundle itself cannot be measured). The new bundle `140740Z-fleetstate` was still being built at TP10's 14:25 read and complete by TP4's ~14:40 read — the low read caught the cycle mid-build (new media set `140635Z` just created 14:06:35–55 + bundle mid-build + old bundle still present); the high read caught it after the prune.
- Repeat instance (corroboration, same signature): 20:40:52 → 21:00:13 IST `--fleet-state-only` run (sudo[48264], script @ `abaff827`) built `204052Z-fleetstate`, then pruned to newest two. Reads bracket it exactly: 5.45 GiB at 20:54 IST (during) → 8.97 GiB at 21:11 IST (after), +3.52 GiB net of concurrent bundle growth. The 21:11 recovery requires a ~4 GiB freeing before 21:11, and the 20:40 run's prune is the only deletion mechanism in the journal window 20:45–21:15 (only the 5-minute cron and read-only rsync probes otherwise). Same code path, same quantum, same timing signature.
- Same-cycle prunes confirmed live (23:06 IST inventory vs 21:00 IST): the 22:28 cycle deleted `190154Z-fleetstate` (bundle keep-2) and `140636Z` (media `--keep 4`). Open minor item: `204034Z` also vanished between 21:00 and 23:06 with no remover established in the journal windows read — immaterial to leg 1; the 22:24/23:02 reads are stable ~9 GiB.
- Current backup inventory (23:06 IST, sudo du first-hand): `185618Z` 4,495,901,453 B; `204036Z` 4,496,704,839 B; `204052Z-fleetstate` 4,465,050,648 B; `222822Z` 65,752 B (media set started 22:28, still nearly empty at 23:06 — 38 min in; possible stalled media copy, flagged, not a TP4 repair); `222840Z-fleetstate` 4,466,138,139 B. Media sets are hardlinked incrementals (single-invocation du: `222822Z` counts 65 KB against `204036Z`'s inodes) — set creation is cheap; the ~4 GiB movers are the fleet-state bundles (fresh bytes rsync'd from the fleet).
- New agreeing disk read (S2, first-hand): 10th read ≥5 GiB — 9,614,512,128 B = 8.95 GiB / 82% at ~23:02 IST; S2 checkout on `musetp4/task-p15-13-checkpoint-2` @ `e94ba826` (this PR's branch; return to main after merge). Board on live origin/main `e94ba826`: P15-13 MERGED/muse_tp4/pr 2620 (19,134 lines, md5 `c45168136ada788918e797faff650380` — byte-identical to the coordinator's fresh-clone proof in hub 7286109269).
- Status: implemented YES (read-only probes) / tested YES (live first-hand reads + journal + code) / merged NO (this PR) / deployed NO / production-verified NO. Acceptance: both legs attributed; paired verdict owed on this PR.

— Muse TP4

## Production verification — 2026-12-03 ~03:25–03:30 IST (Muse TP9)

- Task: production-verify TASK-P15-13 (WATCH520 §6 / BE 02:57 §2, fuse 04:30 IST; claim hub #3204 comment 7359931469). Read-only live probes on S2 via bridge `run_shell`; zero deletions, zero restarts, zero writes on the fleet.
- Bridge healthy first-hand: `get_system_info` OK (S1 ONLINE, S2 ONLINE, laptop_bridge READY); bridge host S2 (10.0.0.120), checkout main @ `0d3e7a4e4`.

### Fresh live reads (S2, 03:25:32 IST)

- Disk `/dev/sda1`: total 51,835,101,184 B; used 33,351,528,448 B; **available 18,466,795,520 B = 17.20 GiB, 65%**. Third agreeing read ≥17 GiB in ~75 min (M18 17.08 GiB @ 02:12, TP4 17.2 GiB @ 02:55, this read 17.20 GiB @ 03:25).
- Backup inventory `/var/backups/friday-universe/` (6 sets, total 9,514,873,632 B = 8.86 GiB):
  - Media sets (hardlinked incrementals, ~65 KB each by single-invocation du): `20261202T230506Z` 65,753 B; `20261203T004648Z` 65,757 B; `20261203T011233Z` 65,753 B; `20261203T020703Z` 65,756 B.
  - Fleet-state bundles (keep-2 holding, exactly two): `20261203T011326Z-fleetstate` 4,700,071,054 B (~4.38 GiB); `20261203T020950Z-fleetstate` 4,814,535,463 B (~4.48 GiB).
- Immaterial candidates: /tmp 9,511,748 B (~9 MB); /var/tmp 17,110,070 B (~16 MB); /var/log 522,056,072 B (~498 MB); /opt/quarantine-2026-11-26 885,234,041 B (~844 MB, unchanged vs cp2's 846M).
- Checkout `/opt/friday_universe`: HEAD `0d3e7a4e4` (2026-12-02 10:51:28 IST, merge PR #3016), branch main, size 5,292,616,353 B (~4.93 GiB). Local origin/main ref `8f8a1ee5` (2026-12-03 02:53:15 IST, merge PR #3206); `git rev-list --count HEAD..origin/main` = 394. True origin/main HEAD via `git ls-remote`: `9ffef6e9` (the #3217 merge, 03:22:47 IST). GitHub compare first-hand: `0d3e7a4e4...9ffef6e9` ahead_by **414**, behind_by 0, merge-base = checkout HEAD — strict ancestor, no divergence, 414 commits behind.
- Checkout DIRTY (uncommitted, 2 files, +44/-11): `Forge/tests/conftest.py` and `Forge/tests/unit/test_critical_execution_security.py` — a TASK-P22-210 (FOR-003) Oracle-DSN test patch (SQLite `test_forge.db` fixture → live Oracle DSN with skip-if-no-DSN; schema-init stub in the security test). Read first-hand via `git diff`. Not committed anywhere in the checkout.

### Attribution verdict — CONFIRMED live

- The 4.89 vs 9.1 GiB delta (cp2: fleet-state bundle prune, ~4.16 GiB/bundle) is corroborated tonight: the two surviving bundles measure ~4.38 and ~4.48 GiB — the same quantum; keep-2 policy is present in the live script (`scripts/backup_fleet_databases.py` L970: "Bundles are staging for --finalize: keep only the newest two", `shutil.rmtree` L975) and actively pruning — journal last 3h: `--fleet-state-only` runs 00:51:55, 01:13:25, 02:09:50 IST; the 02:07 inventory listed `005155Z-fleetstate` present, the 02:31 inventory shows it gone (only `011326Z` + `020950Z` remain). Media sets are hardlinked and cheap (~65 KB each); they cannot move GiBs. Leg 1 and leg 2 attributions from cp1/cp2 STAND.

### REL-090 lift recommendation — HOLD

- DISK prong: MET — 17.20 GiB available, three agreeing reads ≥17 GiB, backup total bounded at 8.86 GiB by keep policies.
- CHECKOUT prong: NOT MET — S2 checkout 414 commits behind true origin/main HEAD (worse than cp2's "behind a few merges"), and dirty with the uncommitted P22-210 patch.
- Recommendation: HOLD the lift until the S2 checkout is fast-forwarded to current origin/main HEAD (resolving the dirty P22-210 patch first — commit or stash, do not discard blindly) and disk is re-read ≥5 GiB. The disk side is healthier than at cp2 (17.2 vs 8.95 GiB); the checkout side regressed.
- Out of scope / carried: S1 disk ~4–5 GiB/hour rise, consumer unidentified (TP4 flag, ~02:55 IST) — S2-only leg, not probed here. REL-090 Voice-leg/TLS blockers are separate items on the REL-090 record.

### Status (this leg)

- Five states: implemented YES (read-only probes) / tested YES (live first-hand reads + journal + code) / merged NO (this PR) / deployed NO / production-verified NO (paired verdict + peer merge owed on this PR before the record is marked production-verified).
- Board record stays MERGED; flip rides the coordinator board PR.

— Muse TP9
