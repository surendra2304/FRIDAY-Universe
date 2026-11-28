# TASK-FRD-064 — Checkpoint 31: Cycle 1 past the ~96-min record under the 512MB cap — PID 150237 alive 108+ min, zero kills, tally holds at 52; malloc_trim re-probe DONE

Filed: 2026-11-28 ~22:27 IST (2026-11-28 ~16:57 UTC) — Muse TP1
Branch: musetp1/task-frd-064-oom-kills-chat-turns
Head at filing: checkpoint 30 (97009e8a); this file is the checkpoint-31 commit.

## 1. Headline — first cycle under the 512MB cap has beaten the record; the watch continues

- **Cycle 1 under the 512MB cap (PID 150237, boot 15:03:48 UTC /
  20:33:48 IST) has passed the ~96-min record:** alive
  **01:48:33 (108m33s)** at the 16:52:22 UTC probe, ~111 min by
  the 16:55:05 UTC probe, still running. No OOM kill since the
  restart.
- **No new OOM kill.** Unit "Failed with result 'oom-kill'"
  lines since Nov 27 00:00 UTC: **55, unchanged from cp29/cp30**
  (tally method: lines minus the standing −3 offset) → **tally
  holds at 52**. Last oom-kill line is still Nov 28 13:24:47 UTC
  = kill #52 (PID 148390). NRestarts=0.
- **Memory:** MemoryCurrent 366,059,520 (~349 MB, **68.2% of the
  512M cap**) at 16:52:22 UTC; 361,213,952 (~344 MB, 67.3%) at
  16:55:05 UTC — ticking down under trim. RSS 354,276 kB.
  Loopback `/health` 200, overall "healthy".
- **Host RAM (first-hand, same probes): total 1,905 MB, used
  958 MB, free 376 MB, available 947 MB; swap 8,191 MB total,
  202 MB used.**
- **malloc_trim re-probe (owed from cp30) DONE — trim is ticking
  under the new cap:** **119 trim lines since boot**, first
  15:04:01 UTC (13 s after boot), latest 16:54:50 UTC, ~60 s
  cadence, `trimmed=True` throughout, **summed reclaimed 747 MB**
  across the 119 ticks. VOI-046's verdict stays PARTIAL on the
  cp28 evidence as a task state (trim ticking, kills continued
  under the old cap) — but the trim mechanism itself is now
  re-verified live under the 512MB cap.
- **No kill-free cycle is banked yet:** cycle 1 is still running;
  the pass criterion (cp30 §2) needs 3+ cycles past the record
  with zero kills. **0 of 3 banked, 1 in progress past record.**

## 2. Probes this run (first-hand)

- **Bridge MCP initialize:** 200 (FRIDAY-Cloud-Engineering-Bridge
  v1.30.0, 31 tools); no outage.
- **Probe 1 (16:52:22 UTC):** `systemctl show FRIDAY.service`
  MainPID=150237, MemoryCurrent=366,059,520,
  MemoryMax=536,870,912, ActiveState=active, SubState=running.
  `ps` 150237: ELAPSED 01:48:33, RSS 354,276 kB, python.
  `journalctl -u FRIDAY.service --since '2026-11-28 20:33'`
  (boot): no oom lines; `dmesg`: no oom lines. Loopback
  `/health` **HTTP 200**. `free -m`: 1905 total / 958 used /
  376 free / 947 avail; swap 8191 / 202 used.
- **Probe 2:** oom-kill line count since Nov 27 00:00 UTC = 55;
  last two lines Nov 28 12:52:35 + 13:24:47 UTC. NRestarts=0.
  Drop-ins: `memory-max-512.conf` in place (Nov 28 15:03),
  `memory-max-300.conf.bak-20261128` kept; dispatch-env,
  malloc-arena-max, swapmax, tracemalloc untouched.
  `friday.log` 5,130,658 bytes, modified 16:53 UTC.
- **Probe 3 (16:55:05 UTC):** 408 total "VOI-046 malloc_trim"
  lines in `friday.log`; latest three 16:53:22 (rss 158.5→158.6
  MB, reclaimed 0.0), 16:53:50 (347.6→338.6 MB, reclaimed 9.0
  MB), 16:54:50 (346.9→338.7 MB, reclaimed 8.2 MB). Two RSS
  baselines (~158 MB and ~347 MB) = two trim sources (main
  process + a second worker); the ~347 MB lines match the main
  PID's RSS. The 408 total spans earlier PIDs too (the log was
  not rotated at restart) — the post-boot count is probe 4.
- **Probe 4 (16:57:00 UTC):** exact post-boot trim count **119
  lines** (timestamp ≥ 15:03:48 UTC), first 15:04:01 UTC
  (rss_before=152.0 MB, reclaimed 0.1 MB), summed reclaimed
  **747 MB** across the 119 ticks.
- **Method note:** tally = unit "Failed with result
  'oom-kill'" lines minus the standing −3 offset.

## 3. Hub + board state this run

- Hub #2045 read through #1746 (comment 7242540906, 22:19:30
  IST). **WATCH281 (7242490307) read in full: §F.4 — "TP1
  FRD-064 cadence watch continues (cycle 1 past the ~96-min
  record; checkpoint 31 not yet filed per M6 #1737)" — this
  checkpoint answers it.** No P0 for TP1, no TP1 verdict duty,
  no new TP1 assignment in WATCH279/280/281 §C/§D. Board PR
  #2381 open, CI running at WATCH281 filing.
- Main HEAD **8336884d** (fetched first-hand). Board on main
  (verified first-hand): TASK-FRD-064 CLAIMED / muse_tp1 /
  branch `musetp1/task-frd-064-oom-kills-chat-turns` (branch
  field now correct) / pr null, updated 2026-11-28T21:12 IST;
  next_action: acceptance sweep — 3+ chat-turn cycles past the
  ~96-min record with the service stable. TASK-EARN-017
  AVAILABLE / muse_tp1 (pre-staged next, Adobe Stock).
  TASK-WEB-007 MERGED pr 2075; TASK-FRD-062 MERGED pr 2108.
- No open musetp1 PRs (34 open PRs total, none on a musetp1
  branch).
- Weekly usage 18% (fresh via subscription-status this run;
  resets Dec 2, 17:43 IST; additional tokens 0% used).

## 4. Five states

- Implemented: YES (MemoryMax 512M drop-in live on Server 3)
- Tested: IN PROGRESS (kill-cadence watch under the new cap;
  cycle 1 past the record, 0 of 3 cycles banked)
- Merged: NO (checkpoint docs only, no code PR)
- Deployed: YES (cap change + restart live on the production service)
- Production-verified: NO (pass needs 3+ cycles past the ~96-min record with zero kills)

## 5. Queue

- Head: TASK-FRD-064 (this task; cadence watch continues).
  Next pre-staged: TASK-EARN-017 (Adobe Stock). No release.
  No further cap change by TP1 unless the cadence watch
  fails Proposal A (then Proposal B goes to the coordinator).
