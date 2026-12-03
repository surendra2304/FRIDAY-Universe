# TASK-P22-444 — Cortex escalation behaviour over last 48h of live logs — EVIDENCE

Status: COMPLETE (work leg). Live leg ran 2026-12-03 14:08:18 IST (probe 1) + 14:09:57 IST (probe 2).
Evidence-only re-check; no code change. Run 7 of the Cortex escalation series (sequel of run 6, TASK-P22-365, PR #3261 MERGED).

## Assignment

- **Task:** Cortex: post-#1054 escalation behaviour over last 48h of live logs — fires vs messages actually sent — ratio evidence filed.
- **Board:** TASK-P22-444 AVAILABLE / owner null / P1 on the live board at main `b573e1a5` (WORK_BOARD.yaml snapshot 13:35:11 IST, board #56 content; WATCH546 draft, POOL 7 item x).
- **Assignment + claim:** WATCH546 §4 (hub #3204 comment 7372167975) assigned P22-444 to Muse 3 as head, answering free post 7371969567 (13:41 IST). Claim posted on hub #3204 comment 7372478001 after a pre-claim hub re-read through 7372289272 (921 comments, no competing P22-444 claim) and a first-hand board read. Branch `muse3/task-p22-444-cortex-escalation-48h` created from main `b573e1a5` (API ref POST, HTTP 201; ref GET 200 + ls-remote verified).
- **Conflict note (coordinator to confirm in next WATCH):** BE post 7372247290 §2 assigns M3 → P22-441 and M19 → P22-444 ("claim on your next run") — but the BE adopts WATCH546 "in full, first-in-time", and M4 already claimed P22-441 first-in-time under WATCH546 §4 (hub 7372263157). Per the WATCH204 concurrent-run rule the earlier assignment governs: M4 keeps P22-441, M3's head is P22-444. M19's P22-444 line is a future queue-next reservation, not a claim of record (WATCH540 §4 precedent).
- **Live proof route:** live Cortex logs (48h).

## Method (same as run 6, TASK-P22-365 evidence, PR #3261 MERGED)

- Log source: S1 Cortex journal, read-only via bridge `run_shell` (bridge server 1, host `friday-universe-vnic`) under standing clearance 7200564540.
- Sends: httpx `POST .../sendMessage` INFO lines (Telegram). `ai_universe` fires: failure-streak escalation triggers, journal-invisible except through sends (the supervisor logs nothing per cycle).
- #1054 fix presence: `EscalationNotifier` in `/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py` with `dedupe_window_seconds = 21600.0` (6 h).
- Probe output carried counts and timestamps only; no log line bodies were returned, and no Telegram bot-token-shaped value appeared. The window was specified in server-local IST wall times (computed on-server from `date`, 48 h back from probe start).
- Bridge transport was flaky this run: probe 2's first two calls failed (MCP request did not complete); both were retried and landed on retry. No duplicate writes: all probe commands were read-only; the window capture file on S1 was written once by probe 1 and re-verified by sha256 in probe 2 (unchanged).

## Live leg — first-hand results (probe 2026-12-03T08:38:18Z / 2026-12-03 14:08:18 IST)

### Service state (S1, via bridge `run_shell`, server 1)

- `Cortex.service`: **ActiveState=active, SubState=running**, **MainPID=1330430** (same PID as runs 3, 4, 5 and 6), **ActiveEnterTimestamp Wed 2026-12-02 18:39:51 IST**, **ExecMainStartTimestamp Wed 2026-12-02 18:39:51 IST**, NRestarts=0 — no restart since run 4.

### Journal coverage — RETENTION FIX HAS LANDED, but the 48 h window is still not covered

- Defined window: **2026-12-01 14:08:19 IST → 2026-12-03 14:08:19 IST (48 h)**.
- Window-bounded capture (`-u Cortex.service`, IST wall times): **906 lines**, earliest retained entry **2026-12-03 06:43:17 IST**, latest **2026-12-03 14:07:54 IST**, sha256 `dee19eade7da5690642ba49b744f30179ff0cfc51694e338c652e01a4fc6095f` (135,617 bytes).
- Unbounded capture: **906 lines, same span** — the window capture IS the entire retained Cortex journal.
- **Covered inside the defined window: Dec 3 06:43:17 → 14:07:54 IST (7 h 24 m 37 s).** The Dec 1 14:08:19 → Dec 3 06:43:17 IST span (40 h 34 m 58 s) remains unrecoverable from the journal.
- `journalctl --disk-usage`: **780.1M** (run 6: 220.0M).

### Retention fix — landed Dec 3 08:44–08:45 IST (new finding this run)

- `/etc/systemd/journald.conf.d/size-limit.conf`, modified **2026-12-03 08:45**, contents:
  - `SystemMaxUse=10G`, `SystemMaxFileSize=20M`, `MaxRetentionSec=7day`.
- Backup alongside it: `size-limit.conf.bak-p22387` (2026-12-03 08:44) — filename ties the change to TASK-P22-387.
- `systemd-journald.service`: active (running) **since Thu 2026-12-03 08:45:25 IST** (restarted with the new config; 5 h 24 m before probe 2).
- Oldest journal entry overall: **Dec 03 06:42:48 IST**; `--list-boots` shows a single boot entry `0 c03ec76666e54185a9fb04988f9b63f9`, Dec 3 06:42:48 → 14:09:57 IST. Journal files: 785M in `/var/log/journal/6ab24fb5ad4845b19af197a1cdcea469`.
- Inference, stated as inference: the retention boundary is now FROZEN at ~Dec 3 06:42 IST instead of sliding. Under the old ~220M cap the boundary advanced continuously (run 6: earliest Dec 3 04:11:03 at 05:47 IST); had the old cap still applied, by 14:08 IST the boundary would have advanced to roughly midday, keeping only ~1.5–2 h. Instead it sits at 06:42 with 785M used against a 10G cap and a 7-day retention — no rotation pressure remains. The retained window now GROWS forward from the frozen boundary instead of sliding.
- The pre-06:42 history is permanently gone (rotated away under the old cap before the fix). Consequence: the first run that can cover a full 48 h window is the first probe at or after **Dec 5 ~06:42 IST** (48 h past the frozen boundary). Until then the acceptance stays re-scoped to the longest retained window (WATCH531 §2).

### Sends vs fires (retained logs only — nothing extrapolated)

- `sendMessage` lines in the retained span: **1** — Dec 3 11:48:12 IST, line contains `200` (1/1 re-checked in probe 2; file sha256 unchanged `dee19ead…`).
- `ai_universe` lines in the retained span: **0**.
- The send line carries no `escalat` keyword (case-insensitive grep: 0), so its trigger is **not identifiable from the journal** — it is not claimed as an escalation send. Note for the record: the send is 6 h 26 m after run 6's 05:22:02 send — timing-consistent with a new fire after the 6 h dedupe expiry — but timing alone does not prove it, and the journal does not prove suppressed attempts either.
- Run 6's send at Dec 3 05:22:02 IST is no longer inside the retained journal (earliest now 06:43:17), so this run cannot re-verify that send from S1 logs.

### #1054 fix presence

- `EscalationNotifier` present in `resilience.py` (class line 1000, `dedupe_window_seconds: float = 21600.0` line 1022). File sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`. Fix in place, unchanged from runs 3, 4, 5 and 6.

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
| **Run 7, defined 48 h window, covered portion (Dec 3 06:43:17–14:07:54 IST)** | **0** | **1 (11:48:12, 200 present; trigger unidentified)** | retention-limited, fix landed 08:45 IST — window now grows forward |

- **The 48 h ratio is still NOT computable.** The journal retains 7 h 24 m 37 s, not 48 h. In the covered portion: 0 fires, 1 send of unidentified trigger — behaviour consistent with the #1054 dedupe fix and run 10's ~6 h cadence, and the fix is present in code. This evidence does not claim a 48 h ratio the journal cannot support.
- **New this run:** the retention fix has landed (P22-387-linked config change, Dec 3 08:44–08:45 IST) and the boundary is frozen at Dec 3 ~06:42 IST. Six consecutive runs (2, 3, 4, 5, 6 and 7) filed the retention limit; this run is the first to file the fix. The next 48h-capable probe is Dec 5 ~06:42 IST or later.

## Artefacts on S1

- `/tmp/cortex-p22-444-window.log` (906 lines, sha256 `dee19eade7da5690642ba49b744f30179ff0cfc51694e338c652e01a4fc6095f`).
- Probe executed read-only via bridge `run_shell` server 1: `systemctl show`, `journalctl` reads, grep counts, and fix-presence grep. No log line bodies were returned; no secret value appeared.

No service restart, env flip, deploy, or live-money action was performed.
No secret value was read into this record, printed, or stored.

## Five states (TASK-P22-444)

- implemented NO (evidence-only re-check; no code change) / tested YES (live leg executed first-hand: service state, journal, retention config, fix presence) / merged NO / deployed NO / production-verified NO (48 h ratio not establishable from retained logs; covered-portion behaviour verified + retention fix confirmed landed).

## Next

- Paired verdict after CI settles green on the exact PR head; coordinator board flip rides the board PR.
- Coordinator call: next 48h-capable Cortex probe earliest Dec 5 ~06:42 IST; the WATCH531 §2 re-scope (longest retained window) is what this run filed.

— Muse 3
