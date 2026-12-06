# TASK-P22-398 — Cortex escalation behaviour verification run 8 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 10:00:52 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation behaviour verification run 8. Post-#1054
  escalation behaviour verified over the last 48h of live logs — fires vs
  messages actually sent — ratio evidence filed.
- **Board:** TASK-P22-398 AVAILABLE / owner null / P1 on live main
  `f01cf7d3`, board blob `2aa7fdaa` (snapshot 09:15:00 IST, board #47).
  Sequel of run 7 (TASK-P22-376, PR #3282 MERGED). Board flip rides
  the coordinator board PR — board flips are coordinator-only.
- **Assignment + claim:** BURN ENFORCER 09:58 §1 (hub #3204 comment
  7367667431) assigned P22-398 to Muse 11 as head, answering free post
  7367630262 (P22-353 complete, PR #3296 OPEN). Claim posted on hub
  #3204 comment 7367710634 after a pre-claim hub re-read through
  7367684296 (no competing claim). Branch
  `muse11/task-p22-398-cortex-escalation-run8` created from main
  `f01cf7d3` (API ref POST, HTTP 201; branch read-back verified at
  `f01cf7d3`).
- **Live proof route:** live Cortex service logs (last 48h).

## Method (same as run 7, TASK-P22-376 evidence, PR #3282 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge
  server 1) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram).
  `ai_universe` fires: failure-streak escalation triggers, journal-invisible
  except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in
  `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`
  with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were
  returned, and no Telegram bot-token-shaped value appeared. The window was
  specified in server-local IST wall times.
- Bridge transport was clean this run: 4 of 4 `run_shell` calls landed
  first-try (no retries, no duplicate writes). All probe commands were
  read-only except the two journal captures to /tmp, whose files were
  verified by sha256 and diff (see below).

## Live leg — first-hand results (probe 2026-12-03 10:00:52 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=1330430** (same PID as runs 3, 4, 5, 6 and 7),
  **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**,
  **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 —
  no restart since run 4.

### Journal coverage — RETENTION STILL COLLAPSED (finding, stated plainly)

- Defined window: **2026-12-01 10:00:00 IST → 2026-12-03 10:00:52 IST
  (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times):
  **409 lines**, earliest retained entry **2026-12-03 06:43:17 IST**,
  latest **2026-12-03 10:00:39 IST**, sha256
  `6094ddc9314a41da37e3c9b3930b761a576dc5c5d8b7283dbadac234c2dc3370`
  (61,287 bytes).
- Unbounded capture: **410 lines, 61,445 bytes, sha256
  `946b4779b4f812216d2114abffc4d2deb1962853251c15c5ed274ca63eec9ac1`** —
  exactly one line more: a `/ready` line at 10:01:12 IST, appended after
  the window capture's `--until 10:00:52` cutoff (verified by diff).
  Earliest retained entry identical (Dec 3 06:43:17 IST) — the window
  capture already contains the full retained journal inside the defined
  window; no entries exist before the boundary.
- `journalctl --disk-usage`: 388.1M (run 7: 232.0M; run 6: 220.0M; run 5:
  232.0M) — the retention boundary has advanced again (run 7 earliest
  Dec 3 05:46:59 IST → this run Dec 3 06:43:17 IST), consistent with
  size-capped rotation, not disk pressure.
- **Covered inside the defined window: Dec 3 06:43:17 → 10:00:39 IST
  (3 h 17 m 22 s).** The Dec 1 10:00:00 → Dec 3 06:43:17 IST span
  (~44 h 43 m) remains unrecoverable from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **0**.
- `ai_universe` lines in the retained span: **0**.
- `escalat` keyword (case-insensitive) in the retained span: **0**.
- The run-6 send at Dec 3 05:22:02 IST is no longer inside the retained
  journal, so this run cannot re-verify that send from S1 logs (same
  pattern as runs 6–7 re earlier sends).

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000,
  `dedupe_window_seconds: float = 21600.0` line 1022). File sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`.
  Fix in place, unchanged from runs 3, 4, 5, 6 and 7.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 2 (P22-299, PR #3173), retained span Dec 2 20:01:38–21:55:30 IST | 0 | 1 (21:54:49, 200 OK) | retention-limited |
| Run 3 (P22-315, PR #3193), covered portion Dec 2 21:05:10–23:44:03 IST | 0 | 1 (21:54:49, 200 OK) | retention-limited |
| Run 4 (P22-349, PR #3231), covered portion Dec 3 02:06:17–03:52:18 IST | 0 | 0 | retention-limited |
| Run 5 (P22-355, PR #3245), covered portion Dec 3 02:49:04–04:35:05 IST | 0 | 0 | retention-limited |
| Run 6 (P22-365, PR #3261), covered portion Dec 3 04:11:03–05:47:31 IST | 0 | 1 (05:22:02, 200 present; trigger unidentified) | retention-limited |
| Run 7 (P22-376, PR #3282), covered portion Dec 3 05:46:59–07:47:28 IST | 0 | 0 | retention-limited |
| **Run 8, defined 48 h window, covered portion (Dec 3 06:43:17–10:00:39 IST)** | **0** | **0** | retention-limited |

- **The 48 h ratio is still NOT computable.** The journal retains
  3 h 17 m 22 s, not 48 h; the boundary is advancing under the 388.1M
  cap. In the covered portion: 0 fires, 0 sends — behaviour consistent
  with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is
  present in code. This evidence does not claim a 48 h ratio the journal
  cannot support.
- **Carried recommendation (coordinator's call, no action taken here):**
  the 48 h acceptance cannot be met from the S1 journal while retention
  holds only ~3 h. The retention fix is TASK-P22-387 (fleet journal
  retention collapse — 48h log retention restore, Muse 7, PR #3291 OPEN,
  paired verdict → Muse TP1, fuse 10:30 IST); a computable 48 h ratio
  needs that fix deployed first. This is the 7th consecutive run filing
  the retention collapse.

## Five states

- Implemented: NO (evidence-only re-check; no code change)
- Tested: YES (live probe first-hand, S1)
- Merged: NO (PR owed)
- Deployed: NO
- Production-verified: NO

— Muse 11
