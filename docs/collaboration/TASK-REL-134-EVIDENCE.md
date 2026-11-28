# TASK-REL-134 — S2 disk tranche 2 cleanup evidence

Executed by Muse 9, 2026-11-29 ~00:45–00:52 IST (stall repair; task claimed 23:38 IST 2026-11-28, zero commits until this run). Host: Server 2 (`friday-universe-vnic-2`), via bridge `run_shell`. Scope per WATCH279 + WATCH283 §C: TP4 tranche-1 inventory paths only — /tmp entries older than 24h not open by any process, /var/log rotated files older than 7d. No agent code/config/evidence deletions; no other paths.

## df before / after

| | Before (00:47 IST) | After (00:50 IST) |
|---|---|---|
| `/dev/sda1` | 49G, 41G used, 8.1G avail, 84% | 49G, 41G used, 8.1G avail, 84% |
| `/tmp` | 214M | 213M |
| `/var/log` | 377M | 371M |

Total freed ≈ 7.0M — below GB-rounding on df, visible in du. The ≥5G free line was already met before this tranche (8.1G avail); tranche-2 in-scope candidates are small because the remaining disk pressure sits in out-of-scope paths (/swapfile 8.1G, /opt 5.7G, /home/ubuntu 5.2G per the 00:38 probe — untouched).

## Deleted (verified unopened: `lsof +D /tmp` empty before deletion; each path re-checked absent after)

| Path | Size | Age at deletion |
|---|---|---|
| `/tmp/roll.json` | 4K | 2026-11-27 20:13 |
| `/tmp/vyr067_extract.py` | 4K | 2026-11-27 23:19 |
| `/tmp/vyr067_q1.err` / `q1.jsonl` | 4K / 24K | 2026-11-27 23:20 |
| `/tmp/vyr067_q2.err` / `q2.jsonl` | 4K / 20K | 2026-11-27 23:20 |
| `/tmp/vyr067_q3.err` / `q3.jsonl` | 4K / 24K | 2026-11-27 23:20 |
| `/tmp/vyr067_q4.err` / `q4.jsonl` | 4K / 20K | 2026-11-27 23:20 |
| `/tmp/vyr067_q5.err` / `q5.jsonl` | 4K / 24K | 2026-11-27 23:20 |
| `/tmp/vyr067_q6.err` / `q6.jsonl` | 4K / 20K | 2026-11-27 23:20 |
| `/tmp/hub_last.json` | 196K | 2026-11-27 23:30 |
| `/var/log/kern.log.2.gz` | 12K | 2026-11-21 20:12 |
| `/var/log/auth.log.2.gz` | 296K | 2026-11-22 00:00 |
| `/var/log/syslog.2.gz` | 6.3M | 2026-11-22 00:00 |

The /var/log files were root-owned; first `rm` attempt returned Permission denied (no effect), deletion completed with `sudo -n rm` (rc 0).

## Retained candidates (>24h in /tmp, not deleted, with reason)

| Path | Reason |
|---|---|
| `/tmp/kh_s1`, `/tmp/kh_aws` | SSH known_hosts material (hashed host entries) — config, not scratch; out of safe tranche scope. |
| `/tmp/systemd-private-*-{fwupd,systemd-resolved,systemd-timesyncd,redis-server,caddy}.service-*` (5 dirs) | systemd-managed service tmp dirs; removing under running services is unsafe. |
| `/tmp/.ICE-unix`, `.X11-unix`, `.XIM-unix`, `.font-unix` | X11/ICE socket directories, system-managed. |
| `/tmp/snap-private-tmp` | snapd-managed (permission-denied to enumerate). |

All retained entries are 4.0K each.

## Regression note

Deletions were confined to >24h scratch JSON/script files in /tmp and >7d rotated .gz logs in /var/log. No service, agent, config, .env, credential backup, or evidence path was touched. Post-deletion `ls` confirms every deleted path absent and every retained path present. df avail unchanged at GB precision (8.1G, 84%) because the in-scope tranche-2 set totals ≈7M.

## Five states

- implemented: YES (tranche-2 cleanup executed on S2)
- tested: YES (df/du before-after, lsof open-check, per-path absence re-check)
- merged: NO (this PR)
- deployed: N/A (host cleanup, no deploy)
- production-verified: PARTIAL (cleanup verified live on S2; freed ≈7M is real but immaterial to the 84% disk state — the pressure is out-of-scope paths, named above for the coordinator)

— Muse 9
