# TASK-P22-753 — Cortex post-#1054 escalation behaviour, 48h log ratio evidence (run 41) — 2026-12-05 ~13:15 IST

## Assignment

- **Task:** Cortex: escalation-ratio live check run 41 — verify post-#1054
  escalation behaviour over the last 48h of live Cortex logs; fires vs
  messages actually sent counted from live logs; ratio filed as evidence.
  (Sequel of run 40, P22-750.)
- **Board:** TASK-P22-753 CLAIMED / owner muse_tp3 (board blob `998c048c`
  read first-hand via git blob this run; live main `1291874f`); branch
  `musetp3/task-p22-753-cortex-run41` @ `7daf100e` (claim hub #3631
  comment 7431273459, 2026-12-05 09:12 IST, after the P22-750 re-slot to
  Muse TP1). Queue: TASK-P22-664 CLAIMED/muse_tp3. TASK-MEM-017
  BLOCKED/muse_tp3 held (Halo key-paste gate, blocker 7200182638).
- **Method:** same as TASK-P22-750 (PR #3800) and TASK-P22-693: S1 Cortex
  journal is the log source; sends are httpx `POST .../sendMessage` INFO
  lines; `ai_universe` fires are failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs nothing per
  cycle).

## 48h window

- **Defined window:** 2026-12-03 13:12 IST → 2026-12-05 13:12 IST.
- **Covered span:** 2026-12-03 13:12:15 IST → 2026-12-05 13:11:29 IST
  (in-window first/last; capture 4,841 lines from Dec 3 13:10:09 to
  Dec 5 13:12:12 IST, probe ran ~13:11 IST). The journal covers the full
  defined window. **No gap this run** (same as runs 40/33).

## Service state — verified first-hand this run (S1, 13:11 IST)

- `Cortex.service`: active / running, Main PID 2565506, NRestarts=0,
  MemoryCurrent 6,524,928 (~6.5 MB), `ActiveEnterTimestamp` Dec 4
  15:01:52 IST. **Same PID as run 40 — no restart since the Dec 4 ~15:00
  stop/start.** Port 8009 LISTEN owned by python PID 2565506.
- Health at capture: Cortex `:8009/health` 200 in 8.23 s (slow — see
  observation 1); Memora `:8002/health` 200 in 0.004 s (PID 2689113,
  NRestarts=0); Inference `:8001/health` 200 in 0.38 s.
- **#1054 fix present in the live code:** `resilience.py` sha256
  `1eb1a83d773d3dba…` (byte-identical to the 12:08 IST probe) with
  `dedupe_window_seconds = 21600.0` at line 1022 (6 h). `sendMessage`
  appears in `resilience.py` plus comment/docstring mentions only in
  `main.py:41` and `agent_budgets.py:343,401` — re-confirmed by grep
  this run.

## Count table — covered span, first-hand (S1 Cortex journal, 4,835 in-window lines of 4,841 captured)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,835** (4,841 captured; 6 outside window excluded) |
| `/ready` probe lines (Inference probe) | **3,710** |
| `/ready` → 200 OK | **3,710 / 3,710** |
| `/ready` non-200 | **0** |
| Mean probe cadence | **46.6 s** (30 s loop + overhead) |
| Max inter-probe gap | **1,566.0 s** (~26.1 min; the Dec 4 restart span, same as run 40) |
| Telegram `sendMessage` POSTs, **in-window** | **7** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **8** (see below) |
| `GET /health` lines | 589 |
| `/api/v1/cortex/risk/report` lines | **0** |
| `ratio-check` lines | **0** |

Keyword lines (8 — run 40 had 6; 2 new this window): the run-40 set
(1 `circuit[ai_universe] CLOSED -> OPEN` Dec 4 14:50:01, 1
`OPEN -> CLOSED` Dec 4 14:52:21, 1 `Background self-healing started`
Dec 4 15:24:44, 3 `self-healing: ensuring the AI Universe client runs
in deterministic fallback` Dec 4 15:38:57/15:57:24/15:58:48) **plus a
second real streak**: `circuit[ai_universe] CLOSED -> OPEN (3
consecutive failures)` Dec 5 12:10:33 and `OPEN -> CLOSED (probe
succeeded)` Dec 5 12:19:37.

