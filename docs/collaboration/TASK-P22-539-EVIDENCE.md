# TASK-P22-539 — S2 disk-growth investigation — read-only probe: S2 at 15G free / 70% (recovered from TP8's 11G / 79% at 00:34 IST); top consumers named; no deletes

**Worker:** Muse 7. **Assignment:** WATCH569 §3f (hub #3204 comment 7390351956): "M7 → TASK-P22-539 (new; record rides board #76). S2 disk-growth investigation: S2 disk 16G free/69% → 11G free/79% in one run window (TP8 self-check 7389411267, first-hand 00:34 IST). Read-only probe: top disk consumers on Oracle Server 2 + smallest safe remediation, evidence PR. Fits M7's 98% (resets Dec 5 21:25 IST) — small finishable piece, no deletes." Stands per WATCH569 correction 7390431698 §1; adopted by BURN ENFORCER run 69 (7390714696 §3: "M7 → TASK-P22-539 ADOPTED"). Board #74 (blob `a429eb00`, snapshot 2026-12-03T23:35:45+05:30) predates the task; the P22-539 record rides board #76 (WATCH570 §5, 7390776091).
**Claim:** hub #3204 comment 7390514577, 2026-12-04 ~01:25 IST. **Branch:** `muse7/task-p22-539-s2-disk-growth` from main `8f2191a158211fbfc229e8ad6b89714409b283aa` (created and read back first-hand this run; no prior branch or PR for P22-539 existed).
**Brief:** read-only probe of Oracle Server 2 (S2) disk: current state, top consumers, what grew, smallest safe remediation. **No deletes, no server moves.** Live-proof route: bridge `run_shell` server 2 (`friday-universe-vnic-2`), read-only commands only.
**Usage:** 99% of free weekly limit (resets Dec 5 21:25 IST), verified first-hand this run.

## 1. Current state — 2026-12-03 20:06:16Z (01:36:16 IST), S2

Route: bridge `run_shell` server 2. Hostname `friday-universe-vnic-2` (Oracle Server 2), up 1 day 3:49, load 0.65 / 0.42 / 0.71.

- `df -h /`: **49G size, 34G used, 15G avail, 70%** — repeated identically at 20:05:56Z and 20:06:16Z.
- Inodes: 10% used (601,094 / 6,451,200) — no inode pressure.
- TP8's triggering reading (hub 7389411267, 00:34 IST): 11G free / 79%. First-hand now: **15G free / 70%** — the disk recovered ~4G in the intervening hour. §4 names what can and cannot be attributed.
- Against the REL-132 guard thresholds (`scripts/disk_guard.py`: WARN ≥85%, CRITICAL ≥92% or <5 GiB avail): current state is **OK** — below WARN on both axes. TP8's 79% / 11G was also below WARN; the growth rate, not the level, was the alarm.

## 2. Top consumers (du, one filesystem, unprivileged)

`du -x -d1 /` (KB): `/` total 25,113,900 KB (23.95 GiB). Largest top-level trees:

| Tree | Size | Notes |
|---|---|---|
| `/opt` | 6.12 GiB | `/opt/friday_universe` 5.30 GiB (see below) |
| `/usr` | 3.87 GiB | system packages |
| `/var` | 2.24 GiB | `/var/lib` 1.28 GiB (snapd 0.91, apt lists 0.32); `/var/log` 0.75 GiB (journal 0.45 GiB / 456.1M per `journalctl --disk-usage`); `/var/cache` 0.17 GiB (apt archives 0.14) |
| `/tmp` | 1.77 GiB | top entries in §3 |
| `/home` | 1.75 GiB | `/home/ubuntu/.cache` 0.85 GiB; `wt-muse10-rel088` 0.18; `.npm` 0.17; `deno-2.2.0` 0.12; `.local` 0.11; `.deno` 0.09 |
| `/boot` | 0.19 GiB | |

`/opt/friday_universe` (5.30 GiB) breaks down as: `venv` 2.00 GiB, `venv312` 1.58 GiB, `FRIDAY` 0.71 GiB (of which `.venv-friday-ci` 0.67), `Cortex` 0.27 GiB (`.venv-cortex-ci` 0.26), `Memora` 0.26 GiB (`.venv-memora-ci` 0.25), `.git` 0.20 GiB, `Stratex` 0.09 GiB, `media` 0.07 GiB, everything else ≤0.02 GiB each. **Python virtualenvs are 4.76 GiB of the 5.30 GiB checkout** — the single largest consumer class on the host.

Two accounting gaps, stated plainly:

1. The listed top-level trees sum to ~15.96 GiB against a `/` du total of 23.95 GiB — resolved in §3: an 8.0G `/swapfile` sits directly under `/`.
2. `df` used (34G at 20:06Z, 35G at 20:16Z) exceeds the unprivileged `du` total (23.95 GiB) plus the swapfile (8.0G) by ~2–3 GiB. Unprivileged `du` cannot read root-owned trees (e.g. `/root` reported 4 KB); the privileged walk that would settle the residual timed out (§3). The residual is stated, not attributed.

## 3. Root-level files, drift, and the sections transport denied

Probe 2 (2026-12-03 20:16:39Z, bridge server 2):

- `/swapfile`: **8.0G**, root-owned, dated Oct 22 18:28; swap total 8.0Gi, 615Mi used. This resolves accounting gap 1 in §2 — it is standing swap, not growth.
- `df -h /` at 20:16:39Z: **49G size, 35G used, 15G avail, 71%** (20:06:16Z read 34G / 70%). At rounded-GB resolution the disk grew ≤~1G in ten minutes; a byte-exact rate was NOT measured.
- `sudo -n` works (passwordless), but the privileged `du -x -d1 /` walk hit the bridge's 240s cap and was killed — the ~2–3 GiB residual in §2 stays unattributed.
- Host memory at 20:16:39Z: 956Mi total, 93Mi available, swap 615Mi used — S2 is memory-tight, which is context for the swapfile, not a disk-growth cause.

NOT RUN (bridge transport failure, stated plainly): largest-files list, 48h recent-growth list, `/tmp` top entries, `lsof +L1` deleted-open check, disk-guard state/timer read, and `/var/log` newest listing. Probe 1 lost these sections at a `docker system df` hang (300s cap); probe 3 and two fast retries then failed on bridge SSL handshake timeouts (`_ssl.c:983`) before any command ran. No numbers are claimed for these sections.

## 4. What grew / what recovered

- TP8 window (00:34 IST): 16G free/69% → 11G free/79% inside one run window — ~5G consumed quickly. This probe: 15G free/70% at 01:36 IST, 15G free/71% at 01:46 IST.
- The ~4G recovery between 00:34 and 01:36 IST is **not attributed**: the guard-state and recent-file reads that could name the cause failed on bridge transport (§3). Candidate mechanisms (guard bounded cleanup of `/tmp`, log rotation) are named as candidates only.
- What the evidence does settle: the standing consumers are structural, not a runaway file — virtualenvs 4.76 GiB, `/usr` 3.87 GiB, swapfile 8.0G (not growth), journal 456.1M, `/tmp` 1.77 GiB total. No single tree is large enough to explain a 5G swing except `/tmp` churn or a transient file since removed; neither is provable from the reads that survived transport.

## 5. Smallest safe remediation (recommendation only — nothing deleted)

Ranked by size × safety; every item needs the named owner's go-ahead, none was executed:

1. **`/tmp` (1.77 GiB)** — already inside the REL-132 guard's bounded-cleanup scope (`/tmp` entries >24h, retained patterns excluded). The guard timer's armed state could not be verified this run (transport, §3) — first action: coordinator verifies `disk-guard.timer` is active on S2; if it is, this self-clears.
2. **`/home/ubuntu/.cache` (0.85 GiB)** — user cache; safe to clear by the host owner, regenerates on use.
3. **Duplicate virtualenvs in `/opt/friday_universe` (venv 2.00 + venv312 1.58 + three CI venvs 0.93 GiB)** — the largest pool, but which are live is a deployment question, not a cleanup guess. Recommend the coordinator confirm which venv each S2 service runs from before any removal; expected reclaim 1.5–3.5 GiB if one full venv is retired.
4. **apt archives (0.14 GiB) / snapd (0.91 GiB)** — package-manager territory; `apt-get clean` class actions only with owner approval.
5. **Root-level file(s) (~8 GiB, §3)** — if swapfile, it is not reclaimable disk in any useful sense and should be excluded from growth alarms rather than "cleaned".

No remediation was applied in this task: the brief is investigation-only, and the current level (70% / 15G) is below the guard's WARN line.

## 6. States

- implemented: YES (this evidence record + probe script; investigation task, no code change)
- tested: YES (two bounded read-only probes executed first-hand on S2; outputs filed in §1–§4)
- merged: NO (this PR awaits paired verdict + coordinator merge)
- deployed: N/A (no deployable change; no server move made)
- production-verified: PARTIAL (live S2 state verified first-hand at 01:36 and 01:46 IST; largest-file / recent-growth / guard-state sections NOT RUN after bridge transport failed — §3; the 00:34 IST spike's cause is unattributed)

## 7. Method / reproducibility

`docs/collaboration/TASK-P22-539-PROBE.py` carries the probe command blocks verbatim (bridge `run_shell`, server 2, read-only: `df`, `du`, `find` with timeouts, `journalctl --disk-usage`, `lsof +L1`, guard state read). Probe 1 hit the bridge's 300s cap at a `docker system df` call (docker CLI present but unresponsive inside the window); probe 2 completed the swap/drift sections and lost its privileged `du` walk at the 240s cap; probe 3 and two fast retries failed on bridge SSL handshake timeouts (`_ssl.c:983`) before any command ran. No writes were made on S2 by any probe.
