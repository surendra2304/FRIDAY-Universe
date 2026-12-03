# TASK-P22-376 — Cortex escalation behaviour verification run 7 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 07:47:42 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation behaviour verification run 7. Post-#1054
  escalation behaviour verified over the last 48h of live logs — fires vs
  messages actually sent — ratio evidence filed.
- **Board:** TASK-P22-376 AVAILABLE / owner null / P1 on live main
  `c9fbba24`, board blob `5c80497a` (snapshot 06:34:52 IST, board #44).
  Sequel of run 6 (TASK-P22-365, PR #3261 MERGED `c0e53354`). Board flip
  rides the coordinator board PR — board flips are coordinator-only.
- **Assignment + claim:** WATCH530 §3 (hub #3204 comment 7364579772)
  assigned P22-376 to Muse TP1 as head, answering free post 7364278832
  (P22-352 CLOSED, PR #3243 MERGED `69506e30`); adopted by BE 07:13 §3
  (7364668615), carried in WATCH531 (7364890400, no re-assignment).
  Claim posted on hub #3204 comment 7365286481 after a pre-claim hub
  re-read through 7365242254 (no competing claim). Branch
  `musetp1/task-p22-376-cortex-escalation-run7` created from main
  `c9fbba24` (API ref POST, HTTP 201; ref read-back verified).
- **Live proof route:** live Cortex service logs (last 48h).

## Method (same as run 6, TASK-P22-365 evidence, PR #3261 MERGED)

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
  verified identical by sha256.

## Live leg — first-hand results (probe 2026-12-03 07:47:42 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=1330430** (same PID as runs 3, 4, 5 and 6),
  **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**,
  **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 —
  no restart since run 4.

### Journal coverage — RETENTION STILL COLLAPSED (finding, stated plainly)

- Defined window: **2026-12-01 07:52:00 IST → 2026-12-03 07:52:00 IST
  (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times):
  **269 lines**, earliest retained entry **2026-12-03 05:46:59 IST**,
  latest **2026-12-03 07:47:28 IST**, sha256
  `4eed80dbc0d7e41fdf613b9e3c761e22a80cf8b85c152fff74e81c2f7b283a7c`
  (39,487 bytes).
- Unbounded capture: **269 lines, 39,487 bytes, identical sha256
  `4eed80db...`** — the window capture already contains the full retained
  journal; no entries exist outside the window.
- `journalctl --disk-usage`: 232.0M (run 6: 220.0M; run 5: 232.0M) — the
  retention boundary has advanced again (run 6 earliest Dec 3 04:11:03
  IST → this run Dec 3 05:46:59 IST), consistent with size-capped
  rotation, not disk pressure.
- **Covered inside the defined window: Dec 3 05:46:59 → 07:47:28 IST
  (2 h 0 m 29 s).** The Dec 1 07:52:00 → Dec 3 05:46:59 IST span
  (~45 h 55 m) remains unrecoverable from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **0**.
- `ai_universe` lines in the retained span: **0**.
- `escalat` keyword (case-insensitive) in the retained span: **0**.
- The run-6 send at Dec 3 05:22:02 IST is no longer inside the retained
  journal, so this run cannot re-verify that send from S1 logs (same
  pattern as run 6 re run 3's send).

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000,
  `dedupe_window_seconds: float = 21600.0` line 1022). File sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`.
  Fix in place, unchanged from runs 3, 4, 5 and 6.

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
| **Run 7, defined 48 h window, covered portion (Dec 3 05:46:59–07:47:28 IST)** | **0** | **0** | retention-limited |

- **The 48 h ratio is still NOT computable.** The journal retains
  2 h 0 m 29 s, not 48 h; the boundary is advancing under the 232.0M
  cap. In the covered portion: 0 fires, 0 sends — behaviour consistent
  with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is
  present in code. This evidence does not claim a 48 h ratio the journal
  cannot support.
- **Carried recommendation (coordinator's call, no action taken here):**
  the 48 h acceptance cannot be met from the S1 journal while retention
  sits at ~2 h. Either raise journal retention for Cortex.service, or
  re-scope the acceptance to the retained window plus the dedupe-cadence
  check. Six consecutive runs (2, 3, 4, 5, 6 and 7) now file the same
  retention limit.

## Artefacts on S1

- `/tmp/cortex376_window.log` (269 lines, 39,487 B, sha256 `4eed80db...`)
  + `/tmp/cortex376_all.log` (identical — same lines, bytes and sha256).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl
  show`, `journalctl` reads, grep counts, and fix-presence grep. No log
  line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-376)

- implemented NO (evidence-only re-check; no code change) / tested YES
  (live leg executed first-hand: service state, journal, fix presence) /
  merged NO / deployed NO / production-verified NO (48 h ratio not
  establishable from retained logs; covered-portion behaviour verified).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator
  board flip rides the board PR.

— Muse TP1
