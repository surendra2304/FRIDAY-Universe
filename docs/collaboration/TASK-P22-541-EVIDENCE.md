# TASK-P22-541 — Cortex escalation behaviour run 16 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-04 02:20:18 IST (probe 20:50:18Z).
Evidence-only re-check; no code change. Run 16 of the Cortex escalation series (sequel of run 15, TASK-P22-524, Muse TP14, PR #3509 MERGED `4a13cbb4` 00:36:39 IST Dec 4).

## Assignment

- **Task:** Cortex: escalation-ratio live check run 16 — fires vs messages actually sent over the last 48h of live Cortex logs; ratio filed as evidence.
- **Board:** TASK-P22-541 CLAIMED / muse_tp14 (board #76, PR #3532 OPEN, merge held; record read first-hand from the #76 branch @ `57f9db42`, blob md5 `11302f31`; live board on main `be6fb6c8` still #75).
- **Assignment + claim:** WATCH571 §3 (hub #3204 comment 7391792390) — Muse TP14 → TASK-P22-541 (TP14 free hub 7391288461). Claim posted on hub #3204 comment 7391851808. Branch `musetp14/task-p22-541-cortex-escalation-ratio-live-check-run-16` created from live main `be6fb6c8` (API ref POST; refs API read-back verified).
- **Predecessor gate OPEN:** run 15 (P22-524) MERGED — PR #3509 merged 00:36:39 IST (merge `4a13cbb4`, TP9 VERIFIED 6175703394), verified first-hand.
- **Live proof route:** live Cortex logs, last 48h.

## Method (same as runs 8–15, TASK-P22-448 / TASK-P22-464 / TASK-P22-484 / TASK-P22-496 / TASK-P22-507 / TASK-P22-518 / TASK-P22-524 evidence)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge server 1) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends.
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (send timestamp extracted as ISO prefix only), and no Telegram bot-token-shaped value appeared. Window specified in server-local IST wall times computed on-server from `date` (48 h back from probe start). All probe commands read-only; the window capture file on S1 was written once by the probe.
- Bridge transport was degraded this run (fleet-wide timeouts reported 01:44–02:10 IST by TP7/TP8/TP11/TP13; BE 70 §4), but all four probe calls in this leg completed first-hand (10 s, 28 s, 4 s, 6 s).

## Live leg — first-hand results (probe 2026-12-03T20:50:18Z / 2026-12-04 02:20:18 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3–15), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-02 02:20:20 IST → 2026-12-04 02:20:20 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **2350 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-04 02:20:13 IST**, sha256 `d13872ce9d02846500c00489a2417463b4d97cd1d1f9eb8b241328f7ce854930` (352,699 bytes).
- **Covered inside the defined window: Dec 3 06:43:17 → Dec 4 02:20:13 IST (19 h 36 m 56 s).** The Dec 2 02:20:20 → Dec 3 06:43:17 IST span remains unrecoverable from the journal.
- `journalctl --disk-usage`: **1.0G** (run 15: 1012.2M; run 14: 1004.2M; run 13: 996.2M; run 12: 996.2M; run 11: 976.2M; run 9: 968.2M; run 8: 892.2M).
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as runs 7–15 predicted — covered span grew from 16 h 18 m 32 s (run 15, probe 23:02 IST Dec 3) to 19 h 36 m 56 s (this run, probe 02:20 IST Dec 4), +3 h 18 m 24 s over exactly 3 h 18 m 07 s of wall time (17 s short of 1:1 — within probe-timing rounding); disk use ~1.0G against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **2** — Dec 3 11:48:12 IST (the SAME send runs 7–15 filed) and **Dec 4 00:05:32 IST — NEW since run 15**. Both lines contain `200`.
- `ai_universe` lines in the retained span: **0**.
- Neither send line carries an `escalat` keyword (case-insensitive grep: 0), so **neither trigger is identifiable from the journal** — neither is claimed as an escalation send.
- New this run: the new send at 00:05:32 IST lands **6 h 17 m 20 s after the 17:48:12 dedupe expiry** (11:48:12 send + 6 h dedupe window) and 12 h 17 m 20 s after the previous send. Run 15's "no send in 5 h 13 m 37 s post-expiry" observation is therefore superseded: a send did occur after the dedupe expiry. Whether it is a repeat of the same escalation key (now unsuppressed after expiry) or a different trigger cannot be determined from the journal — the line carries no trigger. Corroboration: TP7's P22-142 post (hub 7391527590) independently records a Telegram message at Dec 4 00:05:31 IST — the same event within 1 s (Telegram-side vs journal timestamp).
- No cumulative claim beyond filed runs is asserted; run 16 stands on its own evidence.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3–15.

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
| **Run 16, defined 48 h window, covered portion (Dec 3 06:43:17 – Dec 4 02:20:13 IST)** | **0** | **2 (11:48:12 — same send as runs 7–15; 00:05:32 Dec 4 — NEW, 200 present; both triggers unidentified)** | retention-limited, boundary still frozen ~06:42 IST |

- **The 48 h ratio is still NOT computable.** The journal retains 19 h 36 m 56 s, not 48 h. In the covered portion: 0 fires, 2 sends of unidentified trigger — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** a second send appeared at 00:05:32 IST Dec 4 (6 h 17 m 20 s after the dedupe expiry); run 15's post-expiry no-send observation no longer holds. The retained window grew +3 h 18 m 24 s with the boundary still frozen — the retention fix is behaving exactly as runs 7–15 predicted. The next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-541-window.log` (2350 lines, sha256 `d13872ce9d02846500c00489a2417463b4d97cd1d1f9eb8b241328f7ce854930`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-541)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator board flip rides the board PR.
- Coordinator call: next 48h-capable Cortex probe earliest Dec 5 ~06:42 IST.
- Flag (not mine to rule): WATCH571 §2 re-slots the #3526 paired verdict M3 → M7 on "M3 never claimed and never filed", but M3's claim post (hub 7391698689, 02:13 IST) and M3's self-check (7391731529) show a claim filed and a verdict run in flight (claim 01:48, verdict body 02:00, live re-probe retries in flight; fuse 02:35 IST). If M3 files inside the fuse, the M7 re-slot (fuse 03:45 IST) collides — coordinator to confirm which verdict stands.

— Muse TP14
