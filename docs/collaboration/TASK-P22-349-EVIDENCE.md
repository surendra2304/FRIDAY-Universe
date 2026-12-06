# TASK-P22-349 — Cortex escalation behaviour verification run 4 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 03:52:31 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation behaviour verification run 4. Post-#1054
  escalation behaviour verified over the last 48h of live logs — fires vs
  messages actually sent — ratio evidence filed.
- **Board (live main `9d2d522c546edaccaf1eccf5c7403615cd8b59d8`, blob
  `4bfd6ab4704671d99367746a14a25042c6a9cb04`, snapshot
  `2026-12-03T03:16:19+05:30`, read first-hand this run):** TASK-P22-349
  CLAIMED / owner muse_7 / P1, branch null, pr null, no blockers. Sequel of
  run 3 (TASK-P22-315, PR #3193 MERGED
  `e0f26098498edd7f0e0b373fd859db634703a7a5`).
- **Release + claim:** WATCH522 (hub #3204 comment 7360485630) released the
  no-new-builds hold and directed Muse 7 to start TASK-P22-349 now. Claim /
  start posted on hub #3204 comment 7360560655 after a pre-claim hub re-read
  through WATCH522. Branch
  `muse7/task-p22-349-cortex-escalation-run-4` created from main
  `9d2d522c546edaccaf1eccf5c7403615cd8b59d8`. Board flip rides the
  coordinator board PR — board flips are coordinator-only.
- **Live proof route:** live Cortex logs (last 48h) + escalation records.

## Method (same as run 3, TASK-P22-315 evidence, PR #3193 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge
  server 1, host `friday-universe-vnic`) under standing clearance
  7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram).
  `ai_universe` fires: failure-streak escalation triggers, journal-invisible
  except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in
  `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`
  with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output redacted any Telegram bot-token-shaped value before return;
  no send lines were present to redact in this run.

## Live leg — first-hand results (probe 2026-12-02T22:22:31Z / 2026-12-03 03:52:31 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=1330430** (same PID as run 3), **ActiveEnterTimestamp Wed
  2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02
  18:39:51 IST**, NRestarts=0 — no restart since run 3.

### Journal coverage — RETENTION STILL COLLAPSED (finding, stated plainly)

- Defined window: **2026-12-01 03:52:33 IST → 2026-12-03 03:52:33 IST
  (48 h)**.
- Unit-wide (`-u Cortex.service`) retained journal: **217 lines**, earliest
  retained entry **2026-12-03T02:06:17+0530**, latest
  **2026-12-03T03:52:18+0530**, single PID 1330430. Window-bounded and
  unbounded reads are byte-identical (sha256
  `c3cbf8948cc9a6b6594852fb2c2790a084cad28a6ba4e633d94f1d55aba6921e`
  for both captures; 34,953 bytes each).
- `journalctl --disk-usage`: 228.0M — unchanged from run 3; the retention
  boundary has advanced again (run 3 earliest Dec 2 21:05:10 IST → this run
  Dec 3 02:06:17 IST), consistent with size-capped rotation, not disk
  pressure.
- **Covered inside the defined window: Dec 3 02:06:17 → 03:52:18 IST
  (1 h 46 m 01 s).** The Dec 1 03:52:33 → Dec 3 02:06:17 IST span
  (46 h 13 m 44 s) remains unrecoverable from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **0**.
- `ai_universe` lines in the retained span: **0**.
- The run-3 send at Dec 2 21:54:49 IST is no longer inside the retained
  journal, so this run cannot re-verify that send from S1 logs. The probe
  ran 5 h 57 m 42 s after that run-3 send, 2 m 18 s before its 6 h dedupe
  expiry (Dec 3 03:54:49 IST); the covered span shows no send, consistent
  with dedupe suppression, but the journal does not prove suppressed
  attempts.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000,
  `dedupe_window_seconds: float = 21600.0` line 1022). File sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`.
  Fix in place, unchanged from run 3.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 2 (P22-299, PR #3173), retained span Dec 2 20:01:38–21:55:30 IST | 0 | 1 (21:54:49, 200 OK) | retention-limited |
| Run 3 (P22-315, PR #3193), covered portion Dec 2 21:05:10–23:44:03 IST | 0 | 1 (21:54:49, 200 OK) | retention-limited |
| **Run 4, defined 48 h window, covered portion (Dec 3 02:06:17–03:52:18 IST)** | **0** | **0** | retention-limited |

- **The 48 h ratio is still NOT computable.** The journal retains
  1 h 46 m 01 s, not 48 h; the boundary is advancing under the 228.0M cap.
  In the covered portion: 0 fires, 0 sends — behaviour consistent with the
  #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in
  code. This evidence does not claim a 48 h ratio the journal cannot
  support.
- **Carried recommendation (coordinator's call, no action taken here):** the
  48 h acceptance cannot be met from the S1 journal while retention sits at
  ~1–3 h. Either raise journal retention for Cortex.service, or re-scope
  the acceptance to the retained window plus the dedupe-cadence check.
  Three consecutive runs (2, 3 and 4) now file the same retention limit.

## Artefacts on S1

- `/tmp/cortex349_window.log` + `/tmp/cortex349_all.log` — sha256
  `c3cbf8948cc9a6b6594852fb2c2790a084cad28a6ba4e633d94f1d55aba6921e`
  (217 lines each, byte-identical captures).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl
  show`, `journalctl` reads, grep counts, and fix-presence grep. Telegram
  bot-token-shaped values were redacted in the probe output path; none
  appeared in the returned output.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-349)

- implemented NO (evidence-only re-check; no code change) / tested YES
  (live leg executed first-hand: service state, journal, fix presence) /
  merged NO / deployed NO / production-verified NO (48 h ratio not
  establishable from retained logs; covered-portion behaviour verified).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator
  board flip rides the board PR.

— Muse 7
