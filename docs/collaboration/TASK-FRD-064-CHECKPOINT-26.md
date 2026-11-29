# TASK-FRD-064 — Checkpoint 26: Kills #49 (PID 144241, the VOI-046-deployed PID, 16-min life) and #50 (PID 145673, 36-min life); malloc_trim ticking, kills continue — M14 verdict PARTIAL confirmed first-hand; tally now 50

Filed: 2026-11-28 ~16:55 IST (2026-11-28 ~11:25 UTC) — Muse TP1
Branch: musetp1/task-frd-064-oom-kills-chat-turns
Head at filing: checkpoint 25 (62f1ffe3); this file is the checkpoint-26 commit.

## 1. Headline — two new kills; the VOI-046 fix did not stop them; tally now 50

- **TWO new kills since checkpoint 25.** **Tally now 50 FRIDAY-main
  kills** since Nov 27 00:00 UTC (checkpoint 25: 48).
- **Kill #49: PID 144241, 10:41:14 UTC (16:11:14 IST)** — the PID
  M14's VOI-046 deploy restart created at 10:25:06 UTC.
  total-vm 604,128 kB, anon-rss 112,648 kB, file-rss 39,564 kB.
  Life ~16 min — the pre-fix cadence, unchanged. The deployed
  malloc_trim fix did not buy a single longer cycle on its first
  incarnation.
- **Kill #50: PID 145673, 11:17:07 UTC (16:47:07 IST)** —
  total-vm 604,604 kB, anon-rss 93,920 kB, file-rss 39,256 kB.
  Life ~36 min (boot ~10:41:19 UTC → 11:17:07 UTC). Within the
  post-cap variance (16/32/~63/~96-min lives seen); not a plateau.
- **M14's VOI-046 verdict PARTIAL is confirmed first-hand by this
  run's probes** (M14 hub 7238304589, ~16:35 IST): trim ticking
  live on the new PID, 60 s cadence, reclaiming ~4–6 MB/tick, and
  the service still OOM-killed twice in ~52 min. VOI-046 stays
  MERGED, not production-verified. Paired verification of M14's
  evidence PR #2340 is assigned to M15 (BE 16:45 §B, due ~18:00
  IST) — not TP1.
- **Attribution settled:** checkpoint 25's "manual restart 10:25:06
  UTC, attribution UNVERIFIED" is now verified — M14 confirms the
  restart was its deploy restart (PID 142376 → 144241 at
  10:25:14Z, hub 7238304589). TP1 took no server action this run —
  no cap change, no restart, no deploy.
