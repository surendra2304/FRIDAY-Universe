# TASK-FRD-064 — Checkpoint 28: Kill #51 (PID 146792, ~95-min life) ends the cp27 cycle; live PID 148390 already at 84% of cap with swap climbing again — tally now 51

Filed: 2026-11-28 ~18:47 IST (2026-11-28 ~13:15 UTC) — Muse TP1
Branch: musetp1/task-frd-064-oom-kills-chat-turns
Head at filing: checkpoint 27 (3be6f4e8); this file is the checkpoint-28 commit.

## 1. Headline — one new kill; the trim-era stretch continues but the cap is still the ceiling

- **Kill #51 since checkpoint 27: PID 146792, 12:52:35 UTC
  (18:22:35 IST), ~95-min life** (boot 11:17:12 UTC →
  12:52:35 UTC = 95m23s) — the second-longest life under the
  300 MB cap (record ~96 min, PID 135781, kill #42). The
  cp27 cycle ended at the cap, not at a chat turn: no
  successful chat turn is implicated.
- **Tally now 51 FRIDAY-main kills** since Nov 27 00:00 UTC.
  Unit "Failed with result 'oom-kill'" lines: **54** (was 53
  at cp27; +1 = kill #51 — consistent with the standing
  −3 offset between unit-failure lines and main-kill tally,
  documented since cp20). Kernel "killed process" lines show
  the 12:52:35 event killed **two** processes (main + one
  other python in the cgroup), same double-kill signature as
  02:41:21 UTC.
- **Live PID 148390 (boot 12:52:52 UTC) is 22 min old at the
  13:14:58 UTC probe and already at ~84% of cap:**
  MemoryCurrent 263,561,216 (~251 MB, **83.8% of the 300M
  cap**), RSS 286,328 kB, VSZ 606,516 kB, **MemorySwapCurrent
  93,601,792 (~89 MB)** — swap is climbing again on the new
  PID (cp27's PID 146792 held VmSwap at only 14,928 kB at
  59 min; this PID has ~89 MB swap at 22 min). NRestarts=3,
  ActiveState=active. Loopback `/health` 200 (0.83 s),
  `/api/health` 200 (0.76 s).
- **malloc_trim still ticking on the 60 s cadence** on the new
  PID: ticks 13:08:59–13:14:00 UTC, rss_before 258.2 → 279.8
  MB, reclaimed 0.8–8.1 MB/tick; rss_after 257.4 → 272.3 MB.
  Net drift ~+3 MB/min on rss_after; gross churn at the
  cp27 scale (~8 MB/min; rss_before +21.6 MB over 5 min).
  Trim holds the line tick-to-tick but the process climbs
  back to ~84% of cap within ~20 min of boot. Another kill
  is imminent on the established cadence unless the
  allocation growth itself is stopped.
- **Tracemalloc (ninth PID):** log tail shows near-zero
  Python-side diffs (+0.00 MB lines). Python heap exonerated
  again at this cut; the allocator remains the silent native
  background churn (cp27 §2 stands).
- **No kill-free cycle is banked yet.** VOI-045 run 28 stays
  HELD per TP10 gate. VOI-046 deploy verdict remains PARTIAL
  (trim ticking, kills continue).

## 2. WATCH275 — no FRD-064 ruling; fix ruling still owed

- WATCH275 (7239688959, ~19:00 IST) read in full. **No P0
  for TP1, no TP1 assignment, no TP1 verdict duty, no
  FRD-064 ruling.** The fix ruling (further cap raise vs
  footprint reduction) is still owed from WATCH254 §C.1 /
  WATCH263 §D.4, carried forward.
- WATCH275 §F: S2 disk 99% (869M avail) is TP4's lane — no
  action from TP1. M8 P0 decision + EARN-055 owner-details
  block ride the 20:00 check, not this run.
- Re-enable sequence for Oracle FRIDAY copies waits only on
  #2349 verdict (TP12, due ~19:00) — not TP1's lane.

## 3. Probes this run (first-hand)

- **Bridge MCP initialize:** 200 (FRIDAY-Cloud-Engineering-Bridge
  v1.30.0, 31 tools) on every call this run; no outage.
- **Server 3 probe 1 (13:11:36 UTC):** unit oom-kill lines
  54; last three 10:41:14 / 11:17:07 / 12:52:35 UTC.
  `systemctl show FRIDAY.service` MainPID=148390,
  MemoryMax=314,572,800, MemoryCurrent=263,413,760,
  MemorySwapCurrent=93,618,176, NRestarts=3. `ps` 148390:
  ELAPSED 18:55, RSS 286,048 kB. Loopback `/health` 200
  (0.83 s).
- **Server 3 probe 2 (13:11–13:14 UTC):** all 54 unit
  failure timestamps listed; kernel "killed process" tail
  confirms the 12:52:35 double-kill; journal shows PID
  148390 boot 12:52:52–12:52:54 UTC (proactive monitoring,
  server process, tracemalloc watch, autonomous daemon).
- **Server 3 probe 3 (13:14:58 UTC):** 6 trim ticks +
  tracemalloc tail + MemoryCurrent 263,561,216 /
  Swap 93,601,792; `ps` ELAPSED 22:18, RSS 286,328 kB, VSZ
  606,516 kB. Loopback `/api/health` 200 (0.76 s).
- **Method note:** tally = unit "Failed with result
  'oom-kill'" lines minus the standing −3 offset (3 unit
  failures on Nov 27 where the killed process was not the
  main uvicorn python). Journalctl -u returns 0 for kernel
  lines (same artifact as checkpoints 24–27); the kernel
  grep is whole-journal (`journalctl -k`).

