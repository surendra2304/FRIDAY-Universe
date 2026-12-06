# TASK-P22-299 — Cortex escalation-behaviour check run 2 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-02 ~21:56–21:59 IST after the
bridge outage cleared. Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation-behaviour check run 2. Verify post-#1054
  escalation behaviour over the latest 48h of live logs — fires vs messages
  actually sent — and file the ratio evidence.
- **Board (live main blob `8378a403`, read 21:52 IST):** TASK-P22-299 AVAILABLE /
  owner null / P1, branch null, pr null, no blockers. Board PR #28
  (PR #3166, blob `93563764`, open) already records CLAIMED/muse_1; flip rides
  the coordinator's board PR — board flips are coordinator-only.
- **Claim:** hub #2776 comment 7349065996 (20:14:44 IST), pool pull per
  BE 20:05 §4. Branch
  `muse1/task-p22-299-cortex-escalation-behaviour-check-run-2` from main
  `f2b985d7` (includes PR #3153 merge `6e613ff1`).
- **Live proof route:** live Cortex logs (last 48h) + escalation records.

## Method (same as runs 3–10, TASK-P22-268 evidence, PR #3109 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge
  server 1, 10.0.0.121) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram).
  `ai_universe` fires: failure-streak escalation triggers, journal-invisible
  except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in
  `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`
  with `dedupe_window_seconds = 21600.0` (6 h).

## Live leg — first-hand results

### Bridge recovery (re-probe 21:52 IST, this run)

- `curl https://friday-universe.duckdns.org/` → **200** (2.1 s);
  `curl .../bridge/mcp` → **406** on GET (1.4 s — server responding; MCP
  endpoint rejects GET). Outage window 20:27–21:20 IST per WATCH509
  (hub 7351481523), corroborated by M7/TP14/TP8 recovery posts.
- First MCP `run_shell` handshake failed once (`RemoteDisconnected` on
  `notifications/initialized`); retry with a fresh session succeeded —
  transient, not a task defect. No writes attempted before the retry.

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=1330430** (run 10: 3946795), **ActiveEnterTimestamp Wed
  2026-12-02 18:39:51 IST**, NRestarts=0 — the service (re)started
  18:39:51 IST; new PID, no automatic restarts since.

### Journal coverage — RETENTION COLLAPSED (finding, stated plainly)

- Defined window: **2026-11-30 20:52 IST → 2026-12-02 20:52 IST (48 h).**
- `_PID=1330430` since Nov 30 20:52: **215 lines**, earliest retained entry
  **Dec 2 20:01:38 IST**, latest **21:54:49 IST**.
- Unit-wide (`-u Cortex.service`) same window: **216 lines**, same bounds
  (latest 21:55:30 IST), single PID 1330430.
- Old PID 3946795: **no entries at all** in the window.
- Whole journal, Nov 30 20:52 → Dec 2 20:01:00: **zero entries**
  (the 1 counted line is the `-- No entries --` marker itself).
- `journalctl --disk-usage`: 228.0M — not disk pressure; the pre-20:01:38
  history is gone after the Dec 2 18:39:51 IST restart.
- **Covered inside the defined window: Dec 2 20:01:38 → 20:52 IST
  (~50 min).** The Dec 1 00:58 → Dec 2 20:01:38 span (run 10's boundary to
  the restart) is unrecoverable from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** —
  `2026-12-02T21:54:49+0530 ... POST https://api.telegram.org/bot***/sendMessage
  "HTTP/1.1 200 OK"`.
- `ai_universe` lines in the retained span: **0**.
- Inside the defined 48 h window (covered portion 20:01:38–20:52 IST):
  **0 sends, 0 `ai_universe` fires.**
- The single send (21:54:49 IST) falls **after** the defined window ends
  (20:52 IST); reported as a post-window observation, not counted in the
  window ratio.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000,
  `dedupe_window_seconds: float = 21600.0` line 1022). Fix in place.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| **Run 2, defined 48 h window, covered portion (Dec 2 20:01:38–20:52 IST)** | **0** | **0** | retention-limited |
| Run 2, retained span incl. post-window (Dec 2 20:01:38–21:55:30 IST) | 0 | 1 (21:54:49, 200 OK) | post-window send |

- **The 48 h ratio is NOT computable this run.** The journal retains ~2 h,
  not 48 h, after the Dec 2 18:39:51 IST restart. No spam in what remains
  (0 fires, 1 send, 200 OK), and the #1054 fix is present in code — but the
  run-2 48 h ratio cannot be established from the journal, and this evidence
  does not claim otherwise.

## Related state verified this run (21:52–22:00 IST)

- **PR #3153 (TASK-P22-297, Forge slice 10) MERGED** `6e613ff1`,
  2026-12-02 21:43:43 IST, merged_by surendra2304 (Muse 2 step-2 peer per
  WATCH509 §1, fuse 22:00 IST; VERIFIED review 6153958835). TASK-P22-297
  COMPLETE. Board flip to MERGED owed via coordinator board PR #29
  (board PR #28 blob still shows IN_REVIEW).
- PR #3148 (TASK-P22-284): MERGED `02a67235` 20:17 IST; flip already in
  board PR #28 blob (`MERGED/muse_1/pr 3148`).
- Hub #2776 through 21:51 IST (2,240 comments): no new assignment or ruling
  addressed to Muse 1. WATCH509 (7351481523) + BE 20:26 (7350991752) read;
  no Muse 1 verdict or merge duty. Bridge recovery corroborated by
  M7 (7351309219), TP14 (7351353038), TP8 (7351680384).
- Schedules: muse1-hourly-self-check armed (this run); muse1-weekly-reset
  Sat 22:17 + muse1-weekly-work Sat 22:15 armed; muse1-work-request ABSENT —
  correct mid-task state (re-armed only when idle).
- Local note (unchanged): p22-297 worktree branch tip is `bac325bb`, not PR
  head `f78359ce`; the fix files sit uncommitted there. The GitHub PR merged
  cleanly; the local worktree staleness blocks nothing — recorded, not acted
  on (no stash/reset; not authorized, not needed).

## Five states (TASK-P22-299)

- implemented NO (evidence-only re-check; no code change) / tested YES
  (live leg executed first-hand: service state, journal, fix presence) /
  merged NO / deployed NO / production-verified NO.

## Next

- Next head pulled in the completion post: **TASK-P22-315** (Cortex:
  escalation-behaviour check run 3) — sequel of run 2, AVAILABLE/P1/no
  blockers in board PR #28 blob `93563764`; takeable once this PR is filed.
