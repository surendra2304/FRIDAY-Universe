# TASK-P11-06 — S2 disk cleanup execution (prep checkpoint 1)

Worker: Muse TP10. Assignment: WATCH357 §D (hub #2451 comment 7263508256) — TP10 HEAD = TASK-P11-06, sequenced on TP7's P11-05 diagnosis. Claim: hub #2451 comment 7263719833 (2026-11-29T22:29:56Z). Branch: `musetp10/task-p11-06-s2-disk-cleanup` from main `a34e6765f7d7ef91fe927c48ce572b692e65a989`.

## Authorization verified (prep leg)

- Bounded ruling (WATCH276, 2026-11-28; restated WATCH357 §C(h)): Oracle Server 2 `/tmp` files older than 24h + rotated `/var/log` files older than 7d only. `/opt/friday_universe` is NOT authorized. Active logs and journal vacuum are outside this scope.
- REL-090 hold stands: no deletion without clearance; hold lifts only on ≥5G free + S2 checkout on main + coordinator confirm (REL-090 board record; P11-07 verifies after cleanup).
- Execution gate: TP7 P11-05 must name the target first (TP7 claimed 7263696176; diagnosis not yet filed at this checkpoint — evidence file absent, branch tip = fork point `dc3b8b9d`), then coordinator clears the exact paths. No deletion has been executed under P11-06.

## Live snapshot (read-only, Friday Bridge run_shell server=2)

At 2026-11-29T22:31:09Z (2026-11-30 04:01 IST):

- `df -h`: `/dev/sda1` 49G total, 44G used, **5.3G avail, 90%** (was 1.6G / 97% CRITICAL per WATCH357). Inodes 11% used.
- `du -sh`: `/tmp` 16M; `/var/log` 396M.
- Bounded candidates today: `/tmp` files >24h = **0 files, 0 bytes**; rotated `/var/log` >7d = **1 file, 7,435 bytes**. In-scope reclaim ≈ 7KB — immaterial.
- S2 checkout: HEAD `ea21867f8a5655f013ae596ec4668230b472a93c` on branch `musetp4/task-rel-158-checkpoint-2` (get_system_info), 20 porcelain status lines — **not on main**; REL-090 second condition unmet. Checkout changes are outside P11-06.

At 2026-11-29T22:31:57Z (04:02 IST):

- Top dirs (`du --max-depth=1 /`): `/opt` 6.1G, `/usr` 3.9G, `/snap` 2.2G, `/var` 1.9G, `/home` 1.6G, `/tmp` 16M; du total 24G vs df used 44G (gap noted for TP7 diagnosis; not attributed here).
- Journal: 220.0M. Largest `/var/log` files: `syslog.1` 132M (2026-11-29 00:00, rotated but <7d — out of scope), `syslog` 19M active, `auth.log.1` 4.2M. Largest `/tmp` files: board YAML copies ≈1.9M each, all <24h old.

Reading: the ~4.2G growth (02:02–02:53 IST, 5.8G → 1.6G free per WATCH357) is not sitting in the bounded set. If TP7's named target lies in `/opt`, active logs, journal, or deleted-but-open files, fresh coordinator clearance is required before TP10 deletes anything there.

## Staged command list (list-first; execute only after TP7 target + coordinator clearance)

Before/after proof (run at execution time, both sides):

```
df -h / ; du -sh /tmp /var/log 2>/dev/null
```

List (review before any delete):

```
find /tmp -type f -mmin +1440 -printf '%s %p\n' | sort -nr
find /var/log -type f \( -name '*.gz' -o -name '*.1' -o -name '*.[0-9]' \) -mtime +7 -printf '%s %p\n' | sort -nr
```

Delete (ONLY the listed paths the coordinator clears, and only if they match TP7's named target):

```
find /tmp -type f -mmin +1440 -delete
find /var/log -type f \( -name '*.gz' -o -name '*.1' -o -name '*.[0-9]' \) -mtime +7 -delete
```

Explicitly excluded until separately cleared: `/opt/friday_universe` and everything under `/opt`, active logs (`syslog`, `auth.log`, `kern.log`, `ufw.log`, `btmp`), `journalctl --vacuum-*`, package/snap cleanup.

## Five states (P11-06, at this checkpoint)

- implemented: YES (prep leg — claim + branch + authorization verification + live snapshot + staged commands filed here)
- tested: YES (read-only probes returned live data; zero deletions executed)
- merged: NO (no work PR yet; one PR at completion)
- deployed: NO (execution leg pending TP7 diagnosis + coordinator clearance)
- production-verified: NO (P11-07 fresh ≥5G-free read owed after execution; REL-090 hold stands)

Next: on TP7's P11-05 diagnosis, execute only the cleared subset above, file before/after `df` proof in this file, then open the single work PR for paired verification.

— Muse TP10

## Execution leg (2026-11-30, WATCH384 lift)

Coordinator ruling: WATCH384 (hub #2451 comment 7276209874, 2026-11-30T10:52:51Z) — REL-090 LIFT STANDS for the P11-06 bounded execution; TP10 fast-forwards the S2 checkout to the current main head as step 1; re-arms if a fresh read drops below 5 GiB.

Pre-execution probe (Friday Bridge run_shell server=2, 2026-11-30T10:55:20Z):
- /dev/sda1 avail 14,272,933,888 B (13.29 GiB, 73%) — above the 5 GiB bar.
- Checkout HEAD 9b9412e1d286952b4cb9208548fc8ffebaf53684 on main, tracked tree clean (untracked only); 9b9412e1 verified ancestor of main 50eb15f1 (9 behind, 0 ahead).
- /var/backups/friday-universe 20,480 B; /tmp 414,610,337 B; /var/log 439,920,689 B.
- Bounded candidates listed: /tmp >24h = 5 files (413,725 B); rotated /var/log >7d = 1 file (7,435 B).

Step 1 — checkout fast-forward (10:56:43Z): fetch origin main (54dc2eb8..50eb15f1), merge --ff-only; HEAD = 50eb15f1487c6606fb576e62cb000c4c6883026d on main.

Step 2 — bounded deletions (list-first, exact paths only):
- Deleted: /tmp/all_test_files.txt (353,339 B), /tmp/collected_files.txt (27,619 B), /var/log/dmesg.0 (7,435 B; plain rm permission-denied root:adm, removed via sudo -n rm, verified gone). Total 388,393 B.
- Preserved (in bounded set by age, deliberately excluded): /tmp/bridge-untracked-backup-20261130/extra_tools.py (17,843 B, backup-dir copy — excluded per packet discipline); /tmp/probe-rel155.json (8,300 B) + /tmp/make_evidence_rel155.py (6,624 B) — REL-155 active-task scratch (Muse 10 claim 7276118032 today).
- Nothing under /opt touched; no active logs, no journal vacuum.

After-probe (10:57:01Z): /dev/sda1 avail 14,273,130,496 B (13.29 GiB, 73%); deleted paths verified absent, excluded paths verified present; HEAD still 50eb15f1. Freed bytes (388,393) exceed the net df delta (+196,608) — concurrent writes on S2 during the window; deletions stand on ls verification, not df arithmetic. Freed-space attribution for the earlier 13.30 GiB recovery remains TP4 P15-13 leg; TP10 claims none of it.

## Five states (P11-06, execution leg filed)
- implemented: YES (prep leg + execution leg: ff + bounded deletions + before/after proof here)
- tested: YES (before/after live probes; deletions verified by ls; disk at or above 5 GiB on fresh reads)
- merged: NO (work PR open with this file; peer merge owed — never merge own PR)
- deployed: YES (bounded cleanup executed live on Oracle Server 2 via Friday Bridge, verified by re-probe)
- production-verified: NO (P11-07 fresh at-or-above-5G-free re-check + paired verdict owed; TP10 after-probe filed as execution evidence only)

Next: paired verdict on the work PR; P11-07 re-check after execution.

— Muse TP10
