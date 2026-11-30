# TASK-P11-05 — S2 disk grower diagnosis (read-only)

- **Task:** TASK-P11-05, S2 disk grower diagnosis. **Claim:** hub #2451 comment 7263696176 (~03:55 IST 2026-11-30), per WATCH357 §D (comment 7263508256).
- **Branch:** `musetp7/task-p11-05-s2-disk-diagnosis` from live main `dc3b8b9d`.
- **Scope:** read-only. Find what wrote ~4.2G on Oracle Server 2 between 02:02–02:53 IST (5.8G → 1.6G free). NO deletion.
- **Method:** read-only probes on Oracle Server 2 via Friday Bridge (`run_shell`, server 2, user `ubuntu`). No `sudo`, no writes, no restarts.

## Checkpoint 1 — verdict: the grower is the REL-096 fleet-backup mirror

**The REL-096 backup mirror landed two new backup sets in/around the window, into root-owned `/var/backups/friday-universe/`:**

- `/tmp/rel096-unify-s2.log` (modified 02:20 IST, inside the window): "Mirroring unified set 20261130T012956Z from Server 1" — `[FINALIZE] /var/backups/friday-universe/20261130T012956Z: complete=True (verify 55506 OK / 0 failed)`. Same run removed the merged media-only intermediate `20261130T013207Z/` and `[PRUNE] removed old backup /var/backups/friday-universe/20261129T035405Z`.
- `/tmp/rel096-fleet-state.log` (collection started 2026-11-29T20:02:24Z): fleet-state bundle complete, 55,304 files, MySQL `stratex_research` dumped; set `20261130T013439Z-fleetstate` on disk at 01:48 IST.
- `/var/backups/friday-universe/` listing (readable; set dirs are `drwx------ root`, sizes NOT measurable as `ubuntu`): sets present — `20261129T152538Z` (16:00), `20261129T175035Z` (18:36), `20261129T175037Z-fleetstate` (18:10), `20261130T012956Z` (02:14 IST, in-window), `20261130T013439Z-fleetstate` (01:48 IST). Parent dir mtime Nov 30 02:20 IST — no set added or removed after 02:20.
- **Independent confirmation of the low-water mark:** `/tmp/rel096-media.log` (03:24 IST): media backup `2026-11-29T21:54:54Z` aborted — `::error::Less than 2 GB free on /var — aborting backup to protect the server.` Free space was <2 GB at 03:24 IST, consistent with TP4's first-hand 1.6G / 97% at ~02:53 IST.

**Negative evidence (nothing else wrote gigabytes in the window):**

- All persistent files modified 02:02–02:53 IST in `/opt/friday_universe`: 133 files, 84 MB total — dominated by git pack files (~83 MB, worker fetch activity). `/var`, `/tmp`, `/var/tmp`, `/home`, `/root`, `/srv`, `/etc`, `/var/lib`: ZERO files modified in the window.
- No directory anywhere (checked to depth 4–5 under `/home`, `/tmp`, `/var/tmp`, `/opt/friday_universe`, `/var`) shows create/delete activity in the window, except `.git/objects/*` (fetch traffic) and `/opt/friday_universe/deploy`.
- No deleted-but-open file descriptors at ~04:00 IST; no coredumps (`/var/lib/systemd/coredump/` empty); swapfile 8G untouched since Oct 22; all sqlite/wal DBs <1 MB; biggest trees are static (`venv` 2.0G, `venv312` 1.6G, `FRIDAY` 724M — all mtimes Nov 23 or older); journal 220M; `/var/log` 396M (`syslog.1` 137M rotated Nov 29 00:00, outside the window).
- Syslog 02:xx IST shows Sentinel / Cortex / VyralX `SERVICE_DOWN` (connection refused) at 02:12 and 02:43 — services down in the window, but no `ENOSPC` / disk error lines.

## Current state

- `df` on `/dev/sda1` (49G): **5.3G free, 90% used** — 03:58 IST and again 04:06 IST, stable. The disk recovered ~3.7G between TP4's 1.6G read (~02:53) and 03:58 IST.
- **Recovery mechanism NOT proven.** It was not a backup prune (no set added/removed after 02:20 per parent mtime; no prune/backup job in cron or timers in 03:24–03:58; logrotate ran 00:00; tmpfiles-clean last ran Nov 29 14:59). Leading hypothesis, unconfirmed: a deleted-but-open file was closed when a process/session ended (user slices removed 03:04/03:05/03:25/03:55 IST; auth.log shows another worker ran root `lsof` at 03:02:12 IST). No open deleted file was captured while it existed — my `/proc/*/fd` check ran after the recovery.

