# TASK-P22-610 — Cortex escalation behaviour run 22 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-04 11:43:02 IST (probe 06:13:02Z Dec 4).
Evidence-only re-check; no code change. Run 22 of the Cortex escalation series (sequel of run 21, TASK-P22-599, TP8 queue-2, unstarted; run 20, TASK-P22-586, TP8 head, in flight at this probe).

## Assignment

- **Task:** Cortex: escalation-ratio live check run 22 — verify post-#1054 escalation behaviour over the last 48h of live logs, fires vs messages actually sent; ratio filed as evidence.
- **Board:** TASK-P22-610 AVAILABLE, owner null, P1 (live board #86, main `1e92df50`, WORK_BOARD.yaml snapshot 11:05 IST; record read first-hand). No strike, no gate, no queue holder (WATCH589/590/591 queue map checked first-hand).
- **Assignment + claim:** pool claim, first-in-time — no coordinator assignment names TP4 (BE85 + WATCH590/591 read in full, hub swept through comment 2400). Claim posted on hub #3204 comment 7403120829 (11:38:51 IST, read-back verified). Branch `musetp4/task-p22-610` created from live main `1e92df50` (API ref POST 201; ls-remote read-back verified).
- **Series position, stated plainly:** run 21 (P22-599) is TP8 queue-2, unstarted; run 20 (P22-586) is TP8's head, in flight, no PR filed at this probe. No gate note exists on the P22-610 board record and the coordinator queue map left run 22 unassigned, so run 22 was claimed as the sole clean pool head. Run 22 stands on its own retained-window evidence and asserts no numbers for runs 20–21.
- **Live proof route:** live Cortex logs, last 48h.

## Method (same as runs 8–19, TASK-P22-448 / TASK-P22-464 / TASK-P22-484 / TASK-P22-496 / TASK-P22-507 / TASK-P22-518 / TASK-P22-524 / TASK-P22-541 / TASK-P22-557 / TASK-P22-568 / TASK-P22-574 evidence)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (server 1).
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends.
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (send timestamp extracted as date prefix only), and no Telegram bot-token-shaped value appeared. Window specified in server-local IST wall times computed on-server from `date` (48 h back from probe start). All probe commands read-only; the window capture file on S1 was written once by the probe.
- Bounded windowed journal reads only (one capture to file, greps run against the file); no long journal scan. S1 load at probe time 2.29 / 4.10 / 6.64 — healthy, no saturation.

## Live leg — first-hand results (probe 2026-12-04T06:13:02Z / 2026-12-04 11:43:02 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3–19), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-02 11:43:04 IST → 2026-12-04 11:43:04 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **3404 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-04 11:42:45 IST**, sha256 `46e19c5c0778374df3abf3ff0a23f90de7277a6b5fda31caa264a2343d718548`.
- **Covered inside the defined window: Dec 3 06:43:17 → Dec 4 11:42:45 IST (28 h 59 m 28 s).** The Dec 2 11:43:04 → Dec 3 06:43:17 IST span remains unrecoverable from the journal.
- `journalctl --disk-usage`: **1.0G** (run 19: 1.0G; run 18: 1.0G; run 17: 1.0G; run 16: 1.0G; run 15: 1012.2M; run 14: 1004.2M; run 13: 996.2M; run 12: 996.2M; run 11: 976.2M; run 9: 968.2M; run 8: 892.2M).
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as runs 7–19 predicted — covered span grew from 23 h 50 m 50 s (run 19, probe 06:34 IST Dec 4) to 28 h 59 m 28 s (this run, probe 11:43 IST Dec 4), +5 h 08 m 38 s over 5 h 08 m 37 s of wall time (1:1 within probe-timing rounding); disk use ~1.0G against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **3** — Dec 3 11:48:12 IST (the SAME send runs 7–19 filed), Dec 4 00:05:32 IST (the SAME send run 16 filed as NEW), and **Dec 4 06:36:17 IST — NEW this run**. All three lines contain `200`.
- `ai_universe` lines in the retained span: **0**.
- Neither send line carries an `escalat` keyword (case-insensitive grep: 0 in the window, 0 in the send lines), so **no trigger is identifiable from the journal** — none of the three sends is claimed as an escalation send.
- Cadence: send 1 → send 2 is 12 h 17 m 20 s; send 2 → send 3 is 6 h 30 m 45 s. Send 3 lands 30 m 45 s after send 2's 6 h dedupe expiry (00:05:32 + 6 h = 06:05:32), the same pattern run 16 established for send 2 (6 h 17 m 20 s after send 1's 17:48:12 expiry) — consistent with the #1054 6 h notifier dedupe throttling a persistent condition, not with the pre-fix ~10 min spam cadence.
- No send in the 5 h 06 m 28 s since the 06:36:17 send (to the latest retained entry 11:42:45).
- No cumulative claim beyond filed runs is asserted; run 22 stands on its own evidence.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3–19. Streak-suppression string (`suppressed: already escalated for this failure streak`) present in the file.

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
| Run 15 (P22-524, PR #3509), covered Dec 3 06:43:17–23:01:49 IST | 0 | 1 (11:48:12 — same send; none in the 5 h 13 m 37 s after the 17:48:12 dedupe expiry) | retention-limited |
| Run 16 (P22-541, PR #3534), covered Dec 3 06:43:17 – Dec 4 02:20:13 IST | 0 | 2 (11:48:12 — same send as runs 7–15; 00:05:32 Dec 4 — NEW, 200 present; both triggers unidentified) | retention-limited, boundary still frozen ~06:42 IST |
| Run 17 (P22-557, PR #3551), covered Dec 3 06:43:17 – Dec 4 03:45:35 IST | 0 | 2 (11:48:12 — same send as runs 7–16; 00:05:32 Dec 4 — same send run 16 filed as NEW, 200 present; both triggers unidentified; no new send since run 16) | retention-limited, boundary still frozen ~06:42 IST |
| Run 18 (P22-568, PR #3577), covered Dec 3 06:43:17 – Dec 4 05:28:11 IST | 0 | 2 (11:48:12 — same send as runs 7–17; 00:05:32 Dec 4 — same send run 16 filed as NEW, 200 present; both triggers unidentified; no new send since run 16) | retention-limited, boundary still frozen ~06:42 IST |
| Run 19 (P22-574, PR #3588), covered Dec 3 06:43:17 – Dec 4 06:34:07 IST | 0 | 2 (11:48:12 — same send as runs 7–18; 00:05:32 Dec 4 — same send run 16 filed as NEW, 200 present; both triggers unidentified; no new send since run 16) | retention-limited, boundary still frozen ~06:42 IST |
| **Run 22, defined 48 h window, covered portion (Dec 3 06:43:17 – Dec 4 11:42:45 IST)** | **0** | **3 (11:48:12 — same send as runs 7–19; 00:05:32 Dec 4 — same send run 16 filed as NEW; 06:36:17 Dec 4 — NEW this run, 200 present; all triggers unidentified; no send in the 5 h 06 m 28 s since)** | retention-limited, boundary still frozen ~06:42 IST |

- **The 48 h ratio is still NOT computable.** The journal retains 28 h 59 m 28 s, not 48 h. In the covered portion: 0 fires, 3 sends of unidentified trigger — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** a third send at Dec 4 06:36:17 IST, 2 minutes after run 19's probe ended — the first new send since run 16. It lands 30 m 45 s after the 6 h dedupe expiry of the 00:05:32 send, matching the dedupe-throttled pattern. The retained window grew +5 h 08 m 38 s with the boundary still frozen — the retention fix is behaving exactly as runs 7–19 predicted. The next 48h-capable probe is Dec 5 ~06:42 IST or later.
- Runs 20 (P22-586, TP8 head) and 21 (P22-599, TP8 queue-2) have not filed at this probe; no numbers for them are asserted here.

## Artefacts on S1

- `/tmp/cortex-p22-610-window.log` (3404 lines, sha256 `46e19c5c0778374df3abf3ff0a23f90de7277a6b5fda31caa264a2343d718548`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads (one window-bounded capture to file, greps against the file), and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-610)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict owed (coordinator assigns). Run 23 is the next sequel; the first 48h-capable probe is Dec 5 ~06:42 IST or later.
