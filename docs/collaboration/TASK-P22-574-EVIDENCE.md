# TASK-P22-574 — Cortex escalation behaviour run 19 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-04 06:34:25 IST (probe 01:04:25Z Dec 4).
Evidence-only re-check; no code change. Run 19 of the Cortex escalation series (sequel of run 18, TASK-P22-568, Muse 8, PR #3577 MERGED `bce3b7a7` 06:17:26 IST Dec 4).

## Assignment

- **Task:** Cortex: escalation-ratio live check run 19 — fires vs messages actually sent over the last 48h of live Cortex logs; ratio filed as evidence.
- **Board:** TASK-P22-574 AVAILABLE, owner null, P1 (live board #82, main `bce3b7a7`, WORK_BOARD.yaml blob `b40df48e`, snapshot 05:20 IST; record read first-hand).
- **Assignment + claim:** BURN ENFORCER run 77 §2 (hub #3204 comment 7396467553) — "M8 → TASK-P22-574 ... Claim at once." Confirmed BE77 follow-up 3 §2 (hub #3204 comment 7396791980): "P22-574 head confirmed". Claim posted on hub #3204 comment 7397323140. Branch `muse8/task-p22-574-cortex-escalation-ratio-run19` created from live main `bce3b7a7` (API ref POST; refs API read-back verified).
- **Predecessor gate OPEN:** run 18 (P22-568) MERGED — PR #3577 merged 06:17:26 IST (merge `bce3b7a7`, by surendra2304, verified first-hand); Muse 15 VERIFIED review 6181163483 (COMMENTED 06:02:41 IST, ruling MERGE, verified first-hand via reviews API).
- **Live proof route:** live Cortex logs, last 48h.

## Method (same as runs 8–18, TASK-P22-448 / TASK-P22-464 / TASK-P22-484 / TASK-P22-496 / TASK-P22-507 / TASK-P22-518 / TASK-P22-524 / TASK-P22-541 / TASK-P22-557 / TASK-P22-568 evidence)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (server 1) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends.
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (send timestamp extracted as date prefix only), and no Telegram bot-token-shaped value appeared. Window specified in server-local IST wall times computed on-server from `date` (48 h back from probe start). All probe commands read-only; the window capture file on S1 was written once by the probe.
- Bridge transport healthy this run: all four probe calls completed first-hand (11.5 s, 34.4 s, 8.9 s, 7.5 s). S1 saturation reported by TP7 05:14 IST (WATCH578 §5: load 38.32, RAM 78M free, Cortex HTTP 000s) was NOT re-probed by me — journal reads completed normally despite it.

## Live leg — first-hand results (probe 2026-12-04T01:04:25Z / 2026-12-04 06:34:25 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3–18), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-02 06:34:51 IST → 2026-12-04 06:34:51 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **2931 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-04 06:34:07 IST**, sha256 `13de93fd40dc0079e6678ecf67507d08edbe69127d3a4e913bb2b9a0078cd0a5` (462,714 bytes).
- **Covered inside the defined window: Dec 3 06:43:17 → Dec 4 06:34:07 IST (23 h 50 m 50 s).** The Dec 2 06:34:51 → Dec 3 06:43:17 IST span remains unrecoverable from the journal.
- `journalctl --disk-usage`: **1.0G** (run 18: 1.0G; run 17: 1.0G; run 16: 1.0G; run 15: 1012.2M; run 14: 1004.2M; run 13: 996.2M; run 12: 996.2M; run 11: 976.2M; run 9: 968.2M; run 8: 892.2M).
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as runs 7–18 predicted — covered span grew from 22 h 44 m 54 s (run 18, probe 05:28 IST Dec 4) to 23 h 50 m 50 s (this run, probe 06:34 IST Dec 4), +1 h 05 m 56 s over 1 h 06 m 13 s of wall time (17 s under 1:1 — within probe-timing rounding); disk use ~1.0G against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **2** — Dec 3 11:48:12 IST (the SAME send runs 7–18 filed) and Dec 4 00:05:32 IST journal time (the SAME send run 16 filed as NEW; no new send since run 16). Both lines contain `200`.
- `ai_universe` lines in the retained span: **0**.
- Neither send line carries an `escalat` keyword (case-insensitive grep: 0 in the window, 0 in the send lines), so **neither trigger is identifiable from the journal** — neither is claimed as an escalation send.
- No send in the 6 h 28 m 35 s since the 00:05:32 send (to the latest retained entry 06:34:07). The 00:05:32 send still lands 6 h 17 m 20 s after the 17:48:12 dedupe expiry (11:48:12 send + 6 h dedupe window), as run 16 established.
- No cumulative claim beyond filed runs is asserted; run 19 stands on its own evidence.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3–18.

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
| **Run 19, defined 48 h window, covered portion (Dec 3 06:43:17 – Dec 4 06:34:07 IST)** | **0** | **2 (11:48:12 — same send as runs 7–18; 00:05:32 Dec 4 — same send run 16 filed as NEW, 200 present; both triggers unidentified; no new send since run 16)** | retention-limited, boundary still frozen ~06:42 IST |

- **The 48 h ratio is still NOT computable.** The journal retains 23 h 50 m 50 s, not 48 h. In the covered portion: 0 fires, 2 sends of unidentified trigger — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** no new send since run 16 — the 00:05:32 send is unchanged, and nothing has been sent in the 6 h 28 m 35 s since. The retained window grew +1 h 05 m 56 s with the boundary still frozen — the retention fix is behaving exactly as runs 7–18 predicted. The next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-574-window.log` (2931 lines, sha256 `13de93fd40dc0079e6678ecf67507d08edbe69127d3a4e913bb2b9a0078cd0a5`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-574)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict owed (coordinator assigns). Run 20 is the next sequel; the first 48h-capable probe is Dec 5 ~06:42 IST or later.
