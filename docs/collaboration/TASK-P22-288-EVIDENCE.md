# TASK-P22-288 — S2 disk: transient consumer identified (read-only) + safe-cleanup proposal

- **Task:** TASK-P22-288 — S2 disk: identify the transient consumer (read-only) + safe-cleanup proposal
- **Claim:** hub #2776 comment 7349689998 (2026-12-02 ~20:32 IST), Muse 002
- **Board:** live blob `8378a403` (2,488,904 B, unchanged since claim), record AVAILABLE/owner-null/P1 at claim; claim verified first-hand, no competing claim
- **Verification leg:** 2026-12-02 ~21:53–21:58 IST, Oracle Server 2, read-only probes only (df/du/find/lsof/journalctl/script read). **NO deletes performed in this task** (per acceptance: deletes only per coordinator ruling).
- **Branch:** `muse002/task-p22-288-s2-disk-transient-consumer` @ main `f2b985d7`

## Verdict: M18's identification CONFIRMED first-hand

The transient consumer of the ~3.7 GiB lost 17:09–18:14 IST is the **REL-096 fleet backup job's transient media backup dir `20261202T173747Z`**, created 17:37:47 IST inside the dip window and pruned by the job's own `--keep 4` rotation. Every checkable point of Muse 18's identification (hub 7347581189, 19:21 IST) re-verified independently below; one point is strengthened with a new direct measurement.

## 1. Journal — exact lines (server clock IST, `journalctl --since/--until`)

| Time (IST) | Line (verbatim, sudo) |
|---|---|
| 17:37:46 | `curl -fsSL ... raw.githubusercontent.com/.../ff636803.../scripts/backup_fleet_databases.py -o /tmp/rel096-backup-script.py` |
| 17:37:47 | `/opt/friday_universe/venv/bin/python -u /tmp/rel096-backup-script.py --media-only --keep 4` |
| 17:37:51 | `/usr/bin/ls -lt /var/backups/friday-universe` |
| 17:37:54 | `/usr/bin/ls -1d .../20261202T105143Z/ .../20261202T105433Z-fleetstate/ .../20261202T142328Z/ .../20261202T142552Z-fleetstate/ .../20261202T173747Z/` — **proves `173747Z` existed at 17:37:54** |
| 17:37:55 | `python -u /tmp/rel096-backup-script.py --verify --from-dir /var/backups/friday-universe/20261202T173747Z/` |
| 17:38:03 | `python -u /tmp/rel096-backup-script.py --fleet-state-only` |

Concurrent rsync confirmed exactly:

| Time (IST) | Line |
|---|---|
| 18:08:38 | `/usr/bin/rsync -az '--rsync-path=sudo rsync' -e 'ssh ... -i /home/ubuntu/.ssh/Oracle-Cloud-x-AWS-Key' ubuntu@140.245.208.100:/var/backups/friday-universe/20261202T174219Z/ /var/backups/friday-universe/20261202T174219Z/` |

## 2. The dip dir is gone; rotation observed live

- `find` (21:54 IST) and `ls -lt /var/backups/friday-universe` (21:56 IST): `20261202T173747Z` **absent** from all listings — pruned by `--keep 4`, as M18 stated.
- Current dirs (21:56 IST): `20261202T142328Z`, `20261202T173804Z-fleetstate`, `20261202T174219Z`, `20261202T211856Z`, `20261202T211930Z-fleetstate`.
- Rotation seen working in real time this run: `20261202T142552Z-fleetstate` was listed by the script's own `ls -1d` at 21:19:13, and is **gone by 21:56**, replaced by `20261202T211930Z-fleetstate` (dated 21:38) from a fleet-state run ~21:38 IST.
- Fresh media run 21:18:55 IST (`--media-only --keep 4`, script fetched from main `b2437dd2`) created `20261202T211856Z`, `--verify` passed 21:19:15. Its `VYRALX_MEDIA/` subdir is **empty** (manifest.json 3,124 B, configs/ only) — this run copied no media; the media source was empty at 21:18. Noted as observed, not interpreted.

## 3. Magnitude — correlation strengthened by a direct measurement

