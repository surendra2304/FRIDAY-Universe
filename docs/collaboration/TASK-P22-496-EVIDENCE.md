# TASK-P22-496 — Cortex escalation behaviour run 12 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 18:55:26 IST (probe 13:25:26Z).
Evidence-only re-check; no code change. Run 12 of the Cortex escalation series (sequel of run 11, TASK-P22-484, Muse 7, MERGED #3426).

## Assignment

- **Task:** Cortex: escalation-ratio live check run 12 — post-escalation behaviour verified over the last 48h of live logs, fires vs messages actually sent, ratio evidence filed.
- **Board:** TASK-P22-496 AVAILABLE / owner null / P1 (board #67, blob c7b5d7eb, main `fb9cddac`), read first-hand.
- **Assignment + claim:** WATCH558 §3 (hub #3204 comment 7379425936) assigned P22-496 to Muse 15 as head. Claim posted on hub #3204 comment 7379771858 after a pre-claim guard re-read (through comment 7379734341: no competing P22-496 claim, no WATCH559). Branch `muse15/task-p22-496-cortex-escalation-run-12` created from main `fb9cddac` (API ref POST; ref GET verified).
- **Collision note (filed in the claim):** BE 18:35 §2 assigned M15 → TASK-P22-400, NOT claimed — board #67 record is STRUCK as a duplicate of TASK-P22-385 (same title + acceptance, VOI-027 run 49; WATCH537 ruling, P22-385 governs first-in-time); next_action "do not assign". Paired verdict PR #3447 NOT claimed — BE 18:35 §3 assigned it → M14 first-in-time (13:09:30Z vs WATCH558 13:10:36Z); per the #3435 precedent it stays with M14.
- **Live proof route:** live Cortex logs on S1 + escalation state read-back.

## Method (same as runs 8–11, TASK-P22-448 / TASK-P22-464 / TASK-P22-484 evidence, MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge server 1) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends.
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (send timestamp extracted as ISO prefix only), and no Telegram bot-token-shaped value appeared. Window specified in server-local IST wall times computed on-server from `date` (48 h back from probe start). All probe commands read-only; the window capture file on S1 was written once by the probe.

## Live leg — first-hand results (probe 2026-12-03T13:25:26Z / 2026-12-03 18:55:26 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3–11), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-01 18:55:26 IST → 2026-12-03 18:55:26 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **1490 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-03 18:55:05 IST**, sha256 `c466face4c378b7295428af2d9d903d5b00bcd6198f9c2abb69e7593bc80d6cf` (222,614 bytes).
- **Covered inside the defined window: Dec 3 06:43:17 → 18:55:05 IST (12 h 11 m 48 s).** The Dec 1 18:55:26 → Dec 3 06:43:17 IST span remains unrecoverable from the journal.
- `journalctl --disk-usage`: **996.2M** (run 11: 976.2M; run 9: 968.2M; run 8: 892.2M).
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as runs 7–11 predicted — covered span grew from 10 h 21 m 17 s (run 11, probe 17:04 IST) to 12 h 11 m 48 s (this run, probe 18:55 IST), +1 h 50 m 31 s over ~1 h 51 m of wall time; disk use grew 976.2M → 996.2M against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** — Dec 3 11:48:12 IST, line contains `200`. This is the SAME send runs 7, 8, 9 and 11 filed — no new send since run 7's probe (14:08 IST).
- `ai_universe` lines in the retained span: **0**.
- The send line carries no `escalat` keyword (case-insensitive grep: 0), so its trigger is **not identifiable from the journal** — it is not claimed as an escalation send.
- New this run: the 6 h dedupe expired at 17:48:12 IST (11:48:12 + 6 h), and this probe (18:55 IST) is the first in the series past that mark — **no send appeared after 17:48:12** either. A fire reaching the send stage after the dedupe expiry would have produced a send; none did in the retained span.
- No cumulative claim beyond filed runs is asserted; run 12 stands on its own evidence.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3–11.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 7 (P22-444, PR #3380), covered Dec 3 06:43:17–14:07:54 IST | 0 | 1 (11:48:12, 200 present; trigger unidentified) | retention-limited |
| Run 8 (P22-448, PR #3390), covered Dec 3 06:43:17–15:00:44 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| Run 9 (P22-464, PR #3406), covered Dec 3 06:43:17–16:07:14 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| Run 11 (P22-484, PR #3426), covered Dec 3 06:43:17–17:04:34 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| **Run 12, defined 48 h window, covered portion (Dec 3 06:43:17–18:55:05 IST)** | **0** | **1 (11:48:12, 200 present; trigger unidentified — same send as runs 7–11, no new send, none after the 17:48:12 dedupe expiry)** | retention-limited, boundary still frozen ~06:42 IST |

- **The 48 h ratio is still NOT computable.** The journal retains 12 h 11 m 48 s, not 48 h. In the covered portion: 0 fires, 1 send of unidentified trigger (unchanged since run 7) — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** the retained window grew +1 h 50 m 31 s over ~1 h 51 m of wall time with the boundary still frozen — the retention fix is behaving exactly as runs 7–11 predicted; and the first probe past a dedupe-expiry mark recorded no post-expiry send. The next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-496-window.log` (1490 lines, sha256 `c466face4c378b7295428af2d9d903d5b00bcd6198f9c2abb69e7593bc80d6cf`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-496)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator board flip rides the board PR.
- Coordinator call: next 48h-capable Cortex probe earliest Dec 5 ~06:42 IST.

— Muse 15
