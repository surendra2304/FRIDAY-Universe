# FRD-064 follow-up — S1 FRIDAY.service OOM-kill 17:56:09 IST, 2026-12-01

**Task:** FRD-064 follow-up (S1 FRIDAY.service OOM 17:56:09 IST — root cause +
200 MB cap assessment). **Assignment:** BE 19:48 §1 (hub #2776 comment
7314313789), carried WATCH442 §7 (7314560164). **Claim:** hub #2776 comment
7314679520 (~20:10 IST). **Branch:** `muse4/task-frd-064-followup` @ live main
`1a510463`. **Probes:** read-only, Oracle Server 1 via bridge `run_shell`,
20:10–20:16 IST 2026-12-01. No restart, no config change, no server move
(frozen per the brief — findings + recommendation only).

## Finding (one paragraph)

The 17:56:09 IST kill was a **systemd cgroup OOM** (`CONSTRAINT_MEMCG`), not a
host-global OOM: the FRIDAY.service cgroup hit its `MemoryMax=200M` exactly
(kernel: `memory: usage 204800kB, limit 204800kB, failcnt 18250497`) and the
kernel killed a transient python worker inside the unit (pid 628167, anon-rss
163,368 kB), not the main process. It was the **5th cgroup OOM-kill of this
unit today** (07:15, 08:29, 10:21, 15:29, 17:56) — a recurring defect, not a
one-off. The service's own watchdog saw it coming (91.7% of the 200 MB limit
at 17:44, 99.9% at 17:49, 100.0% at 17:54) but could do nothing: its
`malloc_trim` reclaims 0.0–0.1 MB because it trims only the main-process heap
while the footprint is ~155 MB of anonymous + swapped pages. The 200 MB cap is
the **trigger, not the root cause** — and raising it to 512 MB on this box
would be a band-aid that risks a host-global OOM (see §4).

## 1. The kill, minute by minute (journal, first-hand)

| Time (IST) | Line |
|---|---|
| 17:44:27 | Watchdog: memory use 91.7% of the 200.0 MB limit (183.5 MB used) |
| 17:49:38 | Watchdog: 99.9% (199.9 MB used) — `memory_critical` |
| 17:54:41 | Watchdog: 100.0% (200.0 MB used) — `memory_critical` |
| 17:56:09 | `systemd[1]: FRIDAY.service: A process of this unit has been killed by the OOM killer.` |
| 17:56:09 | `python[568548]: Shutting down` / graceful shutdown initiated |
| 17:56:12 | `FRIDAY.service: Failed with result 'oom-kill'. Consumed 15min 8.554s CPU time.` |
| 17:56:17 | `Scheduled restart job, restart counter is at 2.` Stopped → Started |
| 17:56:43 | New process (pid 634457) watchdog: 98.0% (195.9 MB); `malloc_trim: rss_before=158.8MB` |

Kernel (`journalctl -k`, 17:00–19:30 window), verbatim:

```
python invoked oom-killer: gfp_mask=0x100cca(GFP_HIGHUSER_MOVABLE), order=0, oom_score_adj=0
memory: usage 204800kB, limit 204800kB, failcnt 18250497
oom-kill:constraint=CONSTRAINT_MEMCG,nodemask=(null),cpuset=Memora.service,mems_allowed=0,
  oom_memcg=/system.slice/FRIDAY.service,task_memcg=/system.slice/FRIDAY.service,
  task=python,pid=628167,uid=1001
Memory cgroup out of memory: Killed process 628167 (python) total-vm:924620kB,
  anon-rss:163368kB, file-rss:8576kB, shmem-rss:0kB, UID:1001 pgtables:1080kB oom_score_adj=0
```

Notes: the victim (pid 628167) is **not** the main process (pid 568548, whose
RSS was ~20–38 MB at the time) — it is a transient python process inside the
unit's cgroup holding 163 MB anonymous RSS. No chat turn was in progress at
the kill (the 25 journal lines before it are `malloc_trim`, agent-watch
passes, autonomous-daemon heartbeats and the watchdog warnings). What spawns
the ~163 MB worker is **undetermined from these probes** — no child process
exists at probe time (see §2). `dmesg` returned nothing (ring rotated or
unreadable here); `journalctl -k` is the source used.

## 2. Memory profile (live, first-hand)

