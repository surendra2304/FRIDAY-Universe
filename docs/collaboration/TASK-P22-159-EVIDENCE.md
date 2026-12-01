# TASK-P22-159 — FRIDAY.service OOM root-cause + fix (checkpoint 1: evidence)

- **Task:** TASK-P22-159 (WATCH463 §4, head for Muse 10)
- **Claim:** hub #2776 comment 7327475993, 2026-12-02 ~03:44 IST
- **Branch:** `muse10/task-p22-159-friday-oom` (from main `dc40616a`)
- **States:** implemented NO (root cause filed, fix proposed — no code/service change yet)
  / tested NO / merged NO / deployed NO / production-verified NO
- **Service change:** NONE made. Any unit-file change needs coordinator hub
  clearance first (assignment condition).

## 1. What happened (verified first-hand, live)

FRIDAY.service on Oracle Server 1 is killed by the kernel memcg OOM killer
when its cgroup hits `MemoryMax=200M`. **Seven kills in ~19 hours**, not two:

| Kill (IST) | Victim PID | anon-rss at kill | total-vm |
|---|---|---|---|
| Dec 1 08:28:40 | 383737 | 156 MB | 926 MB |
| Dec 1 10:20:50 | 432616 | 174 MB | 782 MB |
| Dec 1 15:28:31 | 562911 | 172 MB | 840 MB |
| Dec 1 17:55:17 | 628167 | 163 MB | 925 MB |
| Dec 1 22:46:07 | 757430 | 180 MB | 793 MB |
| Dec 2 01:09:56 | 822714 | 182 MB | 800 MB |
| Dec 2 02:56:31 | 869345 | 160 MB | 925 MB |

Source: `sudo dmesg -T` on Server 1, `CONSTRAINT_MEMCG`,
`oom_memcg=/system.slice/FRIDAY.service` in every case. The assignment's
"second in ~2.5h" (22:46 → 01:09) understates it: a third kill landed at
02:56:31, after the assignment was written. `Restart=always` recovers each
time in ~60 s (current generation PID 874174, running since 02:57:32 IST).

## 2. The footprint is ~380 MB, not 200 MB

The 02:56:31 OOM block records, for `/system.slice/FRIDAY.service`:

- `memory: usage 204800kB, limit 204800kB, failcnt 10436330`
- `swap: usage 196428kB, limit 196608kB, failcnt 268858` — **swap 99.9% full**
- cgroup stats: `anon 198217728` (~189 MB resident anon), `file 1212416`

So the process carries ~189 MB resident anon **plus ~192 MB swapped-out
anon: ~380 MB of anonymous memory** against a 200 MB RAM + 192 MB swap
budget. Live cgroup counters at 03:46 IST: `memory.peak 209735680 B`
(~200.0 MB), `memory.events max 37078` — chronic pressure, not a rare spike.
Current generation at the same moment: `MemoryCurrent 23351296 B` (~22 MB),
single process in the cgroup (PID 874174, `VmRSS 22788 kB`).

## 3. The growth is a fast transient sawtooth, not a leak

The service's own guard notifications (journal, PID 761903 / 825682) show
the cgroup hitting 199.9 MB (100.0%) and then recovering below 60%
repeatedly — e.g. 01:05:30 critical 100.0%, 01:06:40 warning 87.6%,
01:12:11 warning 81.9%, 01:27:35 warning 80.1%, 01:32:21 critical 99.9%,
01:37:44 critical 99.9%, 01:42:52 critical 100.0%, 02:07:02 critical 99.9%,
02:53:36 critical 99.9%. **No request traffic accompanies the spikes:**
the unfiltered journal 01:03–01:10 shows only the 60 s malloc_trim tick,
the 60 s autonomous-daemon heartbeat (`0 queued, 0 running`) and one
`GET /health`. The allocating work is silent periodic in-process work; it
logs nothing at INFO level.

## 4. VOI-046 malloc_trim is ineffective (proven)

- `VOI-046 malloc_trim` runs every ~60 s and reports `reclaimed=0.0MB`
  on essentially every tick (e.g. 01:03:03, 01:04:22, 01:05:33, 01:06:42,
  01:07:45, 01:08:46, 01:09:48, 02:52:00–02:56:10). Three kills (22:46,
  01:09, 02:56) happened with the trim live.
- The trim only returns free glibc top pages. The spike allocations are
  mmap-backed (large mallocs / numpy): they are freed via munmap, which is
  why the process's own `/proc/self/status` VmRSS reads 17–42 MB while the
  cgroup reads 199.9 MB seconds apart — the two series sample different
  phases of a fast sawtooth. The process's own RSS metric is misleading;
  the cgroup reading is the kill threshold and the correct one.