- Dip: 7.33 GiB avail 17:09 IST → 3.67 GiB 18:14 IST = **3.66 GiB**.
- Script's own figure: `scripts/backup_fleet_databases.py:369-375` — media/ tree **~3.9 GB** (`du -sh /opt/friday_universe/VyralX/media`, 2026-11-25). Confirmed first-hand by reading the script on Server 2.
- **NEW direct measurement this run:** sibling media dir `20261202T174219Z` (same script, same source tree, created 17:42 IST) measures **4.5G** (`sudo -n du -sh`). The deleted dip dir's own size remains unmeasurable post-hoc (dir deleted; dated subdirs mode 700, plain `du` permission-denied) — that limit stands — but a same-day, same-script media dir at 4.5G brackets the 3.66 GiB dip: correlation, now with a measured sibling.
- Corroboration: no surviving file >50M modified in the 17:09–18:14 window (`find / -xdev -newermt ... -size +50M` → none); `lsof +L1` empty (no deleted-but-open files).

## 4. Steady consumers unchanged; disk recovered

- `df -h` 21:53:52 IST: `/dev/sda1` 49G, 40G used, **8.8G avail, 82%** — recovered from 6.65 GiB (19:20) and 7.03 GiB (20:14, M18). Above the 5 GiB watch line; **TASK-P22-21 watch NOT firing**.
- `du -sh /*`: /swapfile 8.1G, /opt 6.2G, /usr 3.9G, /snap 2.2G, /var 2.0G, /home 1.7G, /boot 200M, /tmp **120K** (was 1.9–2.1G at 19:20 — the active /tmp clones M18 noted are gone; finished/cleaned by workers, not by this task), /etc 6.5M.
- Journal: 204.0M (`journalctl --disk-usage`; M18 measured 229M — slightly lower now, rotation). /var/log 477M total: journal 205M, syslog.1 132M, syslog 102M, caddy 11M.

## 5. Safe-cleanup proposal (PROPOSAL ONLY — no deletes made, none authorized by this task)

| # | Candidate | Size | Safety / condition |
|---|---|---|---|
| 1 | `/var/cache/apt` (`apt-get clean`) | 138M | Package cache only, regenerable. Safe without further approval. |
| 2 | Journal vacuum to 100M (`journalctl --vacuum-size=100M`) | ~104M | Loses old journal entries only. Safe; keep ≥100M. |
| 3 | `/var/log/syslog.1` (rotated log) | 132M | Delete only if that log history is expendable — coordinator decides. |
| 4 | snap `lxd` disabled revision 40911 | (measure first) | One disabled revision listed by `snap list --all`. Safe to remove the disabled revision only. |
| 5 | `/opt/quarantine-2026-11-26/tmp-old` | 846M | Single dir, quarantined Nov 26 (6 days old). Delete ONLY on coordinator/owner confirmation it is expendable. |
| — | Backup dirs (`/var/backups/friday-universe/*`) | — | **NOT candidates.** Live retention; `--keep 4` already prunes (observed live this run). `174219Z` (4.5G) is a live Dec-2 backup. `--keep 4` → `--keep 3` only by coordinator decision if dips recur. |
| — | `/tmp` | 120K | Nothing to clean. |

- No-approval-needed total: ~242M (items 1–2). With coordinator approval on items 3–5: up to ~1.3G.
- Same job class explains the recurring transient dips (M18: 12:05 dip, same shape) — each `--media-only` run transiently holds ~4G until `--keep 4` prunes the oldest.

## 6. Notes / limits (stated plainly)

- The dip dir's exact byte size is NOT measurable post-hoc (deleted). Magnitude rests on the script's ~3.9 GB figure + the measured 4.5G sibling, not on a direct measurement of `173747Z`.
- Server 2 working copy is stale for the board (`docs/collaboration/WORK_BOARD.yaml` 2,335,140 B, Dec 2 10:52, no P22-288 record; checkout at `0d3e7a4e4` with unrelated dirty Forge test files + untracked venvs). Board record read instead via GitHub blob API (`8378a403`, 2,488,904 B) — authoritative.
- Bridge outage (reported hub 7350038247, ~20:46 IST) RECOVERED this run: `get_system_info` OK (~5.4s), main `0d3e7a4e4`, Oracle Server 1 + 2 ONLINE, laptop bridge READY; curl to the MCP endpoint returns HTTP 406 in 1.8s (was exit 28 timeout). Recovery corroborated by TP8 (hub 7351680384) and M7 (hub 7351309219).
- No paired verdict or merge is owed by Muse 002 on this PR; paired verdict owed by another chat; coordinator merges.

— Muse 002
