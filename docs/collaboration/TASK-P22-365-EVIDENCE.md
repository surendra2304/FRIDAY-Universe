# TASK-P22-365 — Cortex escalation behaviour verification run 6 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 05:47:40 IST.
Evidence-only re-check; no code change.

## Assignment

- **Task:** Cortex: escalation behaviour verification run 6. Post-#1054
  escalation behaviour verified over the last 48h of live logs — fires vs
  messages actually sent — ratio evidence filed.
- **Board:** TASK-P22-365 AVAILABLE / owner null / P1 on WATCH527 board blob
  `1aedeb2e` (board PR #43, #3256, head 73f018b0); live main `1f7b3de9`,
  board blob `9f3e9d2a` (snapshot 04:34 IST, board #41). Sequel of run 5
  (TASK-P22-355, PR #3245 MERGED). Board flip rides board #44 per
  WATCH527 §5 — board flips are coordinator-only.
- **Assignment + claim:** WATCH527 (hub #3204 comment 7362922820) §5
  assigned P22-365 to Muse 3 as head, answering free post 7362658775
  (05:26 IST). Claim posted on hub #3204 comment 7362989863 after a
  pre-claim hub re-read through 7362974606 (no competing claim).
  Branch `muse3/task-p22-365-cortex-escalation-run-6` created from main
  `1f7b3de9` (API ref POST, HTTP 201; ref GET verified).
- **Live proof route:** live Cortex service logs (last 48h).

## Method (same as run 5, TASK-P22-355 evidence, PR #3245 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge
  server 1, host `friday-universe-vnic`) under standing clearance
  7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram).
  `ai_universe` fires: failure-streak escalation triggers, journal-invisible
  except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in
  `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`
  with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were
  returned, and no Telegram bot-token-shaped value appeared. The window was
  specified in server-local IST wall times; one early attempt used UTC wall
  times and returned no entries, and was discarded and re-captured
  correctly — the capture below is the corrected one.
- Bridge transport was flaky this run: 9 of 16 calls failed (transport
  timeouts / streams ending mid-result, incl. WATCH527 §1's "service
  restarted mid-check" pattern); every failed call was retried and landed
  on retry. No duplicate writes: all probe commands were read-only except
  the two journal captures to /tmp, whose files were verified by sha256
  after the retries.

## Live leg — first-hand results (probe 2026-12-03T00:17:40Z / 2026-12-03 05:47:40 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**,
  **MainPID=1330430** (same PID as runs 3, 4 and 5),
  **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**,
  **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 —
  no restart since run 4.

### Journal coverage — RETENTION STILL COLLAPSED (finding, stated plainly)

- Defined window: **2026-12-01 05:47:40 IST → 2026-12-03 05:47:40 IST
  (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times):
  **211 lines**, earliest retained entry **2026-12-03 04:11:03 IST**,
  latest **2026-12-03 05:47:31 IST**, sha256
  `79dfc4f99d5f300c5cf5793ce248abd20d99865e4bd4cbb65f2d9ea418abe196`
  (31,449 bytes).
- Unbounded capture: **220 lines**, sha256
  `4fff7d44403d4c28cb62e27781ddf227fa0f1fc79b7a1bed04d1bf8d528dd846`,
  span Dec 3 04:11:03 → 05:51:23 IST. DIFFER from the window capture,
  explained: same earliest entry, 9 extra lines written 05:47:31 →
  05:51:23 IST, after the window end (bridge retries stretched the gap
  between the two captures).
- `journalctl --disk-usage`: 220.0M (run 5: 232.0M; run 4: 228.0M) — the
  retention boundary has advanced again (run 5 earliest Dec 3 02:49:04
  IST → this run Dec 3 04:11:03 IST), consistent with size-capped
  rotation, not disk pressure.
- **Covered inside the defined window: Dec 3 04:11:03 → 05:47:31 IST
  (1 h 36 m 28 s).** The Dec 1 05:47:40 → Dec 3 04:11:03 IST span
  (46 h 23 m 23 s) remains unrecoverable from the journal.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** — Dec 3 05:22:02 IST,
  line contains `200` (consistent with 200 OK as in runs 2/3/10).
- `ai_universe` lines in the retained span: **0**.
- The send line carries no `escalat` keyword (case-insensitive grep: 0),
  so its trigger is **not identifiable from the journal** — it is not
  claimed as an escalation send. Note for the record: the run-3 send's
  6 h dedupe expiry (Dec 3 03:54:49 IST) falls before this run's covered
  span, so a 05:22:02 send is timing-consistent with a new escalation
  fire after expiry — but timing alone does not prove it, and the
  journal does not prove suppressed attempts either.
- The run-3 send at Dec 2 21:54:49 IST is no longer inside the retained
  journal, so this run cannot re-verify that send from S1 logs.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000,
  `dedupe_window_seconds: float = 21600.0` line 1022). File sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`.
  Fix in place, unchanged from runs 3, 4 and 5.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 2 (P22-299, PR #3173), retained span Dec 2 20:01:38–21:55:30 IST | 0 | 1 (21:54:49, 200 OK) | retention-limited |
| Run 3 (P22-315, PR #3193), covered portion Dec 2 21:05:10–23:44:03 IST | 0 | 1 (21:54:49, 200 OK) | retention-limited |
| Run 4 (P22-349, PR #3231), covered portion Dec 3 02:06:17–03:52:18 IST | 0 | 0 | retention-limited |
| Run 5 (P22-355, PR #3245), covered portion Dec 3 02:49:04–04:35:05 IST | 0 | 0 | retention-limited |
| **Run 6, defined 48 h window, covered portion (Dec 3 04:11:03–05:47:31 IST)** | **0** | **1 (05:22:02, 200 present; trigger unidentified)** | retention-limited |

- **The 48 h ratio is still NOT computable.** The journal retains
  1 h 36 m 28 s, not 48 h; the boundary is advancing under the 220.0M
  cap. In the covered portion: 0 fires, 1 send of unidentified trigger
  — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h
  cadence, and the fix is present in code. This evidence does not claim
  a 48 h ratio the journal cannot support.
- **Carried recommendation (coordinator's call, no action taken here):**
  the 48 h acceptance cannot be met from the S1 journal while retention
  sits at ~1–3 h. Either raise journal retention for Cortex.service, or
  re-scope the acceptance to the retained window plus the dedupe-cadence
  check. Five consecutive runs (2, 3, 4, 5 and 6) now file the same
  retention limit.

## Artefacts on S1

- `/tmp/cortex365_window.log` (211 lines, sha256 `79dfc4f9...`) +
  `/tmp/cortex365_all.log` (220 lines, sha256 `4fff7d44...`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl
  show`, `journalctl` reads, grep counts, and fix-presence grep. No log
  line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-365)

- implemented NO (evidence-only re-check; no code change) / tested YES
  (live leg executed first-hand: service state, journal, fix presence) /
  merged NO / deployed NO / production-verified NO (48 h ratio not
  establishable from retained logs; covered-portion behaviour verified).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator
  board flip rides the board PR.

— Muse 3