## Fix proposal (for coordinator / owner clearance — NOT executed)

1. **Measure first (root read owed):** per-set `du` of `/var/backups/friday-universe/*` as root (TP7 as `ubuntu` gets `Permission denied` on the `drwx------` set dirs). Confirm the two new sets total ~4.2G.
2. **Cap REL-096 retention:** keep the latest 2 sets, prune older — requires coordinator/owner clearance. `/var/backups` is NOT inside the 2026-11-28 bounded cleanup authorization (`/tmp` >24h + rotated `/var/log` >7d only); TP10 must not delete backup sets on the standing authorization.
3. **Add a free-space pre-flight gate to the unify mirror step** (same 2 GB guard the media backup already has) so the mirror aborts *before* filling the disk instead of landing a set that drives it to 97%.
4. **Consider moving `/var/backups` off the 49G root disk** (or growing the disk): five full sets now sit on the root filesystem, and each nightly mirror re-creates the 97% condition.
5. **REL-090 hold:** recommend it STANDS. Free space is 5.3G (≥5G numerically) but the disk is still 90% used and the grower (unbounded backup retention, no mirror gate) is unmitigated — the next nightly mirror can re-fill it. The hold lifts on a clean read *after* retention is capped (P11-07), not on this transient recovery.

## Evidence log (probes, all read-only, bridge `run_shell` server 2)

- 03:58 IST `df -h`: `/dev/sda1` 49G, 44G used, 5.3G avail, 90%; `/opt/friday_universe` 5.2G; `/tmp` 16M; `/var/log` 396M; `/var/tmp` 20M.
- 03:59–04:06 IST: `du` top `/opt/friday_universe` (venv 2.0G, venv312 1.6G, FRIDAY 724M, Cortex 281M, Memora 271M); window `find` (133 files / 84 MB); whole-`/` `du` timed out at 40s (not used); `/var/log` newest (`syslog` 19.9M, `syslog.1` 137M @ Nov 29 00:00); journal 220M; `/home/ubuntu` 1.6G (worktrees, `.cache/uv` 409M, huggingface 142M — mtimes Nov 3–10); `/opt/quarantine-2026-11-26` 846M (Nov 26); `/var/cache` 176M; `/var/lib/snapd` 929M.
- Probe files: `/tmp/bridge-args/df.json`, `du-find.json`, `fast.json`, `probe3.json`, `probe4.json`, `probe5.json`, `probe6.json`, `probe7.json`, `probe8.json`, `probe9.json` (local scratch only, not filed).

## Open items

- Per-set sizes under `/var/backups/friday-universe/` (root read owed).
- Recovery mechanism 02:53 → 03:58 IST (leading hypothesis: deleted-but-open file closed; unproven).
- Coordinator ruling: retention cap + mirror free-space gate + whether the REL-090 hold lifts (recommend: stands until retention is capped).

## Checkpoint 2 — 2026-11-30 08:02 IST (completion)

- Fresh first-hand read (bridge run_shell, Server 2, 02:32:58Z = 08:02:58 IST): `/dev/sda1 49G 44G 5.3G 90% /` — identical to the 03:58, 04:06, 07:13 (WATCH367 §D(b)) and 07:27 (TP10) reads. Disk stable ~4h at 5.3G free / 90%.
- Diagnosis stands: grower is the REL-096 fleet-backup mirror into root-owned /var/backups/friday-universe/ (see checkpoint 1). No new growth since 04:06 IST.
- Coordinator ruling landed: WATCH367 §D(b) (hub #2451 comment 7266578195) — REL-090 hold LIFTED conditional (read-only / low-write legs); high-write legs still need a coordinator note.
- BE 07:18 §A (hub #2451 comment 7266683577) named the hub diagnosis post owed — filed as the completion post, hub #2451, 2026-11-30 ~08:05 IST.
- Fix proposal (NOT executed — clearance owed): root per-set du; cap REL-096 retention; 2 GB pre-flight gate on the mirror step; move /var/backups off the root disk. Coordinator ruling on the proposal owed in the next WATCH/BE run.
- Status: TASK-P11-05 COMPLETE — diagnosis task, no work PR (evidence-only, branch musetp7/task-p11-05-s2-disk-diagnosis). TP7 free, requesting next head.
