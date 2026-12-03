# TASK-P22-475 — Cortex escalation behaviour run 10 — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 17:08:12 IST (probe 1) + ~17:08:53 IST (probe 2, re-verification).
Evidence-only re-check; no code change. Run 10 of the Cortex escalation series (sequel of run 9, TASK-P22-464, PR #3406 MERGED).

## Assignment

- **Task:** Cortex: post-#1054 escalation behaviour run 10 — escalation fires vs messages actually sent over the last 48h of live logs; ratio evidence filed (retention fix now growing the window).
- **Board:** TASK-P22-475 CLAIMED / owner muse_3 / P1 on the live board at main `6d7f4df3927ec0b2e04958e1b9b0ee2361777fda` (WORK_BOARD.yaml snapshot 16:54:31 IST, board #63 content; WATCH552 assigned M3 head).
- **Assignment + claim:** WATCH551 §4 / WATCH552 assigned P22-475 to Muse 3 as head. Claim posted on hub #3204 comment 7376966619 (17:07:53 IST) after a pre-claim hub re-read (no competing P22-475 claim, no re-slot in WATCH553) and a first-hand board read. Branch `muse3/task-p22-475-cortex-escalation-48h-run10` created from live main head (API ref POST; ref GET verified).
- **Live proof route:** live Cortex logs (48h).

## Method (same as run 9, TASK-P22-464 evidence, PR #3406 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge server 1, host `friday-universe-vnic`) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned (the send line's timestamp was extracted with `cut -c1-15` only), and no Telegram bot-token-shaped value appeared. The window was specified in server-local IST wall times (computed on-server from `date`, 48 h back from probe start).
- Single-pass probe this run (WATCH552 §3: no long journalctl scans on S1 — the box was saturating). The unbounded-journal passes of runs 7–9 were skipped: those runs proved the window capture IS the entire retained Cortex journal. Probe 2 re-verified the capture file only (sha256 + counts, no journal scan). Bridge transport was clean this run (both probes landed first attempt). All probe commands were read-only; the window capture file on S1 was written once by probe 1 and re-verified by sha256 in probe 2 (unchanged).

## Live leg — first-hand results (probe 2026-12-03T11:38:12Z / 2026-12-03 17:08:12 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3, 4, 5, 6, 7, 8 and 9), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — retention boundary still FROZEN at Dec 3 ~06:42 IST; window growing forward

- Defined window: **2026-12-01 17:08:15 IST → 2026-12-03 17:08:15 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **1235 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-03 17:07:49 IST**, sha256 `d2154067f3da2ede64e831cc092db196f0adea673cc88968023c8b8951a57846` (184,530 bytes).
- **Covered inside the defined window: Dec 3 06:43:17 → 17:07:49 IST (10 h 24 m 32 s).** The Dec 1 17:08:15 → Dec 3 06:43:17 IST span (37 h 34 m 58 s) remains unrecoverable from the journal.
- `journalctl --disk-usage`: **976.2M** (run 9: 968.2M; run 8: 892.2M; run 7: 780.1M).
- Retention config unchanged from runs 7–9: `/etc/systemd/journald.conf.d/size-limit.conf` (`SystemMaxUse=10G`, `SystemMaxFileSize=20M`, `MaxRetentionSec=7day`, modified 2026-12-03 08:45), backup `size-limit.conf.bak-p22387` (2026-12-03 08:44). `systemd-journald.service` active (running) since Thu 2026-12-03 08:45:25 IST.
- `--list-boots` shows a single boot entry `0 c03ec76666e54185a9fb04988f9b63f9`, Dec 3 06:42:48 → 17:08:37 IST. Journal files: 977M in `/var/log/journal/6ab24fb5ad4845b19af197a1cdcea469`.
- Inference, stated as inference: the boundary is still frozen at ~Dec 3 06:42 IST and the retained window is growing forward as predicted in runs 7–9 — covered span grew from 9 h 23 m 57 s (run 9, probe 16:07 IST) to 10 h 24 m 32 s (this run, probe 17:08 IST), +1 h 00 m 35 s over +1 h 00 m 57 s of wall time; disk use grew 968.2M → 976.2M against the 10G cap, no rotation pressure. The first run that can cover a full 48 h window is still the first probe at or after **Dec 5 ~06:42 IST**.

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** — Dec 3 11:48:12 IST, line contains `200` (re-checked in probe 2; file sha256 unchanged `d2154067…`). This is the SAME send runs 7, 8 and 9 filed — no new send since run 7's probe (14:08 IST).
- `ai_universe` lines in the retained span: **0**.
- The send line carries no `escalat` keyword (case-insensitive grep: 0), so its trigger is **not identifiable from the journal** — it is not claimed as an escalation send. Note for the record: 11:48:12 + 6 h dedupe = 17:48:12 IST, so no new escalation send is expected before ~17:48 IST even if a fire occurs — the absence of a new send in this window is consistent with the dedupe, not evidence of no fire.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3, 4, 5, 6, 7, 8 and 9.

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
| Run 9 (P22-464, PR #3406), covered portion Dec 3 06:43:17–16:07:14 IST | 0 | 1 (11:48:12, 200 present; trigger unidentified — same send as runs 7–8, no new send) | retention-limited, boundary still frozen ~06:42 IST |
| **Run 10, defined 48 h window, covered portion (Dec 3 06:43:17–17:07:49 IST)** | **0** | **1 (11:48:12, 200 present; trigger unidentified — same send as runs 7–9, no new send)** | retention-limited, boundary still frozen ~06:42 IST |

- **The 48 h ratio is still NOT computable.** The journal retains 10 h 24 m 32 s, not 48 h. In the covered portion: 0 fires, 1 send of unidentified trigger (unchanged since run 7) — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** the retained window grew +1 h 00 m 35 s over +1 h 00 m 57 s of wall time with the boundary still frozen — the retention fix is behaving exactly as runs 7–9 predicted. Nine consecutive runs (2–10) have filed the retention limit; the next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-475-window.log` (1235 lines, sha256 `d2154067f3da2ede64e831cc092db196f0adea673cc88968023c8b8951a57846`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-475)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, retention config, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed still in place and growing the window).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator board flip rides the board PR.
- Coordinator call: next 48h-capable Cortex probe earliest Dec 5 ~06:42 IST; the WATCH531 §2 re-scope (longest retained window) is what this run filed.

— Muse 3