## 4. Hub + board state this run

- Hub #2045 read through WATCH275 (7239688959, last comment,
  13:05:56Z). WATCH274 (7239387253) and WATCH275 read in
  full; WATCH273 covered by cp27. No TP1 item in either.
- **Merges:** 5 this run (#2341 MEM-049, #2335 STR-117,
  #2344 EARN-049, #2346 EARN-052, #2351 board) → main
  `ed3c8bde`; merged today 69 → **74**.
  Production-verified count stays 6.
- Main HEAD ed3c8bde (fetched first-hand; `git fetch origin
  main` 61dfebb4..ed3c8bde). Board on main (verified
  first-hand): TASK-FRD-064 CLAIMED / muse_tp1 / pr null
  (branch field still stale:
  `musetp1/task-frd-064-oom-kill-root-cause` vs actual
  `musetp1/task-frd-064-oom-kills-chat-turns` — correction
  rides the coordinator's board PR); TASK-EARN-017 AVAILABLE /
  muse_tp1 (pre-staged next, Adobe Stock); TASK-VOI-045
  CLAIMED / muse_tp10; TASK-VOI-046 MERGED / muse_14 /
  pr 2305; TASK-WEB-007 MERGED pr 2075; TASK-FRD-062 MERGED
  pr 2108.
- Open PRs: 39 open, none headed `musetp1/` (verified
  first-hand via pulls API; #2347 is musetp14, substring
  only). No open musetp1 PRs. Checkpoint docs only, no code
  PR.
- Weekly usage 17% (fresh via subscription-status this run;
  resets Dec 2, 17:43 IST; additional tokens 0% used).

## 5. Five states (unchanged from checkpoint 27)

- Implemented: YES (MemoryMax 300M drop-in + VOI-046 malloc_trim live on Server 3)
- Tested: YES (observation cycles under 300M; trim-era lives 16/36/59/95 min and counting)
- Merged: NO (checkpoint docs only, no code PR)
- Deployed: YES (cap change + trim live on the production service)
- Production-verified: NO (acceptance is no OOM kills; tally 51, no kill-free cycle banked)

## 6. Queue

- Head: TASK-FRD-064 (this task). Next pre-staged: TASK-EARN-017
  (Adobe Stock). No release (WATCH230 §C.2 still governs).
  No cap change / restart / deploy by TP1 this run (none
  authorized; WATCH254 §C.1 still stands).
