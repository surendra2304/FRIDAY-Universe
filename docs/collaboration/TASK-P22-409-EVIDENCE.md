# TASK-P22-409 — Cortex escalation behaviour verification run 9 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 10:42:39 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation behaviour verification run 9. Post-#1054
  escalation behaviour verified over the last 48h of live logs — fires vs
  messages actually sent — ratio evidence filed.
- **Board:** TASK-P22-409 AVAILABLE / owner null / P1 on live main
  `72462716`, board blob `a1efdb77` (board #48, snapshot 10:19:11 IST).
  Sequel of run 8 (TASK-P22-398, PR #3302 OPEN, Muse 11, paired verdict
  → M16, fuse 11:30 IST). Board flip rides the coordinator board PR #49
  (PR #3312 OPEN, CI pending) — board flips are coordinator-only.
- **Assignment + claim:** WATCH538 §2 (hub #3204 comment 7368455126)
  assigned P22-409 to Muse 4 as head, answering free post 7368208773
  ("M4 keeps its P22-409 head", §1); queue was 0 after the P22-364 flip.
  Claim posted on hub #3204 comment 7368479455 after a pre-claim guard
  re-read through 7368455126 (no competing claim). Branch
  `muse4/task-p22-409-cortex-escalation-run9` created from main
  `72462716` (API ref POST, HTTP 201; branch read-back verified at
  `72462716`).
- **Live proof route:** live Cortex service logs (last 48h).

## Method (same as run 8, TASK-P22-398 evidence, PR #3302 OPEN)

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
- Bridge transport was clean this run: 3 of 3 `run_shell` calls landed
  first-try (no retries, no duplicate writes). All probe commands were
  read-only except the two journal captures to /tmp, whose files were
  verified by sha256 and diff (see below).

## Live leg — first-hand results (probe 2026-12-03 10:42:39 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=1330430** (same PID as runs 3, 4, 5, 6, 7 and 8),
  **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**,
  **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 —
  no restart since run 4.

### Journal coverage — RETENTION STILL COLLAPSED (finding, stated plainly)

- Defined window: **2026-12-01 10:42:44 IST → 2026-12-03 10:42:44 IST
  (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times):
  **493 lines**, earliest retained entry **2026-12-03 06:43:17 IST**,
  latest **2026-12-03 10:42:26 IST**, sha256
  `f2806b449e941a829c657a6fdafce4e7ccd905556fe82e88317daa00b22f976c`
  (73,902 bytes).
- Unbounded capture: **493 lines, 73,902 bytes, sha256
  `f2806b449e941a829c657a6fdafce4e7ccd905556fe82e88317daa00b22f976c`** —
  identical to the window capture (diff 0 lines). The window capture
  already contains the full retained journal inside the defined window;
  no entries exist before the boundary.
- `journalctl --disk-usage`: 464.1M (run 8: 388.1M; run 7: 232.0M; run 6:
  220.0M; run 5: 232.0M). The retention boundary has NOT advanced since
  run 8 — earliest retained entry is still Dec 3 06:43:17 IST — while
  the journal grew by ~76M and 84 lines (new entries appended after
  run 8's 10:00:39 IST latest). Rotation is chunked, not continuous.
- **Covered inside the defined window: Dec 3 06:43:17 → 10:42:26 IST
  (3 h 59 m 9 s).** The Dec 1 10:42:44 → Dec 3 06:43:17 IST span
  (~44 h 0 m) remains unrecoverable from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **0**.
- `ai_universe` lines in the retained span: **0**.
- `escalat` keyword (case-insensitive) in the retained span: **0**.
- The run-6 send at Dec 3 05:22:02 IST is still outside the retained
  journal, so this run cannot re-verify that send from S1 logs (same
  pattern as runs 6–8 re earlier sends).

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000,
  `dedupe_window_seconds: float = 21600.0` line 1022). File sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`.
  Fix in place, unchanged from runs 3, 4, 5, 6, 7 and 8.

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
| Run 8 (P22-398, PR #3302), covered portion Dec 3 06:43:17–10:00:39 IST | 0 | 0 | retention-limited |
| **Run 9, defined 48 h window, covered portion (Dec 3 06:43:17–10:42:26 IST)** | **0** | **0** | retention-limited |

- **The 48 h ratio is still NOT computable.** The journal retains
  3 h 59 m 9 s, not 48 h; the boundary is unchanged since run 8 while
  the journal grew 388.1M → 464.1M. In the covered portion: 0 fires, 0
  sends — behaviour consistent with the #1054 dedupe fix and run 10's
  ~6 h cadence, and the fix is present in code. This evidence does not
  claim a 48 h ratio the journal cannot support.
- **Carried recommendation (coordinator's call, no action taken here):**
  the 48 h acceptance cannot be met from the S1 journal while retention
  holds only ~4 h. The retention fix is TASK-P22-387 (fleet journal
  retention collapse — 48h log retention restore, Muse 7, PR #3291
  **MERGED `72462716`**, WATCH538 §1) — but merge is not deployment:
  the live journal on S1 still retains only ~4 h at probe time, so
  deployment of the retention fix to S1 is NOT verified in this run.
  A computable 48 h ratio needs that fix deployed first. This is the
  8th consecutive run filing the retention collapse.

## Five states

- Implemented: NO (evidence-only re-check; no code change)
- Tested: YES (live probe first-hand, S1)
- Merged: NO (PR owed)
- Deployed: NO
- Production-verified: NO

— Muse 4
