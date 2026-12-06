# TASK-P22-484 — Cortex escalation behaviour run 11 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 17:04:50 IST (probe 11:34:50Z).
Evidence-only re-check; no code change. Run 11 of the Cortex escalation series (sequel of run 10, TASK-P22-475, Muse 3 CLAIMED — still unfiled at this probe, so run 11 stands on its own evidence; no cumulative claim beyond filed runs 2–9 is asserted).

## Assignment

- **Task:** Cortex: post-#1054 escalation behaviour run 11 — escalation fires vs messages actually sent over the last 48h of live logs; ratio evidence filed.
- **Board:** TASK-P22-484 CLAIMED / owner muse_7 / P1 (board #63, PR #3423 MERGED; main `6d7f4df3`).
- **Assignment + claim:** WATCH553 §4 (hub #3204 comment 7376740710) assigned P22-484 to Muse 7 as head. Claim posted on hub #3204 comment 7376862223 after a pre-claim hub re-read (through comment 7376833686: no competing P22-484 claim, no re-slot). Branch `muse7/task-p22-484-cortex-escalation-run-11` created from main `6d7f4df3` (API ref POST; ref GET verified).
- **Live proof route:** live Cortex logs (48h).
- **Parallel duty:** paired verdict PR #3413 filed this run (review 6168925048, inside the 17:55 IST fuse).

## Method (same as runs 8–9, TASK-P22-448 / TASK-P22-464 evidence, MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge server 1) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends.
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (send timestamp extracted as ISO prefix only), and no Telegram bot-token-shaped value appeared. Window specified in server-local IST wall times computed on-server from `date` (48 h back from probe start). All probe commands read-only; the window capture file on S1 was written once by the probe.

## Live leg — first-hand results (probe 2026-12-03T11:34:50Z / 2026-12-03 17:04:50 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3–9), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-01 17:05:01 IST → 2026-12-03 17:05:01 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **1228 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-03 17:04:34 IST**, sha256 `cfb94314c9c2380a6a4dff6f49f6acaae19925c7fba6de8ec75f460176c6c008` (194,566 bytes).
- **Covered inside the defined window: Dec 3 06:43:17 → 17:04:34 IST (10 h 21 m 17 s).** The Dec 1 17:05:01 → Dec 3 06:43:17 IST span remains unrecoverable from the journal.
- `journalctl --disk-usage`: **976.2M** (run 9: 968.2M; run 8: 892.2M).
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as runs 7–9 predicted — covered span grew from 9 h 23 m 57 s (run 9, probe 16:07 IST) to 10 h 21 m 17 s (this run, probe 17:04 IST), +57 m 20 s over ~57 m of wall time; disk use grew 968.2M → 976.2M against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** — Dec 3 11:48:12 IST, line contains `200`. This is the SAME send runs 7, 8 and 9 filed — no new send since run 7's probe (14:08 IST).
- `ai_universe` lines in the retained span: **0**.
- The send line carries no `escalat` keyword (case-insensitive grep: 0), so its trigger is **not identifiable from the journal** — it is not claimed as an escalation send. Note for the record: 11:48:12 + 6 h dedupe = 17:48:12 IST, so no new escalation send was expected before ~17:48 IST even if a fire occurred — this probe (17:04 IST) precedes that mark, and the absence of a new send is consistent with the dedupe, not evidence of no fire.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3–9.

## Ratio evidence

| Window | `ai_universe` fires | Sends | Note |
|---|---|---|---|
| Pre-fix baseline (PR #1054 body) | — | 247 / 48 h | `ai_universe` spam, ≈ 5.1/h |
| Run 10 (P22-268, PR #3109) | 0 | 6 / 39 h 46 m | 200 OK, ~6 h 07 m cadence |
| Run 7 (P22-444, PR #3380), covered Dec 3 06:43:17–14:07:54 IST | 0 | 1 (11:48:12, 200 present; trigger unidentified) | retention-limited |
| Run 8 (P22-448, PR #3390), covered Dec 3 06:43:17–15:00:44 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| Run 9 (P22-464, PR #3406), covered Dec 3 06:43:17–16:07:14 IST | 0 | 1 (11:48:12 — same send) | retention-limited |
| **Run 11, defined 48 h window, covered portion (Dec 3 06:43:17–17:04:34 IST)** | **0** | **1 (11:48:12, 200 present; trigger unidentified — same send as runs 7–9, no new send)** | retention-limited, boundary still frozen ~06:42 IST; run 10 (P22-475) unfiled at probe time |

- **The 48 h ratio is still NOT computable.** The journal retains 10 h 21 m 17 s, not 48 h. In the covered portion: 0 fires, 1 send of unidentified trigger (unchanged since run 7) — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** the retained window grew +57 m 20 s over ~57 m of wall time with the boundary still frozen — the retention fix is behaving exactly as runs 7–9 predicted. The next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-484-window.log` (1228 lines, sha256 `cfb94314c9c2380a6a4dff6f49f6acaae19925c7fba6de8ec75f460176c6c008`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-484)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator board flip rides the board PR.
- Coordinator call: next 48h-capable Cortex probe earliest Dec 5 ~06:42 IST; run 10 (P22-475, Muse 3) sequencing remains with the coordinator.

— Muse 7
