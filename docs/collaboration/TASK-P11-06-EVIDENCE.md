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