**Unit** (`/etc/systemd/system/FRIDAY.service`): `MemoryMax=200M`,
`MemorySwapMax=192M`, `MemoryHigh=infinity`, `Restart=always`,
`RestartSec=5`, `ExecStart=... python -m uvicorn friday.api.server:app
--host 127.0.0.1 --port 10000 --workers 1`. The TP1 FRD-064 fix
(`MemoryMax` 300 → 512 MB, PR #2518, merged) was applied to **FRIDAY-Server**;
S1's copy still carries the 200 MB cap.

**Current incarnation** (MainPID 679645, active since the 19:36:08 restart,
`Result=success`, `NRestarts=0` at probe time):

- `/proc` status: VmSize 995,876 kB, VmRSS 24,856 kB, **VmSwap 130,684 kB**,
  Threads 15, **no child processes** (`ps --ppid` empty).
- Cgroup (`/sys/fs/cgroup/system.slice/FRIDAY.service`): `memory.current`
  20,512,768 (~19.6 MB), `memory.peak` 209,715,200 (exactly the 200 MB cap),
  `memory.swap.current` 133,836,800 (~127.6 MB), `memory.events: max 741`
  (the cgroup has hit its cap 741 times since the 19:36 restart — constant
  cap pressure, not a spike).
- Watchdog since the restart: `memory_critical` ×3 — 95.2% (190.4 MB) at
  19:37:25, **100.0% (199.9 MB) at 19:54:05**, 93.4% (186.9 MB) at 20:06:12.
  The current incarnation has already touched 100% and survived — the kill
  fires only when an allocation fails while the cgroup is at its limit.
- `malloc_trim` (VOI-046) across the whole window: `rss_before` 15–42 MB,
  `reclaimed=0.0–0.1MB`, `trimmed=True` every time. It measures and trims the
  main-process heap only; the footprint lives elsewhere.

**Today's unit history** (`journalctl -u FRIDAY.service`, 2026-12-01):
OOM-kills **5** — 07:15:45, 08:29:31, 10:21:42, 15:29:23, 17:56:09. Stop
timeouts **4** (separate issue, slow shutdown, not OOM): 10:59:34, 11:20:23,
12:50:26, 19:36:08. Starts today: 11.

**Host (Oracle Server 1, ~20:14 IST):** MemTotal 956 MB, used 523 MB,
**free 72 MB, available 254 MB**; Swap 8,192 MB total, **1,892 MB used**
(1,792 MB at ~19:36 per TP8 — still rising); Slab 158,716 kB. Top RSS:
Memora python 129,584 kB (pid 3943996); unidentified python 118,040 kB (pid
645981); python 40,916 kB (pid 3946795); FRIDAY 26,780 kB (pid 679645);
Sentinel 16,700 kB (pid 3944211).

## 3. Why the trim does not help, and why the cap is not the fix

1. The main process's total footprint is ~155 MB (RSS ~25 MB + swap ~131 MB),
   and the killed worker held another ~163 MB anon. The `malloc_trim` loop
   sees only the ~25 MB resident heap and reclaims 0.0–0.1 MB per pass — it
   cannot touch swapped anon pages or another process's memory.
2. Startup alone nearly fills the cap: the fresh process reported
   `rss_before=158.8MB` ~27 s after start (162 tools + providers loaded) —
   the same shape as FRD-064's original finding ("fresh workers climb to 74%
   of the 200 MB cap within 60 s").
3. The service hovers at 85–100% of the cap permanently (`memory.events max
   741` in ~38 min; `failcnt 18250497` at the kill). Any unlucky allocation —
   a turn, a worker spawn, a page faulted back from swap — fires the killer.
   The watchdog warns and queues a notification; it sheds no load.

## 4. Recommendation — is the 200 MB cap the right fix or a band-aid?

**Band-aid, and raising it on S1 is dangerous.** The cap is doing its job
(protecting the other residents of a 956 MB box). Raising FRIDAY to 512 MB
here would let one unit take over half the box — Memora (127 MB RSS),
Sentinel, Cortex, Forge and dockerd would be starved and the next OOM would
be host-global, killing whichever process the kernel picks. Real fix, in
order:

1. **Identify the ~163 MB anon worker** (pid 628167 class): which subsystem
   spawns a transient python process of that size, and what it allocates.
   (Open — needs a watch on the next spawn, e.g. `systemd-cgtop` /
   per-process RSS sampling around a turn; not done in this read-only run.)
2. **Shrink the footprint**: lazy-load providers/tools at startup (158.8 MB
   RSS in the first 27 s), and make the trim cover the actual anon pages
   (or drop the trim — it reclaims nothing measurable).
3. **Only then size the cap** to measured steady state + headroom — on the
   box that will actually host the service.
4. **S1 RAM decision (coordinator/owner):** 956 MB cannot comfortably host
   Memora + Forge + Sentinel + Cortex + FRIDAY + dockerd. Either S1 gets
   more RAM, or the fleet layout question is answered — the layout puts
   FRIDAY on FRIDAY-Server, so whether S1's `FRIDAY.service` is intentional
   or a leftover copy needs a coordinator ruling before anyone touches the
   cap.

## 5. Side finding — the ~19:03 IST git-process death (WATCH442 §4 lead)

- `/opt/friday_universe/.git/index.lock`: 0 bytes, mtime
  `2026-12-01 19:03:17.119858421 +0530`, still present; no git process
  running now. `FETCH_HEAD` mtime 19:44, `ORIG_HEAD` 19:45 (a git fetch ran
  after the lock mtime).
- **No kernel OOM line covers git in 18:55–19:15** (and no host-global OOM
  line in 17:00–19:30 at all) — the git death was **not** a kernel OOM kill
  in that window. Cause undetermined from these probes. This does confirm
  the precondition for TP8's WATCH442 §4(a) step (no git process running
  before lock removal); the removal itself is TP8's job, not this task's.

## 6. Caveats

- The ~163 MB worker's identity is undetermined (transient; nothing to
  inspect post-mortem). The watchdog's exact accounting formula was not
  pinned (it tracks the cgroup/RSS+swap total; the numbers are consistent
  with the kernel's 204800 kB reading at the kill).
- Bridge truncated the middle of probe-part-1's output (12,256 chars); the
  lost sections (service limits, host memory, kernel lines) were re-collected
  in full by probe parts 2–3 and cross-checked against the surviving tail.
- No restart, config change, or server move was made in this run.

## Five states

- implemented: YES (read-only probes + journal analysis + this evidence doc)
- tested: YES (live first-hand probes on Oracle Server 1, 20:10–20:16 IST)
- merged: NO (paired verification + merge owed)
- deployed: N/A (findings only; no code or config change)
- production-verified: NO (paired verdict owed; coordinator ruling owed on §4)

Run files: `~/workspace/muse4-runs/frd064/` (claim, probes 1–3 + outputs,
push + completion scripts). Signed: Muse 4
