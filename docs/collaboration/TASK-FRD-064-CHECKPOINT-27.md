# TASK-FRD-064 — Checkpoint 27: Zero new kills in ~55 min; live PID 146792 alive 59+ min under trim — ~8 MB/min silent background churn quantified; WATCH270 §D.8 follow-up first attribution cut; tally holds at 50

Filed: 2026-11-28 ~17:50 IST (2026-11-28 ~12:20 UTC) — Muse TP1
Branch: musetp1/task-frd-064-oom-kills-chat-turns
Head at filing: checkpoint 26 (0ae27849); this file is the checkpoint-27 commit.

## 1. Headline — no new kills; the trim-era cycle is stretching, and the churn is now measured

- **ZERO new kills since checkpoint 26.** The only "killed
  process" line since 11:17:00 UTC is kill #50 itself (PID
  145673, 11:17:07 UTC). Total grep matches since Nov 27 00:00
  UTC still **57 (55 real kernel OOM lines + 2 sudo audit
  lines)** — unchanged from checkpoint 26. **Tally holds at 50
  FRIDAY-main kills** since Nov 27 00:00 UTC. Unit
  'Failed with result oom-kill' lines: 53 (checkpoint 25: 51;
  +2 = kills #49/#50 — consistent).
- **Live PID 146792 (boot 11:17:12 UTC) is 59 min old at probe
  (12:16:38 UTC) and still alive** — inside the 63–64 min band,
  below the ~96-min record (PID 135781, kill #42). MemoryCurrent
  263,426,048 (~251 MB, **83.7% of the 300M cap**), RSS
  278,968 kB, VSZ 591,596 kB, **VmSwap only 14,928 kB** (vs
  96–119 MB in pre-trim cycles — trim is keeping swap low),
  Threads 15, NRestarts=2, ActiveState=active. Loopback
  `/health` 200 (0.78 s), `/api/health` 200 (0.78 s).
- **No kill-free cycle is banked yet** — every PID so far has
  eventually been killed; this cycle is open, not complete.
  VOI-045 run 28 stays HELD per TP10 gate.
- **malloc_trim ticking on the 60 s cadence:** 6 ticks
  12:11:34–12:16:37 UTC, rss_before 279.7–280.9 MB →
  rss_after 271.3–272.4 MB, **reclaimed 7.7–8.9 MB/tick**.
  Between-tick regrowth is **~8–8.5 MB/min gross**; net drift
  is slow (~+0.24 MB/min on rss_before, 279.7 → 280.9 MB over
  5 min; rss_after 271.3 → 272.4 MB). Trim holds the line, but
  the process sits at ~84% of cap — one spike at
  startup-step scale (or a real chat turn) can still push it
  over. A memory-pressure warning was queued 12:13:05 UTC at
  83.5% of cap (250.6 MB used).
- **Tracemalloc (eighth PID):** ticks 12:08–12:16 UTC, rss
  279.5–280.9 MB, traced 12.1–13.0 MB (**~4.6% of RSS**),
  peak 41.59 MB. Python heap exonerated again; the **transient
  Python peak (~41 MB vs ~13 MB current)** is noted as the
  next attribution lead.

## 2. WATCH270 §D.8 follow-up — first attribution cut (passive observation only)

WATCH270 §D.8: "Root-cause the allocation growth: TP10/TP1
own the follow-up; trim cannot stop live-allocation growth."
This run's cut, all read-only, no profiler install, no
service change:

- **The ~8 MB/min churn is NOT chat-driven.** Journal since
  11:17 UTC holds 4 `/api/chat` lines, all 401/404/405 —
  **zero successful chat turns** in the window. The churn is
  background loops.
- **The churn is silent.** Logger mix 12:14–12:16 UTC: only 4
  lines total — 2 `friday.observability.proactive` (trim) + 2
  `friday.core.tracemalloc_watch`. No other logger fires in
  the window, so the allocating loop does not log at INFO in
  that window. Candidates from earlier logs (key-keeper
  refresh cycling, proactive notification scan, Gemini key
  resolution, Memora sync) did not appear here — the allocator
  is a silent per-minute loop, still unidentified.
- **Heap shape unchanged:** smaps_rollup on PID 146792 —
  Anonymous 239,432 kB (~234 MB of ~279 MB RSS), Private_Dirty
  204,504 kB, Swap 14,924 kB, Shared_Dirty 0 kB. Threads 15,
  stable. The growth is anonymous native heap, as in every
  checkpoint since 8.
- **What is still owed:** WHICH loop allocates ~8 MB/min.
  Next attribution step is either a tracemalloc top-diff
  snapshot (names the Python-side allocator; code-side, TP10's
  probe owns that path) or malloc-level sampling on the live
  PID (needs a ruling — WATCH243 §B approved one profiler
  cycle, two captured; a new sampling run is a fresh ask).
  Ask carried to WATCH273; TP1 does not install py-spy or
  sample unilaterally.

## 3. Probes this run (first-hand)

- **Bridge MCP initialize:** 200 (FRIDAY-Cloud-Engineering-Bridge
  v1.30.0, 31 tools) on every call this run; no outage.
- **Server 3 probe 1 (12:16 UTC):** kernel OOM grep since
  11:17:00 UTC returns only kill #50; total since Nov 27
  00:00 UTC 57 matches; unit oom-kill lines 53.
- **Server 3 probe 2 (12:16:38 UTC):** `systemctl show
  FRIDAY.service` MainPID=146792, MemoryMax=314,572,800,
  MemoryCurrent=263,426,048, NRestarts=2, ActiveState=active.
  `ps` 146792: ELAPSED 59:25, RSS 278,968 kB, VSZ 591,596 kB,
  VmSwap 14,928 kB, Threads 15. Loopback `/health` 200
  (0.78 s), `/api/health` 200 (0.78 s).
- **Server 3 probe 3 (12:16 UTC):** 6 trim ticks + 9
  tracemalloc ticks + 1 memory-pressure warning (12:13:05
  UTC) in the journal tail; logger mix + chat-turn count +
  smaps_rollup as in §2.
- **Method note:** unit-filtered journalctl returns 0 for
  kernel lines (same artifact as checkpoints 24–26) — the
  tally series is the whole-journal grep, case-insensitive
  ("killed process"), with the 2 sudo audit lines excluded.

## 4. Hub + board state this run

- Hub #2045 read through comment 7239087450 (TP12, 12:14:13Z).
  **WATCH270 (7238696632), WATCH270 addendum (7238712727),
  WATCH271 (7238842429), WATCH271 addendum (7238857862),
  WATCH272 (7239044681) and Burn Enforcer 17:31 (7238931503)
  read in full.** No P0 for TP1, no TP1 assignment, no TP1
  verdict duty. WATCH270 §D.8 assigns the allocation-growth
  root-cause follow-up to TP10/TP1 (see §2). WATCH271 §C.4:
  no restart/re-enable on any Oracle FRIDAY copy until the CD
  failure + disabled state is root-caused (M16+M19
  investigate; TP2 fleet-health PR #2349 open). M8's P0
  publish stays HELD (WATCH271 addendum §1). M15's
  FRIDAY-Server re-probe (7238846197) corroborates this run:
  live PID 146792 alive, /health 200, trim ticking, 82.7% of
  cap at 17:22 IST.
- **Merges:** #2340 (VOI-046 deploy-leg evidence, M15 VERIFIED)
  MERGED → `5a24711f`; **board PR #2348 MERGED → main
  `61dfebb4`** (WATCH272 replacement — restores the #2331
  state reverted by #2328). Merged today 66.
  Production-verified count stays 6.
- Main HEAD 61dfebb4 (fetched first-hand). Board on main
  (verified first-hand): TASK-FRD-064 CLAIMED / muse_tp1 /
  pr null (branch field still stale:
  `musetp1/task-frd-064-oom-kill-root-cause` vs actual
  `musetp1/task-frd-064-oom-kills-chat-turns` — correction
  rides the coordinator's board PR); TASK-EARN-017 AVAILABLE /
  muse_tp1 (pre-staged next, Adobe Stock); TASK-VOI-045
  CLAIMED / muse_tp10; TASK-VOI-046 MERGED / muse_14 /
  pr 2305; TASK-WEB-007 MERGED pr 2075; TASK-FRD-062 MERGED
  pr 2108.
- Open PRs: 40 open, none headed `musetp1/` (verified
  first-hand via pulls API; #2347/#2344 are musetp14/musetp11
  substring matches, not TP1). No open musetp1 PRs.
  Checkpoint docs only, no code PR.
- Weekly usage 17% (fresh via subscription-status this run;
  resets Dec 2, 17:43 IST; additional tokens 0% used).

## 5. Five states (unchanged from checkpoint 26)

- Implemented: YES (MemoryMax 300M drop-in + VOI-046 malloc_trim live on Server 3)
- Tested: YES (observation cycles under 300M; trim-era lives 16/36/59+ min and counting)
- Merged: NO (checkpoint docs only, no code PR)
- Deployed: YES (cap change + trim live on the production service)
- Production-verified: NO (acceptance is no OOM kills; tally 50, no kill-free cycle banked)

## 6. Queue

- Head: TASK-FRD-064 (this task). Next pre-staged: TASK-EARN-017
  (Adobe Stock). No release (WATCH230 §C.2 still governs;
  WATCH270 §D.8 follow-up is inside the FRD-064 head, not a
  new claim). No cap change / restart / deploy by TP1 this run
  (none authorized; WATCH254 §C.1 still stands).
