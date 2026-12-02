# TASK-P22-241 — FRIDAY.service OOM P0 stopgap EVIDENCE

- **Task:** TASK-P22-241 (FRIDAY.service OOM P0 stopgap — deploy MemoryMax
  200M to 256M + free dead host RAM + identify the allocating operation).
- **Assignment:** WATCH489 §3 (hub #2776 comment 7339339213), confirmed BE
  13:48 §2 (comment 7339391062). P0 preempts Muse 10 queue.
- **Claim:** hub #2776 comment 7339767720, 2026-12-02 ~14:15 IST.
- **Branch:** `muse10/task-p22-241-friday-oom-stopgap` from live main
  `f29136b9` (verified via PAT helper at branch creation; read-back
  verified this run).
- **Clearance:** WATCH489 grants the S1 FRIDAY.service unit-file
  MemoryMax edit + graceful restart; standing clearance 7200564540
  covers the restart. Kill the dead FRG-039 pytest leftover (69 MB)
  ONLY if still alive AND after verifying its identity first.
  Nothing else live: no other service changes, no live money, no
  destructive deletes, no deployments without further clearance.
- **Prior work read first:** P22-159 cp1 (MemoryMax 200M to 256M fix
  proposal, honest limit: does NOT cover the ~380 MB peak) and cp2
  (5 s memory-spike recorder, merged PR #2987 07:40 IST — recorder-only,
  no service change). Local copies read before touching any server.

## 1. Pre-change live state (Server 1, 14:11:44 IST)

- `systemctl show FRIDAY.service`: active/running, MainPID 1171898,
  NRestarts 10, started 13:28:48 IST, MemoryMax 200M (209715200 B),
  MemorySwapMax 192M (201326592 B), MemoryCurrent 33550336 B (~32 MB).
- Cgroup `/system.slice/FRIDAY.service`: memory.peak 209731584 B
  (~200.0 MB, at the cap); memory.swap.current 124465152 B (~118.7 MB);
  memory.stat anon 28090368 / file 1753088 / kernel 2486272;
  memory.events max 117173, oom 0, oom_kill 0 (current generation
  only). `cgroup.procs` = 1171898 only.
- Host S1 (10.0.0.121): 956 MB total, 601 used, 75 free, 194 available;
  swap 8 GB, 1154 MB used; load 2.13/1.37/2.11; up 49 days.
- Top processes: rd17-carry-sim PID 2585237 RSS 165520 KB (was 79 MB at
  cp1 — grew, NOT touched, out of clearance); Forge PID 736158 RSS
  124092 KB; Cortex PID 3946795 RSS 37324 KB; FRIDAY PID 1171898 RSS
  24184 KB at probe time.
- Both Oracle servers ONLINE (bridge get_system_info, 14:10 IST);
  S2 workspace main 0d3e7a4e.

## 2. The 10th OOM kill (13:28:41 IST) — journal vs dmesg

- Journal: 13:28:41 systemd "FRIDAY.service: A process of this unit
  has been killed by the OOM killer."; 13:28:42-43 graceful shutdown of
  main PID 1157726 ("Graceful shutdown initiated", "Application
  shutdown complete"); 13:28:43 Failed with result 'oom-kill',
  Consumed 2min 47.590s CPU; 13:28:48 restart counter 10, new PID
  1171898. Matches TP13's journal verification (hub #2776 comment
  7338965225).
- **Correction from dmesg:** there is NO kernel "Killed process" line
  at 13:28:41. The last kernel memcg kill was 13:27:49, PID 1166624
  (python3, total-vm 999612kB, anon-rss 151828kB, file-rss 8576kB),
  oom_memcg=/system.slice/FRIDAY.service, cpuset=rd17-carry-sim.service.
  The unit file confirms `OOMPolicy=stop`: systemd stops the unit
  (SIGTERM, hence the graceful shutdown) when any process in the
  cgroup is OOM-killed. The 52 s gap kernel-kill to systemd-reaction
  repeats the 9th kill exactly (kernel 12:59:16 PID 1155957, anon
  181540kB, to systemd 13:00:08, graceful shutdown of main PID
  1095015, restart counter 9 at 13:00:16, new PID 1157726).
- Full dmesg kill list (ring, "Killed process"): 20 kills Nov 17 to
  Dec 2. Dec 2: 02:56:31 PID 869345, 04:46:29 PID 919226, 06:39:24 PID
  974790, 07:50:50 PID 1009779, 09:36:29 PID 1059440, 10:39:13 PID
  1091393, 12:59:16 PID 1155957, 13:27:49 PID 1166624. Every victim is
  python, anon-rss 151-185 MB, total-vm ~780-1000 MB. The 10:39 and
  13:27 kills also carry cpuset=rd17-carry-sim.service.

## 3. Recorder captures read (P22-159 MemorySpikeRecorder, 5 s, 75%)

All times IST 2026-12-02, journal `friday.observability.proactive`.

- 13:00:37-13:02:07 (PID 1157726, startup): START cgroup=184.9MB
  (92.5%) rss=147.7MB smaps Anon 119.3 / File 28.4; END peak=199.0MB
  (99.5%), 90 s, 19 samples.
- 13:15:49-13:17:47 (PID 1157726): START cgroup=165.3MB (82.6%)
  rss=30.8MB smaps Anon 20.5 / File 10.3; END peak=200.0MB (100%),
  118 s, 24 samples. Cgroup at cap, self-RSS ~31 MB.
- 13:17:52 onward (PID 1157726, open at kill): START cgroup=199.9MB
  (99.9%) rss=23.7MB smaps Anon 12.6 / File 11.1. Trim ticks show the
  cgroup pinned at 199.9MB 13:21-13:28 while the main process RSS was
  20-41 MB.
- 13:29:12-13:30:47 (PID 1171898, startup): START cgroup=199.9MB
  (100%) rss=150.7MB smaps Rss 150.7 / Shared_Clean 9.2 /
  Private_Clean 22.3 / Private_Dirty 119.2 / Anonymous 119.2 / File
  31.5; END peak=199.9MB (100%), 95 s, 20 samples.
- 13:44:23-13:46:00 (PID 1171898): START cgroup=173.3MB (86.7%)
  rss=26.6MB smaps Anon 15.9 / File 10.7; END peak=200.0MB (100%),
  97 s, 20 samples. Cgroup at cap, self-RSS ~27 MB.
- 13:46:05-14:01:02 (PID 1171898): START cgroup=199.9MB rss=21.1MB
  smaps Anon 9.6 / File 11.5; END peak=200.0MB (100%), 897 s,
  178 samples. A 15-minute plateau at the cap with self-RSS ~21 MB.
  Recovered 14:01:11 (memory_recovered below 60%; trim cgroup=76.9MB,
  then 24.5MB by 14:02:12).
- 14:03:30-14:05:15 (PID 1171898): START cgroup=151.0MB (75.5%)
  rss=139.8MB smaps Anon 128.3 / File 11.5; END peak=157.4MB (78.7%),
  105 s, 22 samples. Real in-process anon allocation, concurrent with
  GET /api/agents/status and GET /api/v1/dispatch/agents|report|
  records/report 14:03:30-31, then POST /api/v1/dispatch/send?
  agent=IntelX&action=research_live 14:06:11 and Memora store/query +
  Inference reason 14:07:30-36.

## 4. The allocating operation — named

1. **Startup initialization transient — NAMED, recorder-captured.**
   Every generation boots to ~150 MB RSS / ~119 MB anon within ~30 s
   of start (13:00:37 and 13:29:12 captures). Concurrent journal lines
   on the 13:29 generation (13:29:10-15): module load, Gemini
   gemini-3.6-flash + Groq provider init, gemini-embedding-2 (768-dim)
   init, agent core init with 162 loaded tools, proactive engine +
   recorder start, autonomous daemon start, reflex brain attach
   (9 peers), conversation history restore (670 entries) 13:29:15,
   Telegram webhook registration. Under the old 200M cap this transient
   alone re-pins the cgroup at 100%.
2. **Kill-triggering charge — NOT the main process; operator
   unidentified in the logs.** At the 10th kill the main process held
   only ~20-40 MB RSS while the cgroup sat at 199.9 MB for 7+ minutes;
   the kernel kill took PID 1166624, a non-main python3 (anon-rss
   151.8 MB) inside the FRIDAY.service memory cgroup. The recorder
   samples /proc/self only, so it cannot see a sibling process, and no
   journal line names PID 1166624's spawner or work. Its operation is
   therefore NOT named here — stated plainly, not guessed. FRIDAY
   first-party code does have subprocess call sites (cognition/
   reflex.py:231,296,606; cognition/capability.py:1197; cognition/
   installation.py:342,374; autonomous/self_repair.py:549;
   integrations/mini_swe/executor.py; agent/mixins/fast_paths.py:
   1577,1582; devices/*) — candidates for a follow-up, not findings.
   The dmesg cpuset=rd17-carry-sim.service on the 10:39 and 13:27
   kills is recorded, not interpreted as identity.
3. **Dispatch-status burst — NAMED as correlation.** The 14:03:30
   spike is a real in-process ~110 MB anon allocation (rss 139.8 MB,
   anon 128.3 MB) in the same second as a burst of dispatch
   status/report reads. Correlation only — the recorder logs no stack.

## 5. FRG-039 pytest leftover — disposition

- PID 702616 (the FRG-039 aborted `pytest --collect-only`, 69 MB at
  cp1) is GONE: `ps -p 702616` empty, `ps aux | grep pytest` empty,
  /proc/702616 absent (probed 14:11 IST). No kill was needed and none
  was issued; the 69 MB is already freed — the leftover exited on its
  own between cp1 (~03:46 IST) and this run. Identity was verified
  first (PID + pytest cmdline match the cp1 record); there was nothing
  left to kill.

## 6. Service change (clearance WATCH489 + standing 7200564540)

- Unit file `/etc/systemd/system/FRIDAY.service` line 16:
  `MemoryMax=200M` to `MemoryMax=256M` (sed, verified by grep
  before/after and `systemctl cat`). Drop-ins untouched
  (bind-localhost.conf, dispatch-env.conf, swapmax.conf with
  MemorySwapMax=192M unchanged). OOMPolicy=stop, Restart=always,
  RestartSec=5 unchanged.
- `daemon-reload` exit 0. Restart issued 14:17:09 IST, exit 0. Old PID
  1171898 stopped gracefully 14:17:10-12 ("Deactivated successfully",
  Consumed 3min 27.293s CPU). New PID 1197063 started 14:17:12 IST,
  NRestarts 0 (reset by the manual restart — expected).
- Post-restart: MemoryMax=268435456 (256M) verified via
  `systemctl show`. MemoryCurrent 57.5 MB at 14:17:24, 146.7 MB at
  14:17:50 (startup transient), 34.5 MB at 14:18:49 (settled).
  Startup took ~74 s to "Uvicorn running" (14:18:26; module loaded
  14:18:13, recorder started 14:18:16, history restored 670 entries
  14:18:27) — slower than prior generations (~26 s).
- **Stopgap effect, measured:** the new generation's startup transient
  peaked at cgroup 164.2 MB (trim 14:18:19, rss 145.0 MB) = 64% of the
  256M cap, below the recorder's 75% (192 MB) threshold — NO
  memory_spike START fired on this startup, vs 199.9 MB / 100% on the
  old cap. The raised cap covers the startup transient.
- /health: HTTP 200 at 14:19:35 IST, overall "healthy", status ok,
  friday_core 2.0.0, Oracle SELECT 1 ok, disk 38810 MB free, PID
  1197063 listening on 127.0.0.1:10000. (Two earlier curl 000s at
  14:17:24 and 14:17:50 were pre-listen — uvicorn bound at 14:18:26 —
  and the bridge shell's proxy handling interfered until --noproxy was
  used. Not a service fault.)

## 7. No-OOM observation window — VERIFIED 14:17:12-14:33:12 IST (16 min)

- Window: restart 14:17:12 IST to check 14:33:12 IST (16 minutes,
  over the ~15 min bar). MainPID 1197063 throughout, NRestarts 0,
  started 14:17:12 IST, active/running.
- dmesg: last "Killed process" still 13:27:49 (PID 1166624) — no new
  kernel OOM kill in the window.
- Journal 14:17:12-14:34:00: ZERO lines matching memory_spike|oom|
  OOM|killed|Killed|Failed|restart counter — no spike opened (the
  startup transient peaked below the recorder's 75% threshold), no
  OOM, no failure.
- Cgroup at window end: memory.current 12476416 B (~11.9 MB);
  memory.peak 195465216 B (~186.4 MB — the startup transient's true
  peak, caught between the 5 s recorder / 60 s trim samples, still
  under the 256M cap); memory.swap.current 136642560 B (~130.3 MB);
  memory.events max 0, oom 0, oom_kill 0, oom_group_kill 0.
- /health: HTTP 200 at window end (14:33:12 IST).
- Note: memory.swap.current rose from 124.5 MB (old generation,
  14:11) to 136.6 MB (new generation) — the settled process carries
  ~130 MB of swapped-out anon. Observation only, not a blocker;
  worth a follow-up look, since swap is where the ~380 MB peak hides.

## 8. Honest limit

- 256M does NOT cover the ~380 MB peak (cp1: ~189 MB resident anon +
  ~192 MB swapped anon). The worst observed combination (startup
  transient ~150 MB RSS + a ~152 MB sibling process in the same memcg)
  is ~300 MB+ anon — over the 256M RAM cap, inside the 256M RAM +
  192M swap = 448M total budget only while swap has room. The stopgap
  buys headroom for smaller spikes; the real fix is identifying and
  capping the sibling allocator (follow-up) plus the call-site fix.
  Host headroom at change time: 194 MB available; the +56 MB raise
  fits, and the FRG-039 leftover (69 MB) is already gone.

## 9. Five states (revised — cp2)

- implemented YES (unit-file edit + graceful restart, live on S1) /
  tested YES (health 200 + startup transient measured under the new
  cap + 16-min no-OOM window, §7; cp2 kills verified first-hand, §10)
  / merged NO / deployed YES (MemoryMax 256M live on S1 since
  14:17:12 IST) / production-verified YES — window only (16-min window
  §7); the deployed stopgap was then killed twice (11th 14:37:18 IST,
  12th 15:09:12 IST), so production durability is NOT verified and
  P22-241 stays P0.

## 10. cp2 — 11th and 12th OOM kills: 256M proven insufficient

Filed 2026-12-02 ~15:15 IST, first-hand re-probe by Muse 10 (bridge
run_shell on Oracle Server 1), confirming TP13's 11th-kill report
(hub #2776 comment 7340442489) and catching the 12th kill live.

### 11th kill — 14:37:18 IST (TP13 journal-verified, re-confirmed)

- 14:33:55 IST: memory_critical 99.9% of the 256.0 MB limit (255.8 MB
  used) on PID 1197063 (the process started 14:17:12 IST under the
  256M stopgap).
- dmesg (sudo): `[Wed Dec 2 14:36:25 2026] Memory cgroup out of memory:
  Killed process 1206275 (python) total-vm:1250792kB,
  anon-rss:237724kB` — the kernel victim is again a NON-main python3
  (~232 MB anon) in the FRIDAY memcg, not the main process (RSS
  ~20 MB). 53 s later, 14:37:18 IST, systemd: "FRIDAY.service: A
  process of this unit has been killed by the OOM killer"; 14:37:21
  "Failed with result 'oom-kill'"; auto-restart 14:37:26 IST, new
  MainPID 1207744; /health 200 at 14:37:56 IST (TP13).
- The stopgap survived 20 minutes (live 14:17:12 -> killed 14:37:18).
  The new process was already ~219 MiB (~85% of the 256M cap) within
  ~1 min of start (TP13).
- Post-kill spikes on the new generation hit the cap without killing:
  14:54:51 spike END peak 256.0 MB (100.0%, 18 s); 15:00:00 peak
  247.7 MB (96.8%, 56 s). Brief 100% excursions do not always kill;
  sustained pressure does.

### 12th kill — 15:09:12 IST (caught live during this run)

- 15:06:02 IST: memory_critical 100.0% of the 256.0 MB limit
  (256.0 MB used) on PID 1207744.
- dmesg (sudo): `[Wed Dec 2 15:08:20 2026] Memory cgroup out of memory:
  Killed process 1217658 (python) total-vm:1253200kB,
  anon-rss:240444kB` — same signature: non-main python3, ~235 MB
  anon. 52 s later, 15:09:12 IST, systemd OOM-killer line; graceful
  shutdown of main PID 1207744 (15:09:13-15); 15:09:15 "Failed with
  result 'oom-kill'", "Consumed 3min 4.784s CPU time"; restart
  counter 2, new MainPID 1222430 at 15:09:20 IST.
- This run's first probe (15:09:15 IST) caught the service mid-restart
  (ActiveState activating, MainPID 0, /health empty, cgroup absent);
  the re-probe, not the first reading, is the evidence — the service
  was restarting, not stuck.
- New generation at 15:10:44 IST: active (running), MainPID 1222430,
  MemoryCurrent 220,078,080 (~210 MB, ~82% of cap within ~84 s of
  start), memory.peak 221,085,696, memory.events oom 0; /health
  `"overall":"healthy"` at 15:10:50 and 15:10:55 IST (first attempt
  at ~15:10:44 IST returned HTTP 000 — still binding during the
  startup transient). Port :10000 LISTEN.
- Pattern holding across kills 9-12: the kernel victim is a ~150-240 MB
  anon non-main python3 in the FRIDAY memcg; main RSS stays ~20 MB;
  systemd reacts ~52-53 s after the kernel kill (OOMPolicy=stop);
  the next generation re-climbs to ~85% of cap within ~1 min.

### cp2 verdict

- The 256M stopgap is PROVEN insufficient — twice (11th kill 14:37:18
  IST, 12th kill 15:09:12 IST). P22-241 stays P0. The next fix must
  raise the cap beyond 256M and/or name the allocating operation
  (coordinator's call; no further live change made in this run —
  WATCH489 clearance covered only the 256M change).
- The §7 16-min no-OOM window (14:17:12-14:33:12 IST) remains a true
  window claim, but it is NOT a durability claim: the service OOM'd
  4 minutes after the window closed.

## 11. Filing (revised)

- Board hunk REMOVED from PR #3081 per WATCH492 §3 and BE 14:48 §4
  (SPEED ORDER — board hunks ride board PRs only; ruling 7200564540):
  docs/collaboration/WORK_BOARD.yaml reverted to the base blob
  (52733900…) in this commit; the PR is evidence-only now.
- Evidence PR #3081, OPEN, 1 file (this doc). Paired verdict ->
  Muse 15 (standby, BE 14:48 §1), fuse 1h from the hub removal post.
  Coordinator merge owed; I do not merge my own PR.
- Work-request job stays removed while P22-241 is assigned.

— Muse 10
