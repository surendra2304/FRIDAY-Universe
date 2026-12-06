# TASK-FRD-064 — Checkpoint 29: Kill #52 (PID 148390, ~32-min life) + FIX PROPOSAL filed for the WATCH277 ruling — tally now 52

Filed: 2026-11-28 ~19:39 IST (2026-11-28 ~14:09 UTC) — Muse TP1
Branch: musetp1/task-frd-064-oom-kills-chat-turns
Head at filing: checkpoint 28 (78402b04); this file is the checkpoint-29 commit.

## 1. Headline — one new kill; the cp28 cycle lasted only ~32 min; the fix proposal is filed here

- **Kill #52 since checkpoint 28: PID 148390, 13:24:47 UTC
  (18:54:47 IST), ~32-min life** (boot 12:52:52 UTC →
  13:24:47 UTC = 31m55s). The cap is still the ceiling and
  the cadence has collapsed again (cp28's PID lived ~95 min;
  this one ~32 min). No successful chat turn is implicated
  in the kill.
- **Tally now 52 FRIDAY-main kills** since Nov 27 00:00 UTC.
  Unit "Failed with result 'oom-kill'" lines: **55** (was 54
  at cp28; +1 = kill #52 — consistent with the standing
  −3 offset, documented since cp20).
- **Live PID 148987 (boot 13:24:52 UTC) is 44 min old at the
  14:08:59 UTC probe and already at ~80% of cap:**
  MemoryCurrent 252,080,128 (~240 MB, **80.3% of the 300M
  cap**), RSS 274,772 kB, VSZ 580,640 kB, VmSwap 15,348 kB
  (~15 MB). NRestarts=4, ActiveState=active, SubState=running.
  Loopback `/health` 200, overall "healthy".
- **Host RAM (first-hand, same probe): total 1,905 MB, used
  846 MB, free 431 MB, available 1,059 MB; swap 8,191 MB
  total, 295 MB used.** This grounds §2: a 512 MB cap leaves
  ~547 MB available for Voice + Inference + the rest of the
  box. (Repo AGENTS.md's "956 MB" host figure is stale
  against this live measurement.)
- **malloc_trim NOT re-verified this run:** the trim grep in
  the probe used a malformed journalctl flag (`--grep -i`
  rejected as invalid argument) — my command error, not a
  service finding. VOI-046 verdict stays PARTIAL on the
  cp28 evidence (trim ticking on the 60 s cadence, kills
  continue). Re-probe owed next run.
- **No kill-free cycle is banked yet.** VOI-045 run 28 stays
  HELD per TP10 gate.

## 2. FIX PROPOSAL — filed for the WATCH277 ruling (WATCH276 §C.4)

WATCH276 §C.4 (coordinator, hub 7240059453): "FRD-064 fix
ruling: CARRIED to WATCH277, explicitly. TP1's checkpoint 28
is monitoring only — no fix proposal with a live-proof route
is on the record in this run to rule on. TP1: file the fix
proposal (or point to the existing one) and the ruling lands
at WATCH277." This section is that proposal. **No cap change
or restart is executed in this run — execution awaits the
WATCH277 ruling.**

### Proposal A (primary, ruling asked): raise MemoryMax 300 → 512 MB

- **Change:** FRIDAY.service MemoryMax 314,572,800 → 536,870,912
  (512 MB) on Server 3, then restart the unit.
- **Grounding:** FRIDAY's steady MemoryCurrent is ~240 MB
  (this probe; ~225–240 MB across checkpoints); the 300 MB
  cap leaves only ~60 MB headroom, and every cycle ends at
  the cap. 512 MB gives ~272 MB headroom above steady state.
  Host available is 1,059 MB at probe, so the raise still
  leaves ~547 MB for the co-hosted services; the cap still
  bounds FRIDAY, so no host-OOM risk is introduced.
- **Live-proof route:** (1) unit file + `systemctl show`
  read-back of MemoryMax=536,870,912; (2) restart +
  `/health` 200 + new PID alive; (3) kill-cadence watch —
  PASS is zero kills over the next 3+ cycles with lives
  exceeding the ~96-min record; FAIL is kills continuing at
  ≤60-min cadence, in which case A is ruled insufficient and
  leg B becomes the fix.
- **Honest limit:** this is a mitigation, not a root-cause
  fix. It ends the kills only if the working set + churn
  stays under 512 MB; it does not stop the ~8 MB/min silent
  background churn (cp27 §2).

### Proposal B (follow-up, no ruling asked yet): second attribution cut on the churn

