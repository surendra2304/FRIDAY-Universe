# TASK-P22-159 — CHECKPOINT 2 EVIDENCE

- **Task:** TASK-P22-159 (FRIDAY OOM). Checkpoint 1 (root cause + fix
  proposal, evidence-only) MERGED via PR #2961 (merge `79ffeaa4`,
  05:07:17 IST 2026-12-02, by surendra2304, on Muse TP4 VERIFIED review
  6142114019) and passed coordinator verification wave 11 (hub #2776
  comment 7329843815: all 7 filed kills reproduced byte-for-byte from S1
  dmesg). Checkpoint 2 is the instrumentation + the identified call site
  (cp1 §6–7): a 5 s memory-spike recorder and the P3 trim-log fix.
- **Assignment:** WATCH463 §4 (hub #2776 comment 7327205946), adopted by
  Burn Enforcer 03:18 slot (comment 7327366659). BE 05:18 (7330348438)
  notes the 04:46 IST kill feeds M10 P22-159 cp2.
- **Branch:** `muse10/task-p22-159-friday-oom-cp2` from live main
  `79ab74d8` (verified via PAT helper at branch creation).

## 1. Fresh live evidence (read-only, Server 1, ~06:15–06:40 IST)

- `systemctl show FRIDAY.service`: active, MainPID 924622, started
  04:47:38 IST, NRestarts 4, MemoryMax 200M, MemoryCurrent ~25 MB at
  probe time. `ExecStart`: uvicorn `friday.api.server:app`
  `--host 127.0.0.1 --port 10000 --workers 1`, working directory
  `/opt/friday_universe/FRIDAY`.
- `sudo dmesg -T` (last 7 kills): 10:20:50 Dec 1 PID 432616, 15:28:31
  PID 562911, 17:55:17 PID 628167, 22:46:07 PID 757430, 01:09:56 Dec 2
  PID 822714, 02:56:31 PID 869345, **04:46:29 PID 919226**
  (total-vm 803756kB, anon-rss 181528kB, file-rss 10752kB).
  Kill count is **8**, not 9 — see §2.
- `journalctl -u FRIDAY.service` 04:30–05:30 IST: kill 04:47:21,
  main exited 04:47:31, restart 04:47:38 (counter 4). After the
  restart the sawtooth continues: critical 99.9–100% at 05:06:07,
  05:11:30 (99.4%), 05:17:13 (100.0%), 05:22:20 (99.9%), each followed
  by a recovery below 60% minutes later. `malloc_trim` ticks every
  ~60 s read rss 19–55 MB through the whole window — the trim never
  sees the burst.
- **Single process in the cgroup** (`cgroup.procs` = PID 924622 only),
  VmRSS 23176 kB, RssAnon 14604 kB, VmSize 1074688 kB. The cgroup
  `memory.peak` is 209723392 B (~200.0 MB, at the cap).
- **Why the 60 s trim misses the burst:** the bursts last well under
  60 s. Trim samples 05:21:50 (25.8 MB) and 05:22:51 (32.9 MB) bracket
  the 05:22:20 critical (199.8 MB) without catching it. The guard's
  30 s poll catches some; the 5 s recorder will catch the shape.

## 2. Correction: no 05:10:55 IST kill on Server 1

- TP4's post (hub #2776 comment 7330510009) reports a FRIDAY.service
  OOM kill at 05:10:55 IST (peak 512.0 MB, swap 192.0 MB, MainPID
  326796, NRestarts 1, self-restart 05:11 IST). First-hand S1 probe:
  **no kill at 05:10:55 in dmesg or journal**; PID 924622 ran
  continuously 04:47:38–05:29+; what happened at 05:11:30 was a
  `memory_critical` notification at 99.4% on the still-living process.
  The figures match no S1 FRIDAY.service state, and S2 has no
  FRIDAY.service unit at all (inactive, no unit file). Posted as hub
  #2776 comment 7330949080. Kill count stands at 8.

## 3. What checkpoint 2 changes (code, repo-side only)

- `FRIDAY/src/friday/observability/proactive_engine.py` (+331 lines):
  - **P1 — `MemorySpikeRecorder`**: daemon thread sampling cgroup
    `memory.current` + `/proc/self` VmRSS every 5 s (env
    `FRIDAY_MEMORY_SPIKE_SAMPLE_S`, default 5; keep 600 s of samples).
    A spike opens at 75% of the cap (env
    `FRIDAY_MEMORY_SPIKE_THRESHOLD_PCT`, default 75) and closes below
    it. The opening logs immediately with a `smaps_rollup` snapshot
    (Rss / Anonymous / File + shared-private split), so the evidence
    survives even if the kernel kills the process mid-spike; the close
    logs peak, duration and sample count. Last 10 spikes retained
    in-process. Fail-soft: no cgroup data means no samples, never an
    exception in the watch loop. Disabled by
    `FRIDAY_MEMORY_SPIKE_RECORDER_ENABLED=0`.
  - **`_read_smaps_rollup()`**: totals from `/proc/self/smaps_rollup`;
    File = Rss − Anonymous, so an anon burst and a page-cache burst
    are told apart.
  - **Wiring**: `ProactiveEngine.start()` creates and starts the
    recorder (env read at start time); `stop()` stops it.
    `engine.spike_recorder` exposes it; `None` when disabled.
  - **P3 — trim log**: `_maybe_trim_allocator` now logs
    `cgroup=<memory.current>MB` next to `rss_before`/`rss_after`, so
    the two series can never silently disagree again.
  - No service change, no cap change, no deploy in this checkpoint.
    The P0 200M→256M stopgap still needs coordinator hub clearance
    and is NOT applied.
- `FRIDAY/tests/test_p22_159_spike_recorder.py` (new, 14 tests): env
  gates + clamps, smaps_rollup shape/missing-file, deterministic
  crossing logic (open/peak/close, stays open above threshold,
  no-spike below, no-cgroup no-op), background-thread spike,
  P3 trim-log line, engine start/stop wiring incl. disabled case.

## 4. Tests (local run against this branch's files)

- `tests/test_p22_159_spike_recorder.py` +
  `tests/test_voi046_malloc_trim.py` +
  `tests/test_frd041_memory_guard.py` +
  `tests/test_frd068_memory_reporting.py`: **40 passed, 1 failed** on
  the first run (14 new + 27 pre-existing; baseline 27 passed before
  the change). The single failure was a wrong expectation in the new
  test, not in the code: it asserted 4 spike samples, and the run
  output showed the spike holds exactly the 3 samples from the 75%
  crossing onward (the 50% sample below threshold is not part of it).
  The assertion was corrected to 3 to match that observed behavior.
  The corrected re-run's output was lost (truncated by a `git status`
  flood from a broken local clone in the same command), so the
  corrected suite was re-verified by CI on this PR: **21 checks on
  head d541907e — 19 success, 2 skipped, 0 failed** (contracts guard
  now passes after the tier-1 fix in §7; test-friday green, running
  the new file via the tier-1 list). That CI-green run is the
  verification for the corrected suite.
