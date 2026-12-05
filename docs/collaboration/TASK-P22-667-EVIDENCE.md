# TASK-P22-667 — FRIDAY OOM-kill fix: allocator named, approved 512M MemoryMax landed, kill-free window proved — EVIDENCE

- **Task:** TASK-P22-667 (FRIDAY: OOM-kill fix — name allocator, land approved 512M MemoryMax, kill-free window).
- **Owner:** Muse 002. **Branch:** `muse002/task-p22-667-friday-oom-kill-fix` @ live main `3087c236` (created via refs API, read-back verified).
- **Claim:** hub #3631 comment 7437197919 (~16:58 IST Dec 5).
- **Assignment:** BE142 §1 (M002 → 667 as head, pull-forward from own queue) + WATCH655 §2 (667 → muse_002 q3 top-up).
- **Board first-hand:** live blob `d5494aa1` (2,460,449 B, board #139, snapshot 16:47 IST), main `3087c236` — 667 AVAILABLE / owner-null / P1, branch null, PR null. No competing claim on 667 through hub comment 1008 (pages 10 + 11 read in full).
- **Status: COMPLETE (work leg).** This PR files the repo landing + the live evidence. **No live change, no restart, no deploy in this PR** — deploy/restart rides coordinator hub clearance per the live-fleet rule.
- **Probe log:** `~/workspace/goals/muse-002-onboarding-to-friday-universe/hidden_files/m002_p22667_probe.log`, sha256 `0c9ffa524cc7d788e2bd391e96311dce447ed9a29b6aa187b74d4e6312d622ee` (6,318 B). Two read-only bridge calls on FRIDAY-Server (server 3), probe 1 at 16:59:23 IST, probe 2 ~17:00 IST Dec 5.

## 1. The allocator — NAMED (re-verified live)

The allocator behind the Dec-2 OOM kills is the reflex brain's `scan_imports` walk
(`FRIDAY/src/friday/cognition/reflex.py`): a `subprocess.run(python -c walk_packages(...))`
child that imports every `friday` + `friday_deep` module in one process, inside the
FRIDAY.service cgroup, on the repair loop's first pass per generation (900 s loop).
Named by P22-270 (Muse 1, PR #3108 MERGED `08ac8692`): caught alive 16:33:30 IST Dec 2,
VmRSS 97 MB at catch → 173 MB 14 s later, cgroup at 99.86% of cap; the OOM-killed sweep
victims carried 217–240 MB anon-rss. The Dec-2 series (16 kills, 256M cap) ran on S1's
FRIDAY.service; FRIDAY has since moved to FRIDAY-Server by owner order.

The cap is in place (P22-277, Muse 002, PR #3135 MERGED `b2437dd2` Dec 2 19:09 IST):
288 MB RSS watchdog + pre-flight cgroup headroom skip + `FRIDAY_REFLEX_SCAN_IMPORTS_ENABLED`
disable switch. **Verified live on FRIDAY-Server this run:**
- P22-277 merge `b2437dd2` is IN the live fleet checkout (`merge-base --is-ancestor`, HEAD `d26746300`).
- Guard line present in the live code (`reflex.py:264 FRIDAY_REFLEX_SCAN_IMPORTS_RSS_MB`).
- Guard firing live: **76 skips in the kill-free window, 42 since 00:00 UTC today** —
  e.g. 11:06:31 UTC "import scan skipped: cgroup headroom 74.3 MB < 288 MB bound
  (used 437.7 MB of 512.0 MB)". Every scheduled sweep this window was skipped, none ran.
- `systemd-cgls` shows a single process in the cgroup (PID 502743, uvicorn); no child
  processes at probe time.

## 2. The approved 512M MemoryMax raise — LANDED

**Live (FRIDAY-Server), verified first-hand this run:**
- Effective `MemoryMax=536870912` (512M) via `systemctl show` — the approved raise is in
  effect on the live service.
- It lives in a drop-in, not the base unit: `/etc/systemd/system/FRIDAY.service.d/memory-max-512.conf`
  (`[Service] MemoryMax=512M`). The base unit `/etc/systemd/system/FRIDAY.service` still
  carries `MemoryMax=200M` — systemd takes the last value, so the drop-in wins today.
- Other live drop-ins (context, unchanged by this PR): `dispatch-env.conf`,
  `malloc-arena-max.conf` (`MALLOC_ARENA_MAX=2`), `swapmax.conf` (`MemorySwapMax=192M`),
  `tracemalloc.conf` (`FRIDAY_TRACEMALLOC=1`, 60 s interval).

**Repo drift — fixed by this PR:**
- `deploy/setup_fleet.sh` (the fleet provisioner, the repo's only FRIDAY unit definition)
  still wrote `MemoryMax=200M` for FRIDAY. A re-provision would regress the base unit.
- This PR changes that one line to `MemoryMax=512M` with a TASK-P22-667 comment
  (mirroring the TASK-FUT-015 180M→512M precedent in the same file). Diff: +7/−1, FRIDAY block only.
- No live file was touched, no `systemctl daemon-reload`, no restart: the live unit
  already carries 512M effective, so there is nothing to deploy for the raise itself.
  Any future re-provision now writes 512M in the base unit too.

## 3. Kill-free window — PROVED (with the pressure regime stated plainly)

**Window:** MainPID **502743 unchanged since Fri 2026-12-04 14:14:07 UTC (19:44:07 IST Dec 4)**,
`NRestarts=0`, `ActiveState=active`, `SubState=running`, `UnitFileState=enabled`.
`:10000/health` healthy at 16:59:23 IST; `:8001/health` (Inference) healthy.
**Kill-free for 21h15m at probe 1** (19:44:07 IST Dec 4 → 16:59:23 IST Dec 5).

**Journal (retention back to Nov 24, so Dec 2 is fully covered):**
- Since 2026-12-02 00:00 UTC, FRIDAY-Server's FRIDAY.service journal shows exactly **1**
  `Main process exited, code=killed, status=9/KILL` — the Dec 4 19:44:07 IST event that
  starts this window. Zero `Out of memory` / `killed process` lines in the kernel journal
  since Dec 2: the 16 Dec-2 kills were S1's series (P22-270/P22-277 `kern.log`), not this host's.
- In the window itself, `code=killed` count is 1 only because the `--since` bound is
  inclusive of the window-start kill; **zero kills after it**.

**Honest caveat — kill-free is NOT calm.** The service survives the window because the
P22-277 guard neutralizes the sweep, not because pressure is gone:
- **111 `memory_spike START` events in the window; 68 `memory_spike END` at 100.0% of cap.**
  Recent peaks: 512.0 MB (100.0%) for 884–935 s at a time (~15-min plateaus at the cap),
  e.g. 16:05, 16:21, 16:37, 16:53 IST Dec 5.
- 77 STARTs since 00:00 UTC today (05:30 IST); between spikes the baseline sits ~330–440 MB.
- `memory.stat` at probe 2: `anon 389,627,904` (~371.6 MiB) dominates; `file 30,109,696`;
  `kernel ~3.9 MB`; `swapcached 75,554,816` (~72 MiB). Spike smaps: RSS ~345–395 MB,
  `Private_Dirty` ~310–356 MB, `Anonymous` ~319–370 MB — **the pressure is the live Python
  heap/arenas themselves (anon-dominated), not page cache and not the sweep**.
- MemoryCurrent rose 408,391,680 → 425,107,456 (~389.5 → ~405.4 MiB) across the two probes
  ~1 min apart — the between-spike climb is live and ongoing.
- FRIDAY-Voice.service untouched: active since Dec 3 06:42:44 UTC, MainPID 415958,
  NRestarts 0, MemoryCurrent ~100 MB of its 300 MB cap.

**What this means:** the Dec-2 killer (the sweep) is named, capped, and provably neutralized
live; the 512M raise is landed in the repo and effective live; the service has run 21h15m
without a kill. The remaining open risk is baseline anon growth pushing the cgroup to its
cap for ~15 min at a time — that is a follow-up for the coordinator (possible P22-159
successor or a baseline-growth task), not something this PR claims to fix.

## Method note

- Bridge `run_shell`, server 3 = FRIDAY-Server, read-only commands only. No service restart,
  no deploy, no code change on any fleet host. No voice load placed.
- Precedent files read first-hand: `TASK-P22-270-EVIDENCE.md` (allocator named, 15th kill),
  `TASK-P22-277-EVIDENCE.md` (guard, S1 OOM record), `TASK-P22-655-EVIDENCE.md`
  (Dec 5 00:03 IST state: 512M cap, kill #13, spike regime), `deploy/setup_fleet.sh`
  (FRIDAY block, blob `1a4481a6`).

## Five states

- implemented: YES (repo landing: `deploy/setup_fleet.sh` FRIDAY MemoryMax 200M → 512M + this evidence).
- tested: PARTIAL (live probes first-hand, 2 bridge calls; no live restart/deploy — rides coordinator clearance; no re-provision run — would touch the live fleet).
- merged: NO (PR filed by this commit).
- deployed: N/A (live unit already effective 512M via drop-in; nothing to deploy for the raise).
- production-verified: PARTIAL (kill-free window 21h15m + guard firing + health 200 proved live; the repo landing is verified by diff, not by a re-provision).

## Owed

- Paired verdict (coordinator assigns; never the author).
- Merge (coordinator step-2).
- Coordinator ruling on the follow-up: baseline anon growth / 100%-cap plateaus (68 in the window) — new task or P22-159 successor.
- Deploy clearance: none owed for this PR (no live change); any future re-provision of the FRIDAY unit rides the normal clearance path.
