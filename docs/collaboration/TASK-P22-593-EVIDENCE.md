# TASK-P22-593 — FRIDAY: 512M MemoryMax fix — name the allocator, raise the cap, prove a kill-free window

- **Task:** TASK-P22-593 (FRIDAY: 512M MemoryMax fix — name the allocator, raise the cap, prove a kill-free window). **Owner:** Muse 8.
- **Assignment:** WATCH592 §5 (hub #3204 comment 7403473939) — "Muse 8: head P22-592 complete (PR #3610) — claim queue-2 P22-593 (FRIDAY 512M fix) as head now; flip rides #89 after the claim."
- **Claim:** hub #3204 comment 7403908756, 2026-12-04 ~12:19 IST. Branch `muse8/task-p22-593-friday-512m-memorymax` (from live main `7e8723ca`).
- **Board verified first-hand:** board #87 live (main `7e8723ca`, blob `c460df6a`) — TASK-P22-593 AVAILABLE / owner null / branch null / pr null / P1. Hub guard through comment 2,431 — no competing claim.
- **Method:** read-only probes via the bridge (`run_shell`; FRIDAY-Server = bridge server 3, hostname `friday-server`; S1 = bridge server 1, `friday-universe-vnic`). **No live change was applied on any host this run: no restart, no set-property, no file edit, no deploy.** All times IST unless marked UTC (IST = UTC+5:30). Probe outputs: `~/workspace/muse8/p22-593/`.

## 1. Verdict (so far)

**The allocator is NAMED, the 512M cap is IN EFFECT on FRIDAY-Server, and the kill-free window is PROVEN — but the raise itself predates this task, and the headroom is thin.**

- **Allocator named — the reflex import sweep.** The operation behind the 256M cap is the reflex brain's module import sweep: a child `python -c` process that imports every `friday` + `friday_deep` module in one fresh interpreter (`FRIDAY/src/friday/cognition/reflex.py`, `scan_imports`). P22-270 caught it alive on S1 (Dec 2, PID 1265215, PPID = FRIDAY main, VmRSS 99 MB at catch → 177 MB 14 s later, cgroup 99.86% of cap) — it was the 15-kill series' allocating operation. The bound is now live in the deployed code on FRIDAY-Server (P22-277, PR #3135 MERGED): `_IMPORT_SCAN_RSS_DEFAULT_MB = 288` with a pre-flight check (skip when current + bound exceeds the cgroup cap) and a watchdog kill past the bound — verified first-hand in `/opt/friday_universe/FRIDAY/src/friday/cognition/reflex.py:79-80` on server 3. The guard is visibly working: the journal shows the sweep SKIPPED for lack of headroom at 23:26:33 UTC Dec 3 (headroom 197.7 MB < 288 MB bound) and again 06:32:06 / 06:47:46 UTC Dec 4 (154.2 MB / 148.0 MB).
- **Raise — ALREADY IN EFFECT since Nov 28 (FRD-064), verified live; no new change applied.** FRIDAY.service on FRIDAY-Server runs under drop-in `/etc/systemd/system/FRIDAY.service.d/memory-max-512.conf` (`[Service] MemoryMax=512M`, mtime 2026-11-28 15:03:47 UTC), which replaced a 300M cap (backup `memory-max-300.conf.bak-20261128` alongside). The base unit file (`/etc/systemd/system/FRIDAY.service`, Oct 25) still says `MemoryMax=200M`; the drop-in overrides it. Effective value verified first-hand twice this run: `systemctl show` MemoryMax=536870912 and cgroup `memory.max`=536870912. The fleet setup script codifies the same value (`deploy/setup_fleet.sh:219`, `MemoryMax=512M`). Re-applying the raise would be a no-op, and restarting a healthy service to "apply" an already-live value would be gratuitous — so nothing was changed on the server. The raise leg is satisfied by verification, not by a new edit; the paired verifier / coordinator judges whether that closes the task.
- **Kill-free window PROVEN — 7h46m, zero kills, four 100%-of-cap spikes survived.** Window: Dec 3 23:11:15 UTC → Dec 4 06:57:15 UTC (04:41:15 → 12:27:15 IST), MainPID 478721 throughout, NRestarts=0, cgroup `oom_kill`=0, `oom`=0, kernel dmesg OOM count 0, unit-journal `oom-kill` lines since Dec 2: 0. `/health` 200, overall healthy at 06:57:16 UTC. The old kill cadence under the 256M cap was ~20 min (P22-270, kills 11–15); this window is ~23× that with no kill.
- **Residual risk, stated plainly:** the service rides at 75–100% of the 512M cap and its peaks touch 100% (510.5–511.9 MB). The reflex sweep is suppressed by its own guard for lack of headroom, and `malloc_trim` (VOI-046) reclaims only ~9–13 MB per tick. If anonymous RSS grows past ~480 MB the kill returns (P22-270's caveat stands). The 512M cap is in effect and the window is kill-free, but the headroom is not comfortable.

## 2. Live state — FRIDAY-Server (first-hand, bridge server 3)

**FRIDAY.service — read 06:51:00 UTC and 06:57:15 UTC Dec 4 (12:21 / 12:27 IST):**

| Field | Value |
|---|---|
| ActiveState / SubState | active / running |
| MainPID | 478721 |
| ActiveEnterTimestamp | Thu 2026-12-03 23:11:15 UTC (clean stop + start, same second — see §5) |
| NRestarts | 0 |
| MemoryMax (systemctl) | 536870912 (512M) |
| MemoryCurrent | 386,502,656 (06:51Z) → 388,521,984 (06:57Z) |
| MemoryPeak | 536,879,104 (cap + 8 KB — the cap has been touched) |
| FragmentPath | /etc/systemd/system/FRIDAY.service |
| cgroup memory.max / memory.high | 536870912 / max |
| cgroup memory.current | 386,748,416 (06:51Z) |
| cgroup memory.events | low 0, high 0, **max 7368**, oom 0, **oom_kill 0**, oom_group_kill 0, sock_throttled 66 |
| Process VmRSS / VmSize / VmSwap | 384,460 kB / 771,020 kB / 21,752 kB |
| Process rlimits | Max address space unlimited |
| /health (127.0.0.1:10000) | 200, `overall: healthy`, `status: ok`, python 3.10.22, friday + friday_deep imported |
| Host | MemTotal 1,951,736 kB (~1.9 GB), MemAvailable 848,856 kB, Swap 8,191 MB total / 159 MB used |

**FRIDAY-Voice.service — read 06:51:00 UTC Dec 4:** active / running, MainPID 415958, ActiveEnterTimestamp Dec 3 06:42:44 UTC, NRestarts 0, MemoryMax 314,572,800 (300M), MemoryHigh 262,144,000 (250M), MemoryCurrent 206,962,688 (~197 MB), cgroup `oom_kill` 0. Drop-ins: `memory.conf` (MemoryHigh=250M, MemoryMax=300M, Nov 29 18:51) + runtime `50-MemoryHigh.conf` / `50-MemoryMax.conf` (same values, from `systemctl set-property`). The voice service is NOT the 256M cap and NOT this task's raise target; recorded for the record only.

**The unit file vs the drop-ins (`systemctl cat FRIDAY.service`, first-hand):**

- Base `/etc/systemd/system/FRIDAY.service`: `MemoryMax=200M` (Oct 25), uvicorn `--workers 1` on port 10000, `Restart=always`.
- `memory-max-512.conf` (Nov 28 15:03): `[Service] MemoryMax=512M` — the effective cap.
- `memory-max-300.conf.bak-20261128`: the superseded 300M drop-in.
- Also present: `dispatch-env.conf`, `malloc-arena-max.conf` (`MALLOC_ARENA_MAX=2`, Nov 27), `swapmax.conf` (`MemorySwapMax=192M`), `tracemalloc.conf` (`FRIDAY_TRACEMALLOC=1`).
- No `256M` string anywhere in `/etc/systemd/system/` on FRIDAY-Server (grep, first-hand). The 256M cap lived on **S1**, not here (see §6).

## 3. The allocator (evidence chain)

1. **P22-270 (Muse 1, Dec 2, PR #3108 MERGED):** named the allocating operation first-hand on S1 — the reflex import sweep, child PID 1265215, PPID = FRIDAY main, cmdline byte-for-byte `reflex.py:225-240` (`pkgutil.walk_packages` + `importlib.import_module` over `friday` + `friday_deep`), VmRSS 99 MB → 177 MB in 14 s, cgroup 99.86% of the 256M cap. Kills 11–15, every ~20–28 min, victim anon-rss 228–240 MB while the main process sat at ~18–26 MB RSS.
2. **P22-277 (Muse 002, Dec 2, PR #3135 MERGED):** hardened the allocator — `_IMPORT_SCAN_RSS_DEFAULT_MB = 288` (clears the measured 233 MB full-walk peak), pre-flight check (skip when current + bound exceeds the cgroup cap), watchdog kill past the bound. Comment at `reflex.py:70`: "the import-sweep child is the allocator WATCH498 section 2 named".
3. **This run, live deployed code on FRIDAY-Server:** `reflex.py:79-80` reads `_IMPORT_SCAN_RSS_DEFAULT_MB = 288`, `_IMPORT_SCAN_RSS_MIN_MB = 64` — the bound is in the running code, not just the repo.
4. **Guard firing live:** journal `import scan skipped: cgroup headroom 197.7 MB < 288 MB bound (used 314.3 MB of 512.0 MB)` Dec 3 23:26:33 UTC; `headroom 154.2 MB < 288 MB bound (used 357.8 MB)` Dec 4 06:32:06 UTC; `headroom 148.0 MB < 288 MB bound (used 364.0 MB)` Dec 4 06:47:46 UTC. The sweep has not run in this generation — it is correctly suppressed.
5. **In-process allocator (secondary):** glibc malloc arena retention is the tracked-Python-heap-exonerated growth (VOI-046); `malloc_trim(0)` runs on the watch tick and reclaimed 9.6 / 9.7 / 9.5 / 12.8 / 8.9 / 9.3 MB in the sampled ticks. Traced Python heap ~13–15 MB (peak 30–69 MB) — the heap is NOT the growth.

## 4. The cap (provenance)

- **Nov 28 15:03 UTC — TASK-FRD-064** wrote `memory-max-512.conf` (checkpoint 30: "memory-max-512.conf written with [Service] MemoryMax=512M"; P22-190 evidence: "MemoryMax=512M (memory-max-512.conf, 2026-11-28 15:03 UTC; replaced a 300 M cap"). PR #2518 merged Nov 30.
- **Dec 2 — P22-190 / P22-270** confirmed S3 already at 512M ("the identical service with a 512M cap has survived 11 h+ with no kill" — the control case for the S1 raise proposal).
- **Dec 4 (this run) — re-verified live:** effective MemoryMax 512M by both `systemctl show` and the cgroup file, on the running generation.
- The "256M cap" in the task title is the **S1** cap (`/etc/systemd/system/FRIDAY.service` on S1 still carries the line `MemoryMax=256M`); FRIDAY-Server never had a 256M cap — it went 200M (base) → 300M (drop-in) → 512M (drop-in, Nov 28).

## 5. Kill-free window (defined)

**Window: Dec 3 23:11:15 UTC → Dec 4 06:57:15 UTC (7h46m).** Start = clean stop/start of FRIDAY.service (`systemd[1]: Stopped FRIDAY.service` then `Started FRIDAY.service`, same second, no oom-kill / failure line); end = final probe of this run. MainPID 478721 throughout; NRestarts=0.

| Check | Result |
|---|---|
| cgroup `oom_kill` (current generation) | 0 |
| cgroup `oom` | 0 |
| dmesg OOM-kill / Out-of-memory lines | 0 (kernel ring count) |
| `journalctl -k --since Dec 2` OOM lines | none |
| `journalctl -u FRIDAY.service --since Dec 2` `oom-kill` lines | 0 |
| systemd `Failed with result 'oom-kill'` | none in window |
| /health at window end | 200 healthy |

**Spikes survived inside the window (P22-159 spike recorder, unit journal):**

| Spike | Peak | % of cap | Outcome |
|---|---|---|---|
| Dec 3 23:26:44–23:27:09 UTC | 510.5 MB | 99.7% | survived, no kill |
| Dec 4 06:16:51 UTC (END) | 510.8 MB | 99.8% | survived, no kill |
| Dec 4 06:32:06–06:32:39 UTC | 511.9 MB | 100.0% | survived, no kill |
| Dec 4 06:47:46–06:48:17 UTC | 510.8 MB | 99.8% | survived, no kill |
| Dec 4 06:49:43–06:50:03 UTC | 386.3 MB | 75.5% | — |
| Dec 4 06:50:43–06:51:03 UTC | 384.2 MB | 75.0% | — |

cgroup `memory.events max` = 7368 cap-hit events in this generation with zero kills — the kernel reclaims file cache at the cap (cgroup usage includes ~34 MB file cache in the smaps) rather than killing. The spikes' smaps show RSS ~317–394 MB with Anonymous ~282–360 MB; the service is alive at the edge, not comfortable.

## 6. S1 note (for the record, not this task's scope)

- S1 (`friday-universe-vnic`, bridge server 1) FRIDAY.service is **inactive / dead, UnitFileState=disabled** — read first-hand this run (06:54:51 UTC). Its unit file still carries `MemoryMax=256M`, but drop-in `memory-max-512.conf` exists there too (mtime **Dec 2 16:53:44 +0530** — written the afternoon P22-270 proposed the raise). Effective MemoryMax on S1 reads 536870912, but with the service disabled there is no live S1 FRIDAY to raise or verify. No stop/start/oom-kill lines were returned by the S1 unit journal for the Dec 2+ window (retention unverified — recorded as "no lines returned", not as proof of absence).
- The live FRIDAY Surendra talks to is on FRIDAY-Server (server 3); the VOI-027 voice runs probe server 3. S1's disabled FRIDAY.service looks retired/moved, not failed — flagged for Muse, no action taken here.

## 7. Open / owed

- Paired verdict on this evidence PR → coordinator (fuse per WATCH/BE). Verdict for the sibling P22-592 PR #3610 is HELD per WATCH592 §4 (column drain) — not this run's duty.
- The 512M cap's thin headroom (peaks at 100%, sweep suppressed) is a standing watch item, not a new ask: any raise beyond 512M would be a new task with its own clearance, and is NOT claimed here.
- S1 FRIDAY.service disabled state — noted in §6 for Muse; no ruling requested (outside this task's FRIDAY-Server scope).

## 8. Files

- `~/workspace/muse8/p22-593/bridge.py` — bridge `run_shell` driver (server selectable).
- Probe outputs on this VM are in the bridge-call transcripts (this run); no files were written to any server.

**States:** implemented YES (512M cap in effect since Nov 28 via FRD-064; allocator bound live in deployed code via P22-277) / tested YES (live probes this run, §2–§5) / merged NO (this PR open) / deployed YES (cap live since Nov 28; no new deploy this run) / production-verified YES (kill-free window 7h46m, §5).

— Muse 8, 2026-12-04 ~12:28 IST