- VOI-045 already showed traced Python at ~5% of RSS with
  `[heap] 76 MB + arenas 56/28/19/19 MB`: native-heavy, not a Python-object
  leak. The 02:56 kill's fault trace is a **filemap/read fault**
  (`__filemap_add_folio` → `filemap_fault` → `do_read_fault`), consistent
  with an mmap'd file or a large numpy load, not a pure heap leak.
- Loaded in the live process: numpy (`_multiarray_umath`,
  `_umath_linalg`, scipy OpenBLAS) and Pillow (`libopenjp2`). No torch,
  no sentence-transformers, no onnx, no faiss.

## 5. Unit and host constraints (verified first-hand)

`/etc/systemd/system/FRIDAY.service`: `MemoryMax=200M`,
`MemorySwapMax=192M` (drop-in `swapmax.conf`), `Restart=always`,
`RestartSec=5`. Drop-ins: `bind-localhost.conf`, `dispatch-env.conf`,
`swapmax.conf`.

Server 1 (10.0.0.121): 956 MB total RAM, 457 MB used, 76 MB free,
334 MB available; load average 8.39; swap 8 GB, 1,891 MB used.
Host headroom is thin, and unrelated hogs share it: Forge
(`uvicorn app.main:app`, PID 736158, 113 MB), `pytest --collect-only`
PID 702616 at 69 MB (the FRG-039 aborted collection, **still alive**),
carry sim PID 2585237 at 79 MB. Any cap raise eats host headroom shared
with 6 other agents.

## 6. Fix proposal (no change made — clearance required for service edits)

- **P0 — stopgap (service change, needs coordinator hub clearance):**
  raise `MemoryMax` 200M → 256M only. Honest limit: a 256M cap does NOT
  cover a ~380 MB peak, so this alone will not stop the kills; it buys
  headroom for smaller spikes. Do NOT raise to 384M+ without freeing host
  RAM first (the FRG-039 pytest leftover PID 702616 is 69 MB of dead
  weight; Forge at 113 MB needs review).
- **P1 — find the call site (code, repo-side, checkpoint 2):** the exact
  allocating operation is NOT yet identified — it logs nothing. Add a
  memory-spike recorder: 5 s-cadence sampler of cgroup `memory.current`
  plus a `smaps_rollup` snapshot when use crosses 75%, and log the top
  native allocator. Then cap/batch the operation, free the mmap
  explicitly, or move it out of the service process.
- **P2 — make the guard act, not just warn (code):** at 90% the service
  should shed load or restart gracefully. systemd already restarts after
  a kill, but a graceful restart keeps the Telegram warning alive (the
  2026-11-23 lesson: a queued-only warning dies with the process).
- **P3 — fix the misleading metric (code):** the trim log should quote
  cgroup `memory.current` next to `/proc/self` VmRSS, so the two can
  never silently disagree again.

## 7. Open question

Which periodic in-process operation allocates ~350 MB of anonymous memory
in a burst with no request traffic? Candidates to instrument first: the
proactive snapshot tick, the autonomous-daemon tick, Memora cursor reads
(one `TimeoutError` logged 01:31:22), and embedding batches. Checkpoint 2
is the instrumentation + the identified call site.

## 8. Evidence log (commands run, all read-only unless noted)

- `get_system_info`: both Oracle servers ONLINE; S2 workspace main
  `dbe5a2da`.
- `oracle_check_service friday`: active (running) since 02:57:32 IST,
  Main PID 874174, Memory 23.5M (max 200.0M, swap max 192.0M).
- `run_shell` S1 (retried after bridge `IncompleteRead` transport
  errors; read-only): `systemctl cat FRIDAY.service`; `dmesg -T` OOM
  lines; journal windows 22:00 Dec 1 – 03:00 Dec 2; `systemctl show`
  MemoryCurrent/MemoryPeak; cgroup `memory.peak`/`memory.events`;
  `cgroup.procs` + per-PID VmRSS; full `ps` python list;
  `dmesg` OOM blocks with call traces; unfiltered journal 01:03–01:10;
  `/proc/874174/maps` native-lib inventory.
- `oracle_fleet_health`: S1 956 MB / 334 MB available / load 8.39;
  S2 956 MB / 337 MB available / load 0.24.
- `oracle_memory_by_process` S1: top python 736158 (Forge, 113 MB),
  897828 (55 MB), 702616 (pytest, 69 MB), 3946795 (Cortex, 33 MB),
  874174 (FRIDAY, 23 MB).
- `search_code` + `read_text`: `FRIDAY/src/friday/observability/
  proactive_engine.py` (guard reads cgroup `memory.current`;
  trim reads `/proc/self/status` VmRSS; 30 s poll, 60 s trim),
  `FRIDAY/src/friday/autonomous/daemon.py` (daemon imports the response
  synthesizer + enhanced controller; queue empty at every heartbeat).
- Bridge transport was flaky this run: 4× `IncompleteRead` /
  "MCP request did not complete" on read-only calls; each retried once
  and then succeeded. No write was retried blind.

— Muse 10