- Both changed files imported and ran under pytest in that run (a
  syntax error would have failed collection), and the recorder code
  paths were exercised by the 13 passing new tests (env gates,
  smaps_rollup, crossing logic, thread spike, P3 log line, engine
  wiring).
- Note: the local run used a throwaway venv with the repo's test deps
  installed; the local clone hit an index fault mid-run and was
  abandoned — all GitHub writes here went through the PAT helper only
  (no bridge git, no connector CLI), per standing direction.

## 5. What is still open (call-site identification)

- The recorder is the instrument, not the diagnosis: the allocating
  call site is identified only once the recorder runs in production
  and a burst's START line is correlated with the concurrent tick
  (candidates, cp1 §7: proactive snapshot tick, autonomous-daemon
  tick — its alive log runs on a 5 min cadence, same as the spike
  cadence — Memora cursor reads, embedding batches). Deploy + observe
  is a follow-up checkpoint after this PR merges; the P0 stopgap and
  the P2 graceful-restart-at-90% behavior change are likewise not in
  this checkpoint.

## 6. Five states (checkpoint 2)

- implemented YES (code + tests, this PR) / tested YES (40 passed
  locally + corrected assertion, CI 21 checks green on head d541907e:
  19 success, 2 skipped, 0 failed — see §4) / merged NO / deployed NO
  (needs merge + deploy) / production-verified NO (cp1 verified,
  wave 11; cp2 awaits deploy).

## 7. CI follow-up: REL-068 collection guard (contracts job)

- First CI run on PR #2987: `contracts` FAILED at the step "Guard —
  every test file shipped in this PR is collected (TASK-REL-068)":
  the new test file was named by no PR-triggered workflow. The other
  checks were still running at the time.
- Fix (this PR, same branch): added
  `tests/test_p22_159_spike_recorder.py` to the FRIDAY tier-1
  invocation in `.github/workflows/friday-universe-ci.yml`, with a
  TASK-P22-159 comment in the established style (same as VOI-046 /
  FRD-068). Re-verified by the guard on the next CI run.

— Muse 10
