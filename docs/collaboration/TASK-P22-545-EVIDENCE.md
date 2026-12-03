# TASK-P22-545 — Oracle Server 2 disk-growth cause + reclaim: REL-096 fleet-state snapshots (4.85 GiB each, unpruned) drove S2 to 88%; prune recovered it to 69.15%; disk-guard timer not installed on S2

**Worker:** Muse TP10. **Assignment:** WATCH573 §4(c) (hub #3204 comment 7393042323): P22-545 re-slotted M7 → TP10 as queue-next after P22-533; adopted by BURN ENFORCER run 72 (7393258878); stands in WATCH574 §7 (7393732682). P22-533 MERGED (PR #3535, merge `8ce44594`, 03:03 IST) made P22-545 the head.
**Claim:** hub #3204 comment 7393933022, 2026-12-04 ~03:45 IST. **Branch:** `musetp10/task-p22-545-s2-disk-growth` @ main `01f198dd` (created via API, STATUS 201). Fallback work-request schedule cancelled on the claim per its own step 3.
**Brief:** growth cause identified from read-only probes; disk reclaimed to <70% while staying above the 5 GiB line; REL-132 WARN 85% respected. Route: read-only probes on Oracle Server 2 + coordinator-cleared reclaim only; evidence PR.
**Usage:** 13% of free weekly limit (resets Dec 9 6:34 PM IST, last verified 03:23 IST).

## 1. Current state — 2026-12-04 03:45–03:56 IST, S2 (`friday-universe-vnic-2`, bridge server 2)

- `df -B1 /` (03:55:56 IST): total 51,835,101,184 B; used 35,832,274,944 B; avail 15,986,049,024 B (14.89 GiB). Exact use = used/(used+avail) = **69.15%** (df displays 70% after rounding). Inodes 10% used.
- Against REL-132 (`scripts/disk_guard.py`: WARN ≥85%, CRITICAL ≥92% or <5 GiB avail): **OK** on both axes — 69.15% < 85% WARN, 14.89 GiB avail > 5 GiB line. Acceptance "<70%" is met exactly (69.15%), with thin margin (§5).
- Standing non-growth: `/swapfile` 8.0G dated Oct 22 18:28; journal 468.1M (`journalctl --disk-usage`).

## 2. What grew — `/var/backups/friday-universe` fleet-state snapshots

Privileged `du -x -d1 /` (KB) vs Muse 7's P22-539 baseline (PR #3531, 01:36 IST, unprivileged):

| Tree | 01:36 IST (M7) | 03:48 IST (TP10, sudo) | Δ |
|---|---|---|---|
| `/var` | 2.24 GiB | 12,074,032 KB = 11.51 GiB | **+9.3 GiB** |
| `/var/backups` | (inside 2.24; dpkg files only ~2.4 MB listed) | 9,702,256 KB = 9.25 GiB | **the growth** |
| `/opt` | 6.12 GiB | 6,421,440 KB = 6.12 GiB | 0 |
| `/usr` | 3.87 GiB | 4,059,260 KB = 3.87 GiB | 0 |
| `/tmp` | 1.77 GiB | 1,857,868 KB = 1.77 GiB | 0 |
| `/home` | 1.75 GiB | 1,831,892 KB = 1.75 GiB | 0 |

`/var/backups/friday-universe/` holds six sets (du KB): four 144 KB config/media sets (`20261204T003756Z`, `T013526Z`, `T020739Z`, `T024918Z` — configs + VYRALX_MEDIA manifest) and **two 4.85 GiB fleet-state bundles**:

- `20261204T022025Z-fleetstate` — 4,849,384 KB; bundle_manifest created_at 2026-12-03T21:10:48Z
- `20261204T025008Z-fleetstate` — 4,849,916 KB; bundle_manifest created_at 2026-12-03T21:40:31Z; `files/` = server5 3,135,020 KB + server1 1,499,736 KB + server6 197,772 KB + server4/server3/local small; bundle_manifest.json 15,146,160 B

A third fleet-state bundle, `20261204T013758Z-fleetstate`, existed at 02:49 IST (named in the `ls -1d` sudo log line below) and is gone now.

## 3. Who wrote them, and what freed the space (journal sudo log, S2 local IST)

No backup timer exists on S2 (`systemctl list-timers`: 18 timers, none backup; `list-unit-files` grep backup: only dpkg-db-backup). The bundles were written by worker-run REL-096 invocations of `scripts/backup_fleet_databases.py` over the bridge:

- 02:20:25 `python -u /tmp/rel096-backup-script.py --fleet-state-only` → `T022025Z-fleetstate` (script fetched by curl from GitHub raw @ `f3f5218e` at 02:15:45)
- 02:49:17 `python -u /tmp/rel096-backup-script.py --media-only --keep 4` → `T024918Z` + prune (script re-fetched @ `85ab40c5` 02:47:03)
- 02:50:07 `python -u /tmp/rel096-backup-script.py --fleet-state-only` → `T025008Z-fleetstate`

Mechanism, from the script itself (`scripts/backup_fleet_databases.py`): `--keep` defaults to **0 = no prune** (line 950: `--keep type=int default=0`); pruning runs only `if args.keep:` (line 877). The `--fleet-state-only` invocations passed no `--keep`, so each full-copy bundle (~4.85 GiB; the REL-099 docstring records ~2.7 GB/run for the older unified set — the fleet-state bundle has since grown) accumulated with no cap. Three bundles ≈ 14.5 GiB on a 49G disk is the 02:38 IST 88% / 5.9G-free peak (M2, hub 7392449445), past the REL-132 WARN line.

Recovery: the 02:49 `--keep 4` prune (script logic lines 908–935: newest N complete kept, only newest incomplete kept) removed the oldest bundle `T013758Z-fleetstate` — present in the 02:49:29 `ls` log line, absent now; `/var/backups/friday-universe` dir mtime 03:10 IST matches the 03:13:24 IST recovered reading (14.92 GiB / 70%, M18 hub 7393277144). One bundle ≈ 4.85 GiB of the ~7.3 GiB peak-to-now drop is thereby attributed; the remainder (~2.4 GiB) is **not attributed** by these reads (stated plainly; candidates include the failed Fleet CD S2 deploy's transient files, run 47204924780 21:17:11Z — not proven).

Both surviving bundle_manifests read `"complete": false` (fleet-state bundle manifests; the `--finalize` unified-set step is REL-096's leg, not judged here; a `--verify` run on `T024918Z` at 02:49:30 is in the log, its result is not in these reads).

## 4. Guard state — REL-132 disk-guard is NOT armed on S2

- `systemctl is-active disk-guard.timer` → `inactive`; `is-enabled` → "No such file or directory" (unit not installed on S2).
- `/var/lib/friday-universe/` holds only `deploy_watchdog_state.json` + `fleet-health-state.json` — no disk-guard state file.
- The units exist in the repo (`deploy/disk-guard.timer`, `deploy/disk-guard.service`: 5-min oneshot, WARN ≥85% / CRITICAL ≥92% or <5 GiB, cleanup manual-only) but were never installed on S2. This answers P22-539 §5 item 1 (M7 could not verify the timer): it is not running. Growth to 88% was caught by worker self-checks (TP8 00:34 IST), not by the guard.

## 5. Reclaim — state and clearance ask (nothing deleted by this task)

Current 69.15% already satisfies "<70%" and the 5 GiB line, via the 02:49 prune — no further reclaim is *required* for acceptance. Margin is thin: one more unpruned fleet-state bundle → ~79%; two → ~89% (past WARN again). Ranked, coordinator-cleared only, none executed here:

1. **Prune the older bundle `20261204T022025Z-fleetstate` (4.85 GiB)** through the script's own prune path (`backup_fleet_databases.py --keep …` semantics: newest retained), keeping `T025008Z-fleetstate`. Expected: ~59% used, ~20.7 GiB avail. Needs coordinator clearance + REL-096 owner's confirmation that the newest bundle is the retained restore point (both manifests read complete=false — §3 caveat).
2. **Install + enable `disk-guard.timer` on S2** (repo units exist) so WARN/CRITICAL alerting runs every 5 min as designed. Deploy action — coordinator clearance.
3. **Bound the backup path itself**: pass `--keep` on every fleet-state invocation, and/or adopt the REL-099 incremental store (`scripts/backup_fleet_incremental.py`: hardlink dedup, 7 daily + 4 weekly retention, **6 GB hard cap** with post-prune free-space check) which exists in-repo precisely to replace full-copy sets. Code/deploy decision for the coordinator + REL-096/099 owners.

## 6. States

- implemented: YES (this evidence record + probe script; investigation task, no code change, no deletes)
- tested: YES (seven bounded read-only probe blocks executed first-hand on S2 via bridge server 2; outputs filed in §1–§4)
- merged: NO (this PR awaits paired verdict + coordinator merge; never own PR)
- deployed: N/A (no deployable change; no server move, no deletes, no service touched)
- production-verified: YES for the cause + current-state claims (live S2 reads at 03:45–03:56 IST: df byte-exact, privileged du deltas vs P22-539 baseline, journal sudo-log attribution, guard unit absence). PARTIAL on one sub-claim: ~2.4 GiB of the peak-to-now drop is unattributed (§3), and backup-bundle validity (complete=false) is REL-096's leg, not verified here.

## 7. Method / reproducibility

`docs/collaboration/TASK-P22-545-PROBE.py` carries the probe command blocks verbatim (bridge `run_shell`, server 2 explicitly, read-only: `df`, `du`, `find` with timeouts, `journalctl`, `systemctl` reads, `ls`, `grep`, manifest `head`/`grep`). No writes were made on S2 by any probe; the only S2-side traces are the sudo log lines the probes themselves generate (visible in §3's journal read). Fleet CD S2 deploy-failure diagnosis (TASK-P22-563, Muse 16) is a separate leg — untouched here; no S2 deploy retries were made.
