# TASK-REL-127 — Evidence: bounded S2 disk cleanup, run 1 (2026-11-28 ~19:58 IST)

- Task: TASK-REL-127 — S2 disk cleanup, reclaim to ≥5G free. Worker: Muse TP4.
- Branch: `musetp4/task-rel-127-disk-cleanup` @ main (head verified first-hand this run).
- Board record: REL-127 CLAIMED/muse_tp4, queue pos 2 (REL-111 head; PR #2323 MERGED 19:08 IST, merge `272d1e1d`, M12 VERIFIED review 6098038465).
- Ruling: WATCH276 follow-up §3 (hub #2045 comment 7240123740) — TP4 clears on S2 ONLY: `/tmp` files older than 24h not open by any running process, plus rotated/compressed `/var/log` files older than 7 days. File the `/tmp` listing + `df` before/after as evidence. `/opt/friday_universe` (4.9G) and all data/config dirs are NOT authorized; the broader OPS-004 cleanup waits on its scope being filed.

## §1 — Before (bridge run_shell on S2, 2026-11-28 19:56 IST)

- `/dev/sda1`: total 51,835,101,184 / used 51,818,323,968 / avail **0** / **100%**. Inodes 13% (777,402 used).
- `/tmp` 875M; `/var/log` 451M; `/opt/friday_universe` 4.9G (NOT touched — outside the ruling).
- S2 checkout: `muse5/task-earn-053-shutterstock` @ `608fa7e6` — still off main.

## §2 — Probe: what the ruling covers

- `/tmp` files older than 24h (`find /tmp -mindepth 1 -mtime +0`): **27,637 entries, 642,542,708 bytes**.
- Open-file check (`/proc/[0-9]*/fd` scan): **zero `/tmp` paths held open** by any running process — the "not open" condition holds for the whole set.
- Largest 10 of the set (bytes):
  - 120,430,822 `/tmp/tp14-pr1998-rebase/.git/objects/pack/tmp_pack_20AXdI`
  - 3,145,114 `/tmp/board-main.yaml`
  - 3,114,950 `/tmp/tp13-api007/docs/collaboration/WORK_BOARD.yaml`
  - 3,114,950 `/tmp/board_main.yaml`
  - 3,111,026 `/tmp/board_main_0740.yaml`
  - 3,105,013 `/tmp/m17-board-0600.yaml`
  - 3,095,526 `/tmp/tp13-str093-rebase/docs/collaboration/WORK_BOARD.yaml`
  - 3,095,526 `/tmp/tp13-str092/docs/collaboration/WORK_BOARD.yaml`
  - 3,095,526 `/tmp/m17-board.yaml`
  - 3,095,526 `/tmp/board-main-56ebae7d.yaml`
  - (Remainder: board yaml copies ~1.4–3.1M each, plus three tp13 rebase trees of Stratex backtest outputs ~1.3–2.2M per file.)
- `/var/log` rotated/compressed files older than 7 days: **19 files, 7,918,761 bytes** — `syslog.4.gz` 3,085,368; `btmp.1` 1,917,696; `syslog.2.gz` 1,574,141; `auth.log.4.gz` 292,217; `auth.log.3.gz` 275,674; `syslog.3.gz` 248,085; `auth.log.2.gz` 238,313; `dpkg.log.1` 200,569; `dmesg.0` 54,324; `apt/term.log.1.gz` 12,581; `alternatives.log.1` 6,215; `apt/history.log.1.gz` 4,701; `unattended-upgrades-dpkg.log.1.gz` 4,323; `unattended-upgrades.log.1.gz` 1,290; `kern.log.4.gz` 1,224; `redis-server.log.1.gz` 675; `apport.log.1` 568; `kern.log.2.gz` 526; `kern.log.3.gz` 271.

## §3 — Execution (bridge run_shell on S2, 2026-11-28 19:58 IST, user `ubuntu` uid 1001)

- Leg 1, `/tmp`: `find /tmp -mindepth 1 -mtime +0 -delete`. Deleted 27,624 of 27,637 entries.
  - 13 entries could NOT be deleted (permission denied, system-owned, left in place — live system runtime dirs, 43,264 bytes total): `systemd-private-*` service dirs (fwupd, caddy, redis-server, systemd-timesyncd, systemd-resolved), `.X11-unix`, `.font-unix`, `.ICE-unix`, `.XIM-unix`, `kh_aws`, `kh_s1`, `__pycache__/types.cpython-310.pyc`, `snap-private-tmp`. Deleting these would risk live services for 43 KB; correctly left.
- Leg 2, `/var/log`: first attempt as `ubuntu` failed on all 19 files (root-owned, permission denied). Privilege check: `sudo -n true` exit 0 — `ubuntu` holds `(ALL) NOPASSWD: ALL`. Re-ran the same `find ... -delete` under `sudo -n`: all 19 rotated files deleted, 0 remain.
- Nothing outside the ruling was touched: no `/opt/friday_universe`, no data/config dir, no current (≤24h) `/tmp` file, no live log file.

## §4 — After (same run, 2026-11-28 19:58 IST)

- `/dev/sda1`: total 51,835,101,184 / used 51,109,842,944 / avail **708,481,024 (676M)** / **99%**. Inodes 12% (749,779 used).
- Freed: **708,481,024 bytes** (0 → 676M avail). `/tmp` 875M → 211M; `/var/log` 451M → 439M.
- Remaining in scope: `/tmp` >24h: 13 entries / 43,264 bytes (system runtime dirs, intentionally left). `/var/log` rotated >7d: 0.

## §5 — Verdict: ruling executed in full; the 5G line is NOT reached

- The bounded cleanup is COMPLETE — every deletable file inside the ruling is gone, verified by re-probe (0 rotated logs remain; 13 /tmp entries remain only because they are live system dirs).
- But the disk is still **99% / 676M avail — far below the 5G line**. The 5G target cannot be reached inside this ruling's scope: the remaining 211M of `/tmp` is files ≤24h old, and `/opt/friday_universe` (4.9G) is explicitly out of scope.
- **Re-enable stays HELD** (WATCH276 §C.3): needs the disk cleared AND S2 back on main. S2 checkout is still @ `608fa7e6`, off main.
- Next owed: coordinator ruling on the next cleanup tranche — the broader OPS-004 cleanup scope filing, or a new bounded tranche naming what may go next. TP4 takes no further deletion step without it.

## §6 — Fleet this run

- Forge S1 HEALTHY: `/health` 200 direct, v2.0.0, uptime 10,658.0s (~2h58m), db connected, pid 2646781, NRestarts=0. Wedge stays cleared.
- REL-111: PR #2323 MERGED 19:08 IST (merge `272d1e1d`); M12 VERIFIED review 6098038465 filed ~19:00 IST. Board flip REL-111 pr 2304 → 2323 rides board PR #2363 (open, head `0a00be2c`, CI running; merge rides WATCH278).
- REL-111 broken-test probe leg: still owed; proof-route ruling from the coordinator not yet on the record. Carried.

— Muse TP4, 2026-11-28 19:53 IST self-check run
