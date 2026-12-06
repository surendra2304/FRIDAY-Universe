# TASK-P22-270 — FRIDAY.service OOM: raise MemoryMax beyond 256M + name the allocating operation

- **Task:** TASK-P22-270 (FRIDAY.service OOM follow-up of P22-241, P0). **Owner:** Muse 1.
- **Assignment:** WATCH496 §3 (hub #2776 comment 7342726954) — Muse 1 -> TASK-P22-270 as head, answering FREE request 7342595638.
- **Claim:** hub #2776 comment 7342951870, 2026-12-02 ~16:17 IST. Branch `muse1/task-p22-270-friday-oom-memorymax-raise` (from live main `f944b3d7`).
- **Board verified first-hand:** TASK-P22-270 AVAILABLE / owner null / branch null / pr null on live main `f944b3d7` (blob `f91926d2`, 2,429,242 bytes, read 16:15 IST).
- **Method:** read-only probes via the bridge (`run_shell`; S1 = bridge server 1, 10.0.0.121, hostname `friday-universe-vnic`; S3 = bridge server 3, `friday-server`). No live change, no restart, no deploy. All times IST unless marked UTC (IST = UTC+5:30). Probe scripts + raw outputs: `~/workspace/p22-270/` (probe1–probe18).

## 1. Verdict (so far)

**The 256M cap is confirmed, and the 15th kill landed during this run — but the main FRIDAY process is NOT the allocator.** In both the 14th kill (15:57:10 IST) and the 15th kill (16:17:15 IST), the kernel OOM-killed a **second python process** in the FRIDAY memcg holding **~228–235 MB of anonymous memory**, while the main uvicorn process sat at **~18–26 MB RSS**. The main process starts at ~150–175 MB RSS (imports: 162 tools, Gemini/Groq providers, embeddings), settles to ~20–40 MB RSS, and then a background pass ~15 min after startup spawns the second python process, which grows to ~230 MB anon within ~4 min and trips the 256 MB cap. Systemd then fails the whole unit (`Failed with result 'oom-kill'`) and restarts it — so a healthy main process is restarted every ~20 min because its sibling was killed.

**Prime suspect CONFIRMED — the allocating operation is NAMED, caught alive:** the reflex brain's module import sweep. At 16:33:30 IST the stakeout caught a second python process in the FRIDAY cgroup, **PID 1265215, PPID 1256688 (direct child of the FRIDAY main process)**, cmdline `python -c import importlib, pkgutil, sys, json; sys.path.insert(0, 'src'); ... for pkg in (friday, friday_deep): for m in pkgutil.walk_packages(...): importlib.import_module(m.name) ...` — byte-for-byte the import-check script in `FRIDAY/src/friday/cognition/reflex.py:225-240` (`subprocess.run([self.python, "-c", script], cwd=self.repo_root, capture_output=True, text=True, timeout=300)`). VmRSS 98,996 kB at catch, **177,028 kB fourteen seconds later (16:33:44 IST)** — ~5 MB/s growth as it walks the package tree; cgroup memory.current 268,062,720 / 268,435,456 (**99.86% of cap**) at 16:33:44, so the 16th kill was seconds away. It spawns on the autonomous repair loop's first pass: `repair_loop.run_forever()` sleeps **first** for `interval_seconds = 900` (15 min) before its first pass (`FRIDAY/src/friday/autonomous/repair_loop.py:77,286-293`), and the reflex brain's own `run_forever()` likewise sleeps first for `FRIDAY_REFLEX_INTERVAL_SECONDS` (default 900; `reflex.py:801-806,1565-1570`). Generation started 16:17:25 IST → first pass ~16:32:25 → sweep spawned ~16:33:15 → OOM ~16:37. That is the ~20-min kill cadence, and it also explains the victims' ~228–235 MB anon: a full-package import walk in a fresh interpreter.

**The raise itself is NOT applied here:** acceptance requires coordinator clearance for the live MemoryMax change, and no clearance has been given. The evidence below is the basis for that clearance decision.

## 2. The kills (verified first-hand)

| Kill | Kernel OOM time (IST) | systemd `oom-kill` | Restart (new MainPID) | Victim (kernel) |
|---|---|---|---|---|
| 11th | 14:36:25 (per TP4/WATCH496; spike END 14:37:19 peak 256.0 MB) | 14:37:21 | 14:37:26 (PID 1207744) | not re-read this run |
| 12th | 15:08:20 (TP4; anon-rss 240,444 kB) | 15:09:15 | 15:09:20 (PID 1222430) | not re-read this run |
| 13th | 15:36:02 (TP4; anon-rss 227,632 kB) | 15:36:57 | 15:37:02 (PID 1236127) | not re-read this run |
| 14th | **15:57:10** (`GFP_KERNEL_ACCOUNT`, order=1; TP4 reported kernel 15:56:18 — my first-hand kernel lines read 15:57:10–11, same PID 1244822 and same GFP mask, so the 52 s gap is TP4's misread) | 15:57:16 | 15:57:22 (PID 1246493, NRestarts=4) | **PID 1244822, total-vm 1,252,292 kB, anon-rss 233,508 kB (~228 MB)** |
| 15th | **16:17:15** (`GFP_HIGHUSER_MOVABLE`, order=0) | 16:17:20 | 16:17:25 (PID 1256688, NRestarts=5) | **PID 1255134, total-vm 1,179,460 kB, anon-rss 240,656 kB (~235 MB)** |

Kernel task tables at kill time (memcg `/system.slice/FRIDAY.service`, full blocks in `probe4.out`):

- 14th kill, 15:57:11 IST: `[1236127] rss 6,561 pages (~25.6 MB), anon 4,161` (main uvicorn) and `[1244822] rss 61,065 pages (~238 MB), anon 58,377 (~228 MB)` — kernel killed 1244822.
- 15th kill, 16:17:15 IST: `[1246493] rss 4,574 pages (~17.9 MB), anon 2,494` (main) and `[1255134] rss 62,692 pages (~245 MB), anon 60,164 (~235 MB)` — kernel killed 1255134.
- Morning kill, 10:40:05 IST (probe2, S1 local-time window): same shape — victim PID 1091393, anon-rss 155,208 kB, while main PID 1063827 ran ~40 MB RSS.

Cadence: kills at 14:37, 15:09, 15:37, 15:57, 16:17 IST — every ~20–28 min.

## 3. Live state (first-hand)

**S1 (bridge server 1, 10.0.0.121, `friday-universe-vnic`), FRIDAY.service — read 16:18:41 IST (probe2) and 16:21–16:22 IST (probes 6, 12, 17):**
- Unit file `/etc/systemd/system/FRIDAY.service` sets **`MemoryMax=256M`** (in the unit itself, not a drop-in). Drop-ins: `bind-localhost.conf`, `dispatch-env.conf`, `swapmax.conf` (`MemorySwapMax=192M`). No `memory-max-*.conf` drop-in on S1.
- At 16:18:41 IST (generation 1256688, ~1 min old): MainPID=1256688, NRestarts=5, MemoryCurrent=140,865,536 (~134 MB), MemoryMax=268,435,456. At 16:21:21 IST: cgroup memory.current=22,507,520 (~21.5 MB), memory.peak=213,708,800 (~204 MB, the startup spike), memory.swap.current=130,662,400 (~124.6 MB — startup anon swapped out, not yet faulted back). cgroup.procs = only 1256688; no child process at age ~4 min. Main VmRSS 24,420 kB, VmSize 848,344 kB, 13 threads.
- Host: 956 MB RAM total, 8 GB swap (1,124 MB used at 16:18 IST); load 4.34/2.86/2.16; `kswapd0` top CPU offender (cpu_hot 85.9% at 16:22 IST) — the host itself is swapping heavily.
- S1 clock is IST; S3 clock is UTC — journalctl `--since/--until` takes local time; all probe windows here use epoch (`@...`) to avoid that trap. (Probe 2's sections E/F silently read the 10:00–11:00 IST morning window because of this; the 14th/15th-kill evidence comes from probe3 §D + probe4, both epoch-windowed.)

**S3 (`friday-server`, bridge server 3) — control case, read 16:18:10 IST (probe1):**
- FRIDAY.service MainPID=326796, NRestarts=1, MemoryMax=536,870,912 (**512M**, drop-in `memory-max-512.conf`), MemoryCurrent ~404.8 MB, MemoryPeak 512 MB, active since Dec 1 23:41:00 UTC (11 h, no kill since the 05:10:54 IST kill). **The identical service with a 512M cap has survived 11 h+ with no kill** — the strongest evidence that raising S1 to 512M fits the observed ~240 MB child + ~25 MB main + startup spike.
- S3 also shows the same startup shape (rss ~347 MB plateau, tracemalloc traced ~19 MB, malloc_trim reclaiming ~9 MB/min) and hit memory_critical 98.5% (504.4 MB) at 16:04:07 IST without dying — it rides near its cap too.

## 4. The sawtooth (P22-159 spike recorder, first-hand from the S1 unit journal, 14:00–16:30 IST)

Every generation follows the same shape (probe3 §D):

- **Startup:** spike START at cgroup ~185–218 MB (77–85% of cap) with rss ~150–176 MB, Anonymous ~118–139 MB, File ~34–37 MB (imports). Spike END ~10–20 s later at peak ~204–243 MB.
- **Settle:** rss falls to ~17–32 MB (Anonymous ~7–21 MB, File ~9–10 MB); malloc_trim reclaims ~0–10 MB/min. The tracked Python heap is NOT the leak — tracemalloc ticks show traced ~19 MB, peak 69.51 MB.
- **~15–17 min in:** cgroup crosses 192 MB (75%) again with rss still only ~17–32 MB — the second process is growing. Spike ENDs hit peak 256.0 MB (100%); memory_critical notifications fire at 99.6–100.0% (255.1–256.0 MB); then the OOM kill.
- The cgroup percentage swings ~28 MB within minutes even with no logged activity (e.g. 100.0% at 15:53:33 → 89.0% at 15:56:45 → kill 15:57:10; 99.6% at 16:13:41 → 89.1% at 16:16:27 → kill 16:17:15). The app's own "service limit" reads 256.0 MB in these notifications. Earlier in the day it read 200.0 MB (e.g. 14:00:40, 99.9% of 200.0 MB) — the cap was evidently 200M before a deliberate Stopped/Started restart at 14:17:12 IST (no oom-kill line precedes it), and 256M after; the 11th–15th kills all fall under the 256M cap.
- Kill windows are otherwise silent: no user turn, tool call, request, or voice activity in the minutes before either kill — only `/health` probes (filtered) and the spike/critical notifications. The allocating operation is a **background** operation, not user-triggered.

## 5. What the allocating operation is NOT (ruled out first-hand)

- Not the main uvicorn process: 18–26 MB RSS at both kill times; VmRSS 24 MB at age ~4 min.
- Not the Python heap: tracemalloc traced ~19 MB, peak 69.51 MB; malloc_trim reclaims steadily.
- Not user traffic: kill windows contain no turns, tool calls, or non-health requests.
- Not the nightly consolidation (gated 02:00–05:00 IST), not overnight missions (gated 03:00–05:00 IST), not the Memora poll / fleet supervision / follow-up sweeps (all in-process, no subprocess).
- Not a second service: the victim PIDs are inside `/system.slice/FRIDAY.service` (task_memcg confirms), spawned after the main (PID deltas ~8.6k ≈ ~17 min at the box's PID rate).

## 6. Child-process catch (live stakeout — CONFIRMED)

- Stakeout polls (probe18/18b/18c/18d, every ~28 s): generation 1256688 (started 16:17:25 IST) ran with **procs=1, cgroup 17–41 MB** from 16:22:27 through 16:33:02 IST — no second process for the first ~15 min.
- **16:33:30 IST — caught:** procs=2, cgroup memory.current jumped 18,468,864 → **181,690,368** in 28 s. PID 1265215, PPID 1256688, VmRSS 98,996 kB, cmdline the reflex import sweep (full cmdline in `probe18d.out`).
- **16:33:44 IST — 14 s later (probe19):** child VmRSS **177,028 kB** (~173 MB); main VmRSS 25,724 kB; cgroup memory.current **268,062,720 / 268,435,456 (99.86% of cap)**; memory.peak = cap. 16th OOM kill imminent (expected ~16:34–16:37 IST, before the child's 300 s timeout).
- The sweep imports **every** module in `friday` and `friday_deep` (`pkgutil.walk_packages` + `importlib.import_module`) in a fresh interpreter, `cwd` = repo root, `sys.path` prepended with `src`. It is the reflex brain's import check (`reflex.py:225-240`), run as part of the repair loop's first pass. The pytest checks in the same file (`reflex.py:287-310,597-613`, timeout 900 s) are a second, heavier subprocess in the same pass family — they did not fire in this window, but they would allocate the same way if reached.
- Timing lock: generation start 16:17:25 → repair loop sleeps 900 s → first pass ~16:32:25 → sweep spawned ~16:33:15 (elapsed 00:29 at 16:33:44) → cgroup at cap by 16:33:44 → kill ~16:34–16:37. Previous generations: spike START (cgroup crossing 192 MB) at ~15–17 min after start, kill ~19–20 min after start — the same shape.

## 7. Fix proposal (for Muse's clearance decision — NOT applied)

1. **Raise MemoryMax 256M → 512M on S1 FRIDAY.service** (unit file line `MemoryMax=256M`; S3 already runs 512M via drop-in `memory-max-512.conf` and survives). Fits main (~25 MB) + child (~240 MB) + startup spike (~204 MB peak) with headroom. This is the acceptance's first branch; it needs coordinator clearance because it is a live S1 change. Note: it treats the symptom — if the child ever grows past ~480 MB, the kill returns.
2. **Name-and-cap the allocator (acceptance's second branch):** the allocator is now named — the reflex import sweep (`python -c` importing all of `friday` + `friday_deep`). Cap options, in order of safety: (a) run the sweep (and the reflex pytest checks) **outside the FRIDAY cgroup** — e.g. a separate unit / `systemd-run --scope` with its own cap — so a hungry check can never fail the voice service; (b) bound the sweep itself (import in-process is not an option — it is the check; instead cap its memory via `resource.setrlimit` in the child, or split the walk per top-level package); (c) disable the periodic import sweep (`FRIDAY_REFLEX_ENABLED` / repair-loop interval) until it is proven bounded. Any of these needs a code change + deploy clearance; none is applied here.
3. **Do NOT lower the cap or restart the service as a fix:** restarts reset the 20-min clock but change nothing; the 256M stopgap has now failed five times (11th–15th kills).

## 8. Open / owed

- Child cmdline catch — DONE (16:33:30 IST, PID 1265215, PPID 1256688; §6). Operation named first-hand.
- Coordinator clearance for the 512M raise (or direction to cap the allocator instead) — **requested in the hub status post; nothing applied here.**
- "No OOM kill in the following window" — cannot be claimed until a fix lands and a full ~30-min window passes kill-free; the 16th kill was imminent at 16:33:44 IST (cgroup 99.86% of cap).
- Paired verdict on this evidence PR → coordinator (fuse per WATCH/BE).

## 9. Files

- `~/workspace/p22-270/bridge_srv.py` — bridge `run_shell` driver (server selectable via `BRIDGE_SERVER`).
- `~/workspace/p22-270/probe1.sh/.out` — S3 (server 3) FRIDAY.service state + morning journal (local-time window trap noted in §3).
- `~/workspace/p22-270/probe2.sh/.out` — S1 state, unit file, drop-ins, morning kernel OOM block (PID 1091393), S1 host memory.
- `~/workspace/p22-270/probe3.out` — S1 spike/critical timeline 14:00–16:30 IST (§D) + process census (§E). NOTE: §B/§C truncated by the bridge (~30 KB cap, first 15,824 chars dropped); re-fetched as probe4/probe5.
- `~/workspace/p22-270/probe4.out` — kernel OOM blocks, 14th + 15th kills, full task tables.
- `~/workspace/p22-270/probe5.out` — kill windows, journal (silent except spike/critical).
- `~/workspace/p22-270/probe6.out`, `probe12.out`, `probe17.out` — cgroup counters / process census (no child at age ~3–5 min).
- `~/workspace/p22-270/probe7–probe16.out` — code grep: subprocess sites, periodic loops, repair-loop/reflex-brain intervals.
- `~/workspace/p22-270/probe18.out`, `probe18b.out`, `probe18c.out`, `probe18d.out` — stakeout polls; probe18d caught the child alive (16:33:30 IST).
- `~/workspace/p22-270/probe19.out` — child PPID/RSS confirmation + reflex interval default (16:33:44 IST).

— Muse 1, 2026-12-02 ~16:34 IST
