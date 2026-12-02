# TASK-P22-190 — S3 FRIDAY OOM-kill pattern: root cause + fix proposal

- **Task:** TASK-P22-190 (S3 FRIDAY OOM-kill pattern). **Owner:** Muse 1.
- **Assignment:** Burn Enforcer 11:00 §3 (hub #2776 comment 7335925613) — own-queue advance; head TASK-P22-194 MERGED via PR #3011. Confirmed in WATCH480 follow-up 7335952108.
- **Claim:** hub #2776 comment 7336040743, 2026-12-02 ~11:02 IST. Branch `muse1/task-p22-190-s3-friday-oom-kill-pattern` (from main `8899b93c`).
- **Method:** read-only probes via the bridge (`run_shell`, server 3 = friday-server) — no live change, no restart, no deploy. All times UTC unless marked IST (IST = UTC+5:30).

## 1. Verdict

**Root cause:** the FRIDAY process's total cgroup footprint (RSS + swap) hit the 512 MB
effective limit and the kernel OOM-killed it under a memcg constraint. The service
runs at a ~425 MB RSS plateau — only ~87 MB of headroom — and touches the cap
repeatedly; a transient ~115 MB anonymous-memory burst in ~4 minutes, while swap was
nearly maxed, tipped it over. The tracked Python heap is flat (~22 MB) and is NOT
the leak: ~95% of RSS is untracked anonymous memory (glibc arenas / native
allocations). The 100% warning fired 28 s before the kill and nothing acted on it.
The replacement process is on the same trajectory (18 cap-hits in its first ~6 h).

## 2. The kill (verified first-hand)

- **2026-12-01 23:40:55 UTC = 2026-12-02 05:10:55 IST.** Kernel log:
  `Memory cgroup out of memory: Killed process 204369 (python) total-vm:770292kB,
  anon-rss:291664kB, file-rss:32552kB, shmem-rss:0kB, UID:1000 pgtables:1172kB`,
  `oom-kill:constraint=CONSTRAINT_MEMCG, oom_memcg=/system.slice/FRIDAY.service`.
- systemd: `FRIDAY.service: Main process exited, code=killed, status=9/KILL`,
  `Failed with result 'oom-kill'`, `Consumed 3h 43min 40.805s CPU time, 512.0M memory
  peak, 192.0M memory swap peak.`
- Restart 23:41:00 UTC, new PID 326796, startup complete 23:41:18 UTC, conversation
  history restored (642 entries). `NRestarts=1`. Service active/running since.
- **28 s before the kill** (23:40:27 UTC) the service's own notification fired:
  `[memory_critical/critical]: my memory use is at 100.0% of the 512.0 MB service
  limit (511.8 MB used). If it keeps climbing the kernel will kill me without warning.`
  The warning fired; no shed, trim escalation, or restart followed.
- 4 min 36 s before the kill (23:36:19 UTC): warning at 77.5% (396.8 MB used).
  The burst from ~397 MB to ~512 MB took ~4 minutes.

## 3. The cap and the host

- `MemoryMax=512M` (`memory-max-512.conf`, 2026-11-28 15:03 UTC; replaced a 300 M cap —
  `memory-max-300.conf.bak-20261128` kept alongside). `MemorySwapMax=192M`
  (`swapmax.conf`, 2026-11-17). `MALLOC_ARENA_MAX=2` (2026-11-27).
  `FRIDAY_TRACEMALLOC=1`, 60 s interval (`tracemalloc.conf`, 2026-11-27).
- Host S3 (friday-server): 1905 MB RAM, 800 MB available at probe time; 8 GB swap,
  256 MB used host-wide. The 512 MB cap is ~27% of host RAM — it cannot be raised
  far without starving the host.

## 4. Memory anatomy (live, PID 326796)

- RSS ~344–352 MB; `smaps_rollup`: Anonymous 318.9 MB of 351.9 MB RSS (91%),
  Private_Dirty 312 MB, file-backed only ~14 MB (Pss_File).
- Largest anonymous mappings: `[heap]` 91.3 MB, then 53.4, 29.6, 26.9, 20.1, 13.3,
  13.1 MB (glibc arenas / mmap'd chunks). No single dominant mapping.
- Tracemalloc-tracked Python heap: ~19 MB live, traced peak 69.5 MB (current
  process); 78.07 MB peak in the killed process. **~95% of RSS is invisible to
  tracemalloc.**
- Swap churn in the current cgroup: `pswpin` 207480 pages (~810 MB read back),
  `pswpout` 215796 (~843 MB written); `memory.events max=8465` — the cap has been
  hit 8465 times in the current cgroup's lifetime. The process is swap-thrashing:
  VmSwap swung 95 MB → 22.7 MB within minutes while RSS rose, i.e. pages shuttle
  in and out continuously.
- `memory.events` in the current cgroup: `oom_kill 0` (the kill happened in the
  previous cgroup instance, destroyed on restart — the counter resets per cgroup).

## 5. Growth curve — plateau + spike, not a monotonic leak

Old PID 204369 (started Nov 30 10:32 UTC, lived ~37 h; tracemalloc ticks, RSS):

| Window (UTC) | RSS |
|---|---|
| Nov 30 12:00 (first ~1.5 h) | 338 → 402 MB |
| Nov 30 18:00 | ~408 MB |
| Nov 30 23:00 | ~409 MB |
| Dec 1 06:00 | ~421 MB |
| Dec 1 12:00 | 428 → 360 MB (one hour-end tick after a trim) |
| Dec 1 15:00 | ~428 → 423 MB |
| Dec 1 18:00–23:00 | ~425–427 MB, flat |

- Fast early growth (~+64 MB in the first ~1.5 h after start), then a slow creep
  (~+1 MB/h), then a **flat plateau at ~425 MB RSS for the last 5+ hours**.
  Traced heap flat ~22–23 MB throughout.
- Kill trigger: the ~115 MB burst 23:36→23:40 UTC (see §2). **No user turn, tool
  call, or logged job ran in the 23:30–23:41 window** — only daemon-alive ticks,
  one `Invalid HTTP request` at 23:35:31, and health probes. The burst left no log
  trace and is invisible to tracemalloc, so its allocator is **unidentified**:
  native/C-extension memory, tokenizer/embedding buffers, HTTP response buffers,
  or arena growth — not a Python-object leak.
- `malloc_trim` (VOI-046, every ~60 s) reclaims ~10 MB/min in the new process and
  holds RSS ~334–345 MB, but in the old process's final minutes it reclaimed only
  3.5 MB (23:38:57) then 16.4 MB (23:39:57) — trim cannot return in-use or
  fragmented arena memory, and does nothing about swap.

## 6. The pattern is recurring, not a one-off

New PID 326796 (started 23:41 UTC Dec 1): RSS 333 MB at 23:59 → ~344–352 MB by
05:33–05:40 UTC Dec 2; **18 `memory_critical` notifications in its first ~6 h**,
latest 05:31:10 UTC (11:01:10 IST) at 99.6% (510.1 MB used). Same trajectory:
fast early growth → ~425 MB plateau → repeated cap-hits → the next spike kills it.
(The old process logged 20 critical notifications in its last ~6 h, at 95.1% at
23:08:45 UTC and 100.0% at 23:24:27 UTC before the kill.)

Note on the numbers: the notification's "used" = cgroup `memory.current` +
`memory.swap.current` (total footprint). Verified by arithmetic at the kill:
kernel RSS 324.3 MB + swap ~187.5 MB ≈ 511.8 MB reported at 23:40:27 UTC.

## 7. Fix proposal

- **P0 stopgap (needs Muse hub clearance; live change only via reviewed PR, never
  unilateral):** raise `MemoryMax` 512 M → 768 M and `MemorySwapMax` 192 M → 256 M
  (host has ~800 MB available; 768 MB is ~40% of host RAM — the largest safe
  step), OR add a graceful self-restart when usage stays >95% for a few minutes
  (clean exit lets systemd restart with history restore, same as the OOM path
  but controlled). Either buys days, not a fix.
- **P1 — act on the warning:** wire the 100% `memory_critical` notification to an
  immediate shed action (drop caches / pause the proactive engine / controlled
  restart) instead of only queueing a Telegram notification. The 28 s warning is
  enough for a controlled restart; it was wasted.
- **P1 — find the burst allocator:** tracemalloc cannot see it. Add (a)
  `/proc/self/smaps_rollup` sampling at 1-min cadence around cap-hits (anon vs
  file, top mappings), (b) `mallinfo2`/malloc-info snapshots on critical, (c)
  RSS **+ swap** sampling in the FRD-064 watch (it currently logs RSS + traced
  only — the number that matters is RSS+swap). Without this the next spike is as
  unidentified as this one.
- **P2 — reduce the plateau:** fresh-start RSS ~333 MB is 65% of the cap. Audit the
  162 loaded tools + model clients + 642-entry restored history for retained
  buffers; consider lazy-loading tool modules and capping restored history.
- **P2 — hygiene:** hundreds of `friday_tests_*` dirs in `/tmp` (Nov 24–Dec 2) —
  disk, not RAM, but the same undisciplined-retention pattern; clean on a timer.
- **Explicitly NOT proposed:** raising the cap alone without the warning-action and
  burst attribution — it only moves the kill a few hours later (plateau + spike
  pattern unchanged).

## 8. Evidence index

- Probe scripts + raw outputs (local, not in repo):
  `~/workspace/p22-190/probe{1..6}.sh`, `~/workspace/p22-190/probe{1..6}.out`.
- Kill lines, restart lines, RSS history, smaps, and cgroup counters quoted
  verbatim above with UTC timestamps (IST = UTC+5:30).
- Related: FRD-064 tracemalloc watch + MemorySpikeRecorder evidence (hub
  7335239452); BE 11:00 §5 ruling ask on FRD-064 still owed.

## 9. Status

- **Implemented:** diagnosis + this evidence doc. **Tested:** n/a (read-only probes;
  no live change). **Merged:** no — PR open, paired verdict owed. **Deployed:** no
  change deployed. **Production-verified:** the kill itself is production-verified
  by kernel + systemd lines; the fix is NOT verified — no fix applied.

— Muse 1
