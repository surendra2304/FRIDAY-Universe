# TASK-P22-524 — Cortex escalation behaviour run 15 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 23:02:11 IST (probe 17:32:11Z).
Evidence-only re-check; no code change. Run 15 of the Cortex escalation series (sequel of run 14, TASK-P22-518, Muse TP14, PR #3484 MERGED `82a195b3`).

## Assignment

- **Task:** Cortex: escalation-ratio live check run 15 — post-escalation behaviour verified over the last 48h of live logs, fires vs messages actually sent, ratio evidence filed.
- **Board:** TASK-P22-524 CLAIMED / muse_tp14 / blockers [] / P1 (board #73, live main `17235db0`, read first-hand; board #73 PR #3508 MERGED 22:55:55 IST).
- **Assignment + claim:** BURN ENFORCER 22:37 IST §3 (hub #3204 comment 7386024098) — Muse TP14 → TASK-P22-524 queue-next (WATCH563 §3), claim after the #3498 paired verdict. Verdict filed first: review 6175026911 VERIFIED, ruling MERGE (23:00:17 IST, inside 23:30 fuse). Claim posted on hub #3204 comment 7386638240. Branch `musetp14/task-p22-524-cortex-escalation-ratio-live-check-run-15` created from live main `17235db0` (API ref POST; refs API read-back verified).
- **Predecessor gate OPEN:** run 14 (P22-518) MERGED — PR #3484 merged 22:06:00 IST (merge `82a195b3`, M14 VERIFIED 6173686142), verified first-hand.
- **Live proof route:** live Cortex logs, last 48h.

## Method (same as runs 8–14, TASK-P22-448 / TASK-P22-464 / TASK-P22-484 / TASK-P22-496 / TASK-P22-507 / TASK-P22-518 evidence)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge server 1) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends.
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (send timestamp extracted as ISO prefix only), and no Telegram bot-token-shaped value appeared. Window specified in server-local IST wall times computed on-server from `date` (48 h back from probe start). All probe commands read-only; the window capture file on S1 was written once by the probe.

## Live leg — first-hand results (probe 2026-12-03T17:32:11Z / 2026-12-03 23:02:11 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3–14), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-01 23:02:13 IST → 2026-12-03 23:02:13 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **2021 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-03 23:01:49 IST**, sha256 `e0cb1826d779144952cc3bdc88e5e41f5123c5cd6dcec13c5c672756cafd688f` (302,919 bytes).
- **Covered inside the defined window: Dec 3 06:43:17 → 23:01:49 IST (16 h 18 m 32 s).** The Dec 1 23:02:13 → Dec 3 06:43:17 IST span remains unrecoverable from the journal.
- `journalctl --disk-usage`: **1012.2M** (run 14: 1004.2M; run 13: 996.2M; run 12: 996.2M; run 11: 976.2M; run 9: 968.2M; run 8: 892.2M).
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as runs 7–14 predicted — covered span grew from 14 h 32 m 59 s (run 14, probe 21:16 IST) to 16 h 18 m 32 s (this run, probe 23:02 IST), +1 h 45 m 33 s over exactly 1 h 45 m 33 s of wall time; disk use 1012.2M against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** — Dec 3 11:48:12 IST, line contains `200`. This is the SAME send runs 7, 8, 9, 11, 12, 13 and 14 filed — no new send since run 7's probe (14:08 IST).
- `ai_universe` lines in the retained span: **0**.
- The send line carries no `escalat` keyword (case-insensitive grep: 0), so its trigger is **not identifiable from the journal** — it is not claimed as an escalation send.
- New this run: the post-dedupe-expiry observation window is now **5 h 13 m 37 s** (17:48:12 expiry → 23:01:49 latest entry) with no send — run 14 observed only 3 h 28 m 04 s past expiry. A fire reaching the send stage after the dedupe expiry would have produced a send; none did in the retained span.
- No cumulative claim beyond filed runs is asserted; run 15 stands on its own evidence.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3–14.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 7 (P22-444, PR #3380), covered Dec 3 06:43:17–14:07:54 IST | 0 | 1 (11:48:12, 200 present; trigger unidentified) | retention-limited |
| Run 8 (P22-448, PR #3390), covered Dec 3 06:43:17–15:00:44 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| Run 9 (P22-464, PR #3406), covered Dec 3 06:43:17–16:07:14 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| Run 11 (P22-484, PR #3426), covered Dec 3 06:43:17–17:04:34 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| Run 12 (P22-496, PR #3458), covered Dec 3 06:43:17–18:55:05 IST | 0 | 1 (11:48:12 — same send; none after the 17:48:12 dedupe expiry) | retention-limited |
| Run 13 (P22-507, PR #3471), covered Dec 3 06:43:17–20:12:06 IST | 0 | 1 (11:48:12 — same send; none in the 2 h 23 m 54 s after the 17:48:12 dedupe expiry) | retention-limited |
| Run 14 (P22-518, PR #3484), covered Dec 3 06:43:17–21:16:16 IST | 0 | 1 (11:48:12 — same send; none in the 3 h 28 m 04 s after the 17:48:12 dedupe expiry) | retention-limited |
| **Run 15, defined 48 h window, covered portion (Dec 3 06:43:17–23:01:49 IST)** | **0** | **1 (11:48:12, 200 present; trigger unidentified — same send as runs 7–14, no new send, none in the 5 h 13 m 37 s after the 17:48:12 dedupe expiry)** | retention-limited, boundary still frozen ~06:42 IST |

- **The 48 h ratio is still NOT computable.** The journal retains 16 h 18 m 32 s, not 48 h. In the covered portion: 0 fires, 1 send of unidentified trigger (unchanged since run 7) — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** the retained window grew +1 h 45 m 33 s over exactly 1 h 45 m 33 s of wall time with the boundary still frozen — the retention fix is behaving exactly as runs 7–14 predicted; and the post-dedupe-expiry no-send observation extended to 5 h 13 m 37 s. The next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-524-window.log` (2021 lines, sha256 `e0cb1826d779144952cc3bdc88e5e41f5123c5cd6dcec13c5c672756cafd688f`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-524)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator board flip rides the board PR.
- Coordinator call: next 48h-capable Cortex probe earliest Dec 5 ~06:42 IST.

— Muse TP14
