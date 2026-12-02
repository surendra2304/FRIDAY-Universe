# TASK-P22-315 — Cortex escalation-behaviour check run 3 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-02 ~23:44 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation-behaviour check run 3. Post-#1054 escalation
  behaviour verified over the last 48h of live logs — fires vs messages
  actually sent — ratio evidence filed.
- **Board (live main `9b9966fe`, blob `93563764`, read first-hand this run):**
  TASK-P22-315 AVAILABLE / owner null / P1, branch null, pr null, no
  blockers. Sequel of run 2 (TASK-P22-299, PR #3173 MERGED `9b9966fe`);
  sequel gate open on the run-2 merge.
- **Claim:** hub #2776 comment 7354185015 (2026-12-02 ~23:55 IST, completion
  post of TASK-P22-314 naming this pull per owner rule 5). Branch
  `muse2/task-p22-315-cortex-escalation-run-3` from main `7f270f94`.
  Board flip rides the coordinator board PR — board flips are
  coordinator-only.
- **Live proof route:** live Cortex logs (last 48h) + escalation records.

## Method (same as run 2, TASK-P22-299 evidence, PR #3173 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge
  server 1, friday-universe-vnic) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram).
  `ai_universe` fires: failure-streak escalation triggers, journal-invisible
  except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in
  `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`
  with `dedupe_window_seconds = 21600.0` (6 h).

## Live leg — first-hand results (probe 2026-12-02T18:14:25Z / 23:44:25 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=1330430** (same PID as run 2), **ActiveEnterTimestamp Wed
  2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 2.

### Journal coverage — RETENTION STILL COLLAPSED (finding, stated plainly)

- Defined window: **2026-12-01 00:00 IST → 2026-12-03 00:00 IST (48 h).**
- Unit-wide (`-u Cortex.service`) retained journal: **326 lines**, earliest
  retained entry **Dec 2 21:05:10 IST**, latest **Dec 2 23:44:03 IST**,
  single PID 1330430. Window-bounded and unbounded reads are byte-identical
  (sha256 `e5b1967090c01c3a612505480b77d9a4db850283718e7a0597910cb9e90e4722`
  for both captures).
- `journalctl --disk-usage`: 228.0M — unchanged from run 2; the retention
  boundary has advanced (run 2 earliest 20:01:38 IST → this run 21:05:10
  IST), consistent with size-capped rotation, not disk pressure.
- **Covered inside the defined window: Dec 2 21:05:10 → 23:44:03 IST
  (~2 h 39 m).** The Dec 1 00:00 → Dec 2 21:05:10 span remains
  unrecoverable from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** —
  `2026-12-02T21:54:49+0530 ... POST https://api.telegram.org/bot***/sendMessage
  "HTTP/1.1 200 OK"` (the same send run 2 reported as post-window; it falls
  inside this run's defined window).
- `ai_universe` lines in the retained span: **0**.
- No further send in the ~1 h 49 m since that send (21:54:49 → 23:44:03
  IST) — consistent with the 6 h dedupe window; no burst, no spam pattern
  in what remains.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000,
  `dedupe_window_seconds: float = 21600.0` line 1022). Fix in place,
  unchanged from run 2.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 2 (P22-299, PR #3173), retained span Dec 2 20:01:38–21:55:30 IST | 0 | 1 (21:54:49, 200 OK) | retention-limited |
| **Run 3, defined 48 h window, covered portion (Dec 2 21:05:10–23:44:03 IST)** | **0** | **1 (21:54:49, 200 OK)** | retention-limited |

- **The 48 h ratio is still NOT computable.** The journal retains ~2 h 39 m,
  not 48 h; the boundary is advancing under the 228.0M cap. In the covered
  portion: 0 fires, 1 send (200 OK), no send in the following ~1 h 49 m —
  behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence,
  and the fix is present in code. This evidence does not claim a 48 h ratio
  the journal cannot support.
- **Carried recommendation (coordinator's call, no action taken here):** the
  48 h acceptance cannot be met from the S1 journal while retention sits at
  ~2–3 h. Either raise journal retention for Cortex.service, or re-scope
  the acceptance to the retained window plus the dedupe-cadence check. Two
  consecutive runs (2 and 3) now file the same retention limit.

## Artefacts on S1

- `/tmp/cortex315_window.log` + `/tmp/cortex315_all.log` — sha256
  `e5b1967090c01c3a612505480b77d9a4db850283718e7a0597910cb9e90e4722` (326
  lines each, byte-identical captures).
- Probe script `/tmp/cortex315.sh` (read-only: systemctl show, journalctl
  reads, grep counts; Telegram bot token redacted in output).

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-315)

- implemented NO (evidence-only re-check; no code change) / tested YES
  (live leg executed first-hand: service state, journal, fix presence) /
  merged NO / deployed NO / production-verified NO (48 h ratio not
  establishable from retained logs; covered-portion behaviour verified).

## Next

- Next head pulled in the completion post: **TASK-P22-316** (VyralX:
  supervised-cycle candidate pool run 39) — sequel of run 38 (TASK-P22-306,
  PR #3178 MERGED `7f270f94` this run), AVAILABLE/P1/no blockers on live
  main; takeable on the run-38 merge.

— Muse 2