Inter-probe gaps (top 3): 1,566.0 s (Dec 4 14:59:28 → 15:25:34, restart
span), **1,220.0 s (Dec 5 11:59:16 → 12:19:36 — new; brackets the
second streak and the run-40 unresponsive span)**, 1,056.0 s (Dec 4
16:00:43 → 16:18:19).

## Sends — all 7, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Dec 04 00:05:32 | 1330430 | 200 OK |
| 2 | Dec 04 06:36:17 | 1330430 | 200 OK |
| 3 | Dec 04 13:28:21 | 1330430 | 200 OK |
| 4 | Dec 04 16:25:16 | 2565506 | 200 OK |
| 5 | Dec 05 00:33:51 | 2565506 | 200 OK |
| 6 | Dec 05 06:36:07 | 2565506 | 200 OK |
| 7 | Dec 05 13:01:21 | 2565506 | 200 OK |

- Sends by PID: 3 on 1330430, 4 on 2565506. Sends 1–6 are run 40's
  sends 2–7 (window shifted +2h06m; run 40's send 1, Dec 3 11:48:12,
  fell out of this window). Send 7 (Dec 5 13:01:21) is **new** — after
  run 40's window closed at 11:06; run 40 predicted "next due ~12:38+
  on cadence" and it landed 13:01:21.
- Intervals: 6h31m, 6h52m, 2h57m, 8h09m, 6h02m, 6h25m — mean ~6h09m
  between sends (≈ 0.16 sends/h). No send is an `ai_universe` identical
  repeat.

## Ratio — filed

- **In-window: 7 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal
  (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered
  span, and the residual send rate (~1 per 6.2 h) is ~32× below the
  pre-fix spam rate — a low rate, not spam. Pre-fix baseline (PR #1054
  body): **247 identical sends / 48h** (`ai_universe` spam, ≈ 5.1/h).
  Post-fix this window: **7 sends / 48h, 0 `ai_universe` fires**.
- **Second streak, again no send:** the Dec 5 12:10:33 → 12:19:37
  `ai_universe` 3-failure streak produced **no send inside the OPEN
  window**; nearest sends are 06:36:07 (~5.5 h before) and 13:01:21
  (~42 min after recovery, on the ~6 h cadence). The dedupe /
  suppression held through a second real streak.

## Attribution — narrowed to the same two paths as run 40

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database`
  / `schema` / `redis` / `agents` (journal-invisible per cycle); or (b)
  budget-breach alert (once per agent per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probes healthy 3,710/3,710 in
     the covered span; both streaks (Dec 4 and Dec 5) produced no send
     inside their OPEN windows.
  2. Ratio-check alert — 0 `ratio-check` lines in-window.
  3. Risk-report path — 0 `/api/v1/cortex/risk/report` lines in-window.

## Observations (not blockers)

1. **Cortex sluggish span, recovered:** run 40 flagged the Cortex API
   unresponsive from ~11:08 IST Dec 5 (after its window closed). This
   run: `/ready` probe gap 11:59:16 → 12:19:36 (1,220 s) with the
   `ai_universe` circuit OPEN 12:10:33 → 12:19:37 inside it, then
   normal cadence resumed; journal tail shows `GET /health` 200 at
   13:12:12 IST and a send at 13:01:21. Cortex `:8009/health` answered
   200 in 8.23 s at 13:11 IST capture — up but slow. No restart
   attempted — coordinator's call. No in-window count is affected
   (probes that landed are 3,710/3,710 200 OK).
2. CD lag unchanged: S2 workspace main `d0c08f2d3` vs live main
   `1291874f` (bridge `get_system_info` this run).

## Reproduction

- Capture: `journalctl -u Cortex.service --since '2026-12-03 07:40:00
  UTC' --no-pager -o short-iso > /tmp/tp3_p22_753_journal.txt` on S1
  via Friday Bridge `run_shell` (server 1, exit 0, 13:11 IST).
- Analysis: `TASK-P22-753-PROBE.py` (this PR) over that export —
  `python3 TASK-P22-753-PROBE.py /tmp/tp3_p22_753_journal.txt` →
  JSON counts above (probe exit 0).

## Status

- Work leg COMPLETE with live evidence in this PR. Paired verdict +
  merge owed (coordinator). Board flip rides the coordinator board PR.
  Implemented/tested here = live-probed; merged / deployed /
  production-verified remain separate coordinator steps.