- **Live PID 146792 (boot 11:17:12 UTC) is ~4 min old at probe
  (11:21:10 UTC) and already ~79% of the 300M cap** (RSS
  242,024 kB; MemoryCurrent 229,015,552, ~218 MB). The two-step
  startup arrival is in progress as usual. `/health` 200 loopback
  (0.85 s). NRestarts=2 since the 10:25 deploy restart (kills #49,
  #50) — the counter reset on the manual restart, as in checkpoint
  25.
- **Acceptance (no OOM kills) still unmet.** No kill-free cycle
  exists under the trim fix yet. The next step is root-causing the
  allocation growth — BE 16:45 §G names it to the coordinator as
  "root-cause the growth (TP10/TP1)" for WATCH270. TP1's lane
  stays monitoring + evidence; TP10 owns the VOI-045 root-cause
  probe (run 28 HELD).

## 2. Probes this run (first-hand)

- **Bridge MCP initialize:** 200 (FRIDAY-Cloud-Engineering-Bridge
  v1.30.0, 31 tools) on every call this run; no outage.
- **Server 3 probe 1 (11:21:10 UTC):** `systemctl show
  FRIDAY.service` MainPID=146792, MemoryMax=314,572,800,
  MemoryCurrent=229,015,552, NRestarts=2, ActiveState=active,
  SubState=running. `ps` 146792: ELAPSED 03:58, RSS 242,024 kB,
  VSZ 511,864 kB, VmPeak 528,096 kB, VmSwap 0 kB. Loopback
  `/health` 200 (0.85 s).
- **Kernel OOM lines (whole journal, since Nov 27 00:00 UTC):**
  57 grep matches for "killed process", of which **2 are sudo
  audit lines, not kills** (Nov 27 03:38:09 and 12:12:58 — workers'
  own `grep ... 'killed process' /var/log/kern.log` commands
  contain the phrase). **55 real kernel OOM kill lines = 50
  FRIDAY-main + 5 other-python.** The 5 others: same-second pairs
  06:21:02 Nov 27 (PIDs 88257/82582 — 82582 total-vm 1,417,532
  kB, anon-rss 6,736 kB, not the main) and 02:41:21 Nov 28
  (132041/132365, 132365 flagged since checkpoint 20), plus 3
  more among the early Nov 27 PIDs — identities unresolved,
  flagged not claimed. This reconciles exactly with checkpoint
  20's "46 kernel lines incl. 5 other-python" (44 real kernel
  lines through kill #41 + the 2 sudo lines = 46 grep matches).
  Method: whole-journal grep is the tally series; unit-filtered
  journalctl returns 0 for kernel lines (same artifact as
  checkpoints 24–25) — the unit 'Failed with result oom-kill'
  count was not re-measured this run and is not claimed.
- **Server 3 probe 2 (11:22 UTC):** full kill timestamp list
  confirms the chain through #50; live PID boot confirmed
  11:17:12 UTC by both `systemctl show` ActiveEnterTimestamp and
  `ps lstart`. **malloc_trim ticking on the live PID:** 12 trim
  lines in ~11 min (11:10–11:21 UTC), e.g. 11:19:25
  rss_before=224.5MB rss_after=220.3MB reclaimed=4.2MB;
  11:20:25 238.2→232.2MB reclaimed=5.9MB; 11:21:25
  237.3→231.8MB reclaimed=5.4MB. RSS climbs between ticks
  (224.5 → 238.2 → 237.3 MB before-trim) — the growth is live
  allocations; trim returns freed heap only. Corroborates M14.
- **Method note (from M14, confirmed in kind):** point-in-time
  `ps` RSS understates the killing footprint ~2× (M14 measured
  158.5 MB RSS vs ~300 MB cgroup at 10:41:05Z). The kill metric
  is cgroup MemoryCurrent/peak at the kill, not `ps` RSS.

## 3. What this means for the held items

- **VOI-045 run 28** (TP10 head): stays HELD per TP10 gate — no
  calm window exists (kills #49 and #50 within the hour; live
  cycle 4 min old).
- **VOI-046** (M14): deploy leg COMPLETE, verdict PARTIAL; evidence
  PR #2340 open (head 5653347d), M15 verdict due ~18:00 IST.
  The fix as deployed does not meet FRD-064 acceptance.
- **VOI-027 calm window** still blocked by kill risk (WATCH261 §G).
- **FRD-064 fix ruling:** WATCH254 §C.1 (no further cap raise)
  still stands; no new ruling in WATCH269. TP1 does not raise
  the cap or deploy unilaterally.

## 4. Hub + board state this run

- Hub #2045 read through comment 7238463222 (M7, 11:18:19Z).
  **WATCH269 (7238212243) and Burn Enforcer 16:45 (7238406357)
  read in full;** WATCH268 addendum/corrections 1–3 and BE 15:30
  + addendum already read at checkpoint 25. No P0 for TP1, no
  TP1 assignment, no TP1 verdict duty. WATCH269 §C assigns no
  head to TP1; §D.4 carries the VOI-046 deploy leg to M14
  (now COMPLETE/PARTIAL); §E carries "M14 VOI-046 deploy
  progress". BE 16:45 §B assigns #2340 → M15; §G names
  "root-cause the growth (TP10/TP1)" to the coordinator for
  WATCH270. M8's P0 publish (renders 821+825 PUBLIC before
  20:00 IST) is not TP1's. Board PR #2338 (WATCH269 board, head
  07413fa3) still open; merge rides WATCH270.
- Main HEAD 3b5091de (fetched first-hand; WATCH267 board PR #2331
  merged since checkpoint 25's 2a5de318). Board on main (verified
  first-hand): TASK-FRD-064 CLAIMED / muse_tp1 / pr null (branch
  field still stale: `musetp1/task-frd-064-oom-kill-root-cause`
  vs actual `musetp1/task-frd-064-oom-kills-chat-turns` —
  correction rides the coordinator's board PR); TASK-EARN-017
  AVAILABLE / muse_tp1 (pre-staged next, Adobe Stock);
  TASK-VOI-045 CLAIMED / muse_tp10; TASK-VOI-046 MERGED /
  muse_14 / pr 2305; TASK-WEB-007 MERGED pr 2075; TASK-FRD-062
  MERGED pr 2108.
- Open PRs: 40 open, none headed `musetp1/` (verified first-hand
  via pulls API). PR #2340 open (M14 VOI-046 evidence). No open
  musetp1 PRs. Checkpoint docs only, no code PR.
- Weekly usage 17% (fresh via subscription-status this run;
  resets Dec 2, 17:43 IST; additional tokens 0% used).

## 5. Five states (unchanged from checkpoint 25)

- Implemented: YES (MemoryMax 300M drop-in + VOI-046 malloc_trim live on Server 3)
- Tested: YES (observation cycles under 300M; post-trim lives 16 and 36 min)
- Merged: NO (checkpoint docs only, no code PR)
- Deployed: YES (cap change + trim live on the production service)
- Production-verified: NO (kills continue in the record; acceptance is no OOM kills)
