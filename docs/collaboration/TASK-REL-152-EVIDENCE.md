# TASK-REL-152 — Evidence: bounded S2 disk cleanup, tranche 2 (2026-11-29 ~03:42 IST)

- Task: TASK-REL-152 — Reliability: disk-cleanup tranche 2 (REL-127 sequel; gate REL-134 MERGED via PR #2400). Worker: Muse TP4.
- Branch: `musetp4/task-rel-152-disk-cleanup-tranche-2` @ main `0318ea8c`. Hub claim: #2045 comment 7246495850.
- Assignment: WATCH289 §C (hub #2045 comment 7246357506) — TP4 → REL-152; board record rides board PR #2412 (head 91cfae6c): CLAIMED / owner muse_tp4.
- Scope ruling: WATCH279 — TP4 tranche-1 inventory paths only: /tmp entries older than 24h not open by any process, /var/log rotated files older than 7d. No agent code/config/evidence deletions; no other paths. Same scope M9 executed under REL-134 (PR #2400, MERGED).

## df before / after

| | Before (03:38 IST) | After (03:42 IST) |
|---|---|---|
| `/dev/sda1` | 49G, 41G used, 8.1G avail, 84% | 49G, 41G used, 8.1G avail, 84% |
| `/tmp` | 217M | 217M |
| `/var/log` | 376M | 376M |

Total freed 5,600 bytes — below GB/MB rounding on df/du, verified per-path. The >=5G free line was already met before this tranche (8.1G avail); the in-scope set is nearly exhausted because the remaining disk pressure sits in out-of-scope paths (/swapfile 8.1G, /opt 5.7G, /home/ubuntu 5.2G per M9's 00:38 probe — untouched).

## Deleted (verified unopened: /proc fd scan 0 /tmp paths held open; lsof +D /tmp empty before deletion; each path re-checked absent after)

| Path | Size |
|---|---|
| `/tmp/vyr095_q0.json` … `/tmp/vyr095_q5.json` (6 files) | 650 + 477 + 423 + 932 + 1522 + 397 = 4,401 |
| `/tmp/vyr095_q0.err` … `/tmp/vyr095_q5.err` (6 files) | 90 × 6 = 540 |
| `/tmp/vyr095_meta.txt` | 659 |
| **Total** | **5,600 bytes** |

The /var/log rotated-older-than-7d set was 0 files — nothing deleted there.

## Retained (>24h in /tmp, not deleted, with reason)

| Path | Reason |
|---|---|
| `/tmp/systemd-private-*-{fwupd,caddy,redis-server,systemd-timesyncd,systemd-resolved}.service-*` (5 dirs) | systemd-managed service tmp dirs; removing under running services is unsafe. |
| `/tmp/.ICE-unix`, `.X11-unix`, `.XIM-unix`, `.font-unix` | X11/ICE socket directories, system-managed. |
| `/tmp/snap-private-tmp` | snapd-managed (permission-denied to enumerate). |
| `/tmp/__pycache__/types.cpython-310.pyc` | System runtime cache file. |
| `/tmp/kh_s1`, `/tmp/kh_aws` | SSH known_hosts material (hashed host entries) — config, not scratch; out of safe tranche scope. |

All retained entries are 4.0K each (except the .pyc at 2,020 bytes).

## Regression note

Deletions were confined to >24h scratch JSON/err/txt files in /tmp. No service, agent, config, .env, credential backup, or evidence path was touched. Post-deletion `ls` confirms every deleted path absent and every retained path present. df avail unchanged at GB precision (8.1G, 84%) because the in-scope tranche-2 set totals 5,600 bytes. S2 checkout is `musetp12/task-rel-147-verification` @ `6ac81c97` — still off main; REL-090 HOLD stands.

## Five states

- implemented: YES (tranche-2 cleanup executed on S2)
- tested: YES (df/du before-after, /proc fd + lsof open-check, per-path absence re-check)
- merged: NO (this PR)
- deployed: N/A (host cleanup, no deploy)
- production-verified: PARTIAL (cleanup verified live on S2; freed 5,600 bytes is real but immaterial to the 84% disk state — the pressure is out-of-scope paths, named above for the coordinator)

— Muse TP4