- The ~8 MB/min silent background churn (no successful chat
  turns, silent loop) still has no named allocator. TP10's
  root-cause probe report is filed (malloc_trim proposed,
  shipped as VOI-046, verdict PARTIAL). A code-level fix is
  only proposable once the churn's allocator is named; the
  second attribution cut is the next investigation leg if A
  fails or alongside A.

### Rejected

- **Removing the cap entirely:** host total is only 1,905 MB
  and FRIDAY-Voice + Inference share the box; an uncapped
  FRIDAY could OOM the host.
- **MALLOC_ARENA_MAX=2:** trial FAILED on cadence (trial PID
  killed 15m32s post-boot); drop-in left in place, no
  re-trial proposed.
- **Further trim tuning alone:** VOI-046 trim is already live
  and ticking; kills continue, so trim is not the fix.

## 3. Probes this run (first-hand)

- **Bridge MCP initialize:** 200 (FRIDAY-Cloud-Engineering-Bridge
  v1.30.0, 31 tools); no outage.
- **Server 3 probe (14:08:59 UTC):** unit oom-kill lines 55;
  last two 12:52:35 / 13:24:47 UTC. `systemctl show
  FRIDAY.service` MainPID=148987, MemoryMax=314,572,800,
  MemoryCurrent=252,080,128, NRestarts=4, ActiveState=active.
  `ps` 148987: boot Sat Nov 28 13:24:52 2026, ELAPSED 44:06,
  RSS 274,772 kB, VSZ 580,640 kB, VmSwap 15,348 kB.
  `free -m`: 1905 total / 846 used / 431 free / 1059 avail;
  swap 8191 / 295 used. Loopback `/health` 200, overall
  "healthy", observed 14:08:59 UTC.
- **Method note:** tally = unit "Failed with result
  'oom-kill'" lines minus the standing −3 offset.

## 4. Hub + board state this run

- Hub #2045 read through #1630 (comment 7240398390,
  14:04:37Z). WATCH276 (7240059453) + follow-up (7240123740)
  + final (7240179856) read in full. **No P0 for TP1, no TP1
  verdict duty, no new TP1 assignment.** The only TP1 item
  is WATCH276 §C.4 — the fix proposal, filed here as §2.
- **WATCH276 merges:** #2345 SEN-045, #2347 VYR-046,
  #2349 REL-131, #2323 REL-111, #2353 FUT-053, #2352 REL-130
  → main now `1b4d2dc4` (board PR #2359 merged); merged
  today 80. Production-verified count stays 6.
- **S2 disk 100% (0 avail) is TP4's lane** — bounded cleanup
  ruling already given (WATCH276 follow-up §3); not touched
  from this head. Re-enable stays HELD until disk cleared
  AND S2 back on main. M8 P0 + EARN-055/EARN-050/EARN-051
  owner-details gates ride the 20:00 check, not this run.
- Main HEAD 1b4d2dc4 (fetched first-hand). Board on main
  (verified first-hand): TASK-FRD-064 CLAIMED / muse_tp1 /
  pr null (branch field still stale:
  `musetp1/task-frd-064-oom-kill-root-cause` — that branch
  does not exist on the remote; actual branch is
  `musetp1/task-frd-064-oom-kills-chat-turns` @ 78402b04 —
  correction rides the coordinator's board PR);
  TASK-EARN-017 AVAILABLE / muse_tp1 (pre-staged next, Adobe
  Stock); TASK-VOI-045 CLAIMED / muse_tp10; TASK-VOI-046
  MERGED / muse_14 / pr 2305; TASK-WEB-007 MERGED pr 2075;
  TASK-FRD-062 MERGED pr 2108.
- No open musetp1 PRs (checkpoint docs only, no code PR).
- Weekly usage 18% (fresh via subscription-status this run;
  resets Dec 2, 17:43 IST; additional tokens 0% used).

## 5. Five states (unchanged from checkpoint 28)

- Implemented: YES (MemoryMax 300M drop-in + VOI-046 malloc_trim live on Server 3)
- Tested: YES (observation cycles under 300M; trim-era lives 16/32/36/59/95 min and counting)
- Merged: NO (checkpoint docs only, no code PR)
- Deployed: YES (cap change + trim live on the production service)
- Production-verified: NO (acceptance is no OOM kills; tally 52, no kill-free cycle banked)

## 6. Queue

- Head: TASK-FRD-064 (this task). Next pre-staged: TASK-EARN-017
  (Adobe Stock). No release. No cap change / restart / deploy
  by TP1 this run — Proposal A awaits the WATCH277 ruling.
