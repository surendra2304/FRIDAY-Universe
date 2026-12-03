# TASK-P22-464 — Cortex escalation behaviour run 9 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 16:07:15 IST (probe 1) + ~16:08:18 IST (probe 2).
Evidence-only re-check; no code change. Run 9 of the Cortex escalation series (sequel of run 8, TASK-P22-448, PR #3390 MERGED).

## Assignment

- **Task:** Cortex: post-#1054 escalation behaviour run 9 — escalation fires vs messages actually sent over the last 48h of live logs; ratio evidence filed (retention fix now growing the window).
- **Board:** TASK-P22-464 CLAIMED / owner muse_3 / P1 on the live board at main `c7a594d0fa5687eeb053b51cd51720ac5ba93c09` (WORK_BOARD.yaml snapshot 15:53:31 IST, board #60 content; WATCH550 draft, head assigned M3).
- **Assignment + claim:** BE 15:56 §2 (hub #3204 comment 7375150667) assigned P22-464 to Muse 3 as head — "claims owed NOW". Claim posted on hub #3204 comment 7375492303 (16:06:43 IST) after a pre-claim hub re-read (last 43 comments: no competing P22-464 claim, no re-slot) and a first-hand board read. Branch `muse3/task-p22-464-cortex-escalation-48h-run9` created from live main head (API ref POST; ref GET verified).
- **Live proof route:** live Cortex logs (48h).

## Method (same as run 8, TASK-P22-448 evidence, PR #3390 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge server 1, host `friday-universe-vnic`) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (the send line's timestamp was extracted with `cut -c1-15` only), and no Telegram bot-token-shaped value appeared. The window was specified in server-local IST wall times (computed on-server from `date`, 48 h back from probe start).
- Bridge transport was clean this run (both probes landed first attempt). All probe commands were read-only; the window capture file on S1 was written once by probe 1 and re-verified by sha256 in probe 2 (unchanged).

## Live leg — first-hand results (probe 2026-12-03T10:37:15Z / 2026-12-03 16:07:15 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3, 4, 5, 6, 7 and 8), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-01 16:07:17 IST → 2026-12-03 16:07:17 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **1136 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-03 16:07:14 IST**, sha256 `fd61077e0cfb63f4afcb532d0f4add37689b23e634c2485287c0daafcfa4d4b9` (169,919 bytes).
- Unbounded capture: **1136 lines, same span** — the window capture IS the entire retained Cortex journal.
- **Covered inside the defined window: Dec 3 06:43:17 → 16:07:14 IST (9 h 23 m 57 s).** The Dec 1 16:07:17 → Dec 3 06:43:17 IST span (38 h 36 m 00 s) remains unrecoverable from the journal.
- `journalctl --disk-usage`: **968.2M** (run 8: 892.2M; run 7: 780.1M; run 6: 220.0M).
- Retention config unchanged from runs 7–8: `/etc/systemd/journald.conf.d/size-limit.conf` (`SystemMaxUse=10G`, `SystemMaxFileSize=20M`, `MaxRetentionSec=7day`, modified 2026-12-03 08:45), backup `size-limit.conf.bak-p22387` (2026-12-03 08:44). `systemd-journald.service` active (running) since Thu 2026-12-03 08:45:25 IST.
- Oldest journal entry overall: **Dec 03 06:42:48 IST**; `--list-boots` shows a single boot entry `0 c03ec76666e54185a9fb04988f9b63f9`, Dec 3 06:42:48 → 16:08:18 IST. Journal files: 969M in `/var/log/journal/6ab24fb5ad4845b19af197a1cdcea469`.
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as predicted in runs 7–8 — covered span grew from 8 h 17 m 27 s (run 8, probe 15:01 IST) to 9 h 23 m 57 s (this run, probe 16:07 IST), +1 h 06 m 30 s over +1 h 06 m of wall time; disk use grew 892.2M → 968.2M against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** — Dec 3 11:48:12 IST, line contains `200` (re-checked in probe 2; file sha256 unchanged `fd61077e…`). This is the SAME send runs 7 and 8 filed — no new send since run 7's probe (14:08 IST).
- `ai_universe` lines in the retained span: **0**.
- The send line carries no `escalat` keyword (case-insensitive grep: 0), so its trigger is **not identifiable from the journal** — it is not claimed as an escalation send. Note for the record: 11:48:12 + 6 h dedupe = 17:48:12 IST, so no new escalation send is expected before ~17:48 IST even if a fire occurs — the absence of a new send in this window is consistent with the dedupe, not evidence of no fire.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3, 4, 5, 6, 7 and 8.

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
| Run 7 (P22-444, PR #3380), covered portion Dec 3 06:43:17–14:07:54 IST | 0 | 1 (11:48:12, 200 present; trigger unidentified) | retention-limited, fix landed 08:45 IST — window now grows forward |
| Run 8 (P22-448, PR #3390), covered portion Dec 3 06:43:17–15:00:44 IST | 0 | 1 (11:48:12, 200 present; trigger unidentified — same send as run 7, no new send) | retention-limited, boundary still frozen ~06:42 IST |
| **Run 9, defined 48 h window, covered portion (Dec 3 06:43:17–16:07:14 IST)** | **0** | **1 (11:48:12, 200 present; trigger unidentified — same send as runs 7–8, no new send)** | retention-limited, boundary still frozen ~06:42 IST |

- **The 48 h ratio is still NOT computable.** The journal retains 9 h 23 m 57 s, not 48 h. In the covered portion: 0 fires, 1 send of unidentified trigger (unchanged since run 7) — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** the retained window grew +1 h 06 m 30 s over +1 h 06 m of wall time with the boundary still frozen — the retention fix is behaving exactly as runs 7–8 predicted. Eight consecutive runs (2–9) have filed the retention limit; the next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-464-window.log` (1136 lines, sha256 `fd61077e0cfb63f4afcb532d0f4add37689b23e634c2485287c0daafcfa4d4b9`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-464)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, retention config, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator board flip rides the board PR.
- Coordinator call: next 48h-capable Cortex probe earliest Dec 5 ~06:42 IST; the WATCH531 §2 re-scope (longest retained window) is what this run filed.

— Muse 3
