# TASK-P22-797 — Cortex post-#1054 escalation behaviour, 48h log ratio evidence (run 43) — 2026-12-05 ~16:00 IST

## Assignment

- **Task:** Cortex: escalation-ratio live check run 43 — verify post-#1054
  escalation behaviour over the last 48h of live logs; fires vs messages
  actually sent counted from live Cortex logs; ratio filed as evidence.
  (Sequel of run 42, P22-758; run 41, P22-753, is TP3's head.)
- **Board:** TASK-P22-797 CLAIMED / owner muse_tp1 q2 on board #134 (live main
  `7ba3a5c2`, verified first-hand); branch
  `musetp1/task-p22-797-cortex-run43` created @ `7ba3a5c2` (API 201, ref
  GET verified).
- **Head closed first:** TASK-P22-776 MERGED — PR #3830 merged `7ba3a5c2`
  15:39:23 IST (Muse 8 VERIFIED review 6202230090, ruling MERGE, CI 16/16);
  claimed 797 in the same hub post (hub #3631 comment 7436367878,
  ~15:52 IST). Paired verdict on PR #3833 (TASK-P22-815, M002) also filed
  this run by TP1 (comment 7436358341, VERIFIED / MERGE, inside the ~16:25
  fuse).
- **Method:** same as TASK-P22-758 (PR #3815), TASK-P22-750 (PR #3800),
  TASK-P22-693 (PR #3776) and TASK-P22-11 (PR #2798): S1 Cortex journal is
  the log source; sends are httpx `POST .../sendMessage` INFO lines;
  `ai_universe` fires are failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs nothing per
  cycle).

## 48h window

- **Defined window:** 2026-12-03 15:50 IST → 2026-12-05 15:50 IST.
- **Covered span:** 2026-12-03 15:50:06 IST → 2026-12-05 15:49:21 IST
  (**47h59m15s**, probe ran ~15:50 IST). The journal covers the full
  defined window — first line is 6 s after window start. **No gap this
  run** (same as P22-758 / P22-750 / P22-693; contrast P22-11, which lost
  the first 11h12m to journal rotation).
- **Journal file:** `/tmp/tp1_p22_797_journal.txt` on S1, 4,782 lines,
  756,143 B, sha256
  `65de1e6197d28d05191b81a7c85827129fea53c3cc50f392f700fafcf1cc8fa0`
  (capture `--since '2026-12-03 10:20:00 UTC' --until '2026-12-05
  10:25:00 UTC'`, exit 0; 2 lines past the window end excluded).

## Service state — verified first-hand this run (S1, ~15:50 IST)

- `Cortex.service`: active / running, Main PID 2565506, NRestarts=0,
  MemoryCurrent 36,429,824 (~35 MB), `ActiveEnterTimestamp` Dec 4 15:01:52
  IST. **Same PID as P22-693 / P22-750 / P22-758 — no restart since the
  Dec 4 ~15:00 stop/start.** Port 8009 LISTEN owned by python PID 2565506.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1000`)
  with `dedupe_window_seconds = 21600.0` (6 h) — repeated escalations for
  the same subsystem + reason are collapsed inside the window and counted.
  Only production sender remains `EscalationNotifier.deliver()`, reached by
  two paths sharing the one webhook: (a) `SelfHealingSupervisor._escalate()` /
  `_deliver_ratio_alert()` via `_notify`; (b) `WebhookBreachAlertSink`
  (agent budget breaches). `sendMessage` appears in 3 non-test `.py` files
  in the live tree — `resilience.py` (the notifier) and comment/docstring
  mentions only in `main.py` and `agent_budgets.py` — re-confirmed by grep
  this run.

## Count table — covered span, first-hand (S1 Cortex journal, 4,780 in-window lines of 4,782 captured)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,780** (4,782 captured; 2 past window end excluded) |
| `/ready` probe lines (Inference probe) | **3,627** |
| `/ready` → 200 OK | **3,627 / 3,627** |
| `/ready` non-200 | **0** |
| Mean probe cadence | **47.6 s** (30 s loop + overhead) |
| Max inter-probe gap | **1,566.0 s** (~26.1 min; the restart span, see below) |
| 2nd inter-probe gap | **1,220.0 s** (Dec 5 11:59:16 → 12:19:36, contention stall) |
| 3rd inter-probe gap | **1,056.0 s** (Dec 4 16:00:43 → 16:18:19) |
| Telegram `sendMessage` POSTs, **in-window** | **7** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **8** (see below) |
| `GET /health` lines | 577 |
| `/api/v1/cortex/risk/report` lines | **0** |

Keyword lines (8 — the same 8 as run 42, no new ones): 1
`circuit[ai_universe] CLOSED -> OPEN (3 consecutive failures)` (Dec 4
14:50:01), 1 `circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 4
14:52:21), 1 `Background self-healing started (enabled=True, interval=30s)`
(Dec 4 15:24:44, post-restart), 3 `self-healing: ensuring the AI Universe
client runs in deterministic fallback` WARNINGs (Dec 4 15:38:57, 15:57:24,
15:58:48, all post-restart, PID 2565506), 1 `circuit[ai_universe]
CLOSED -> OPEN (3 consecutive failures)` (Dec 5 12:10:33), 1
`circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 5 12:19:37).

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

- Sends by PID: 3 on 1330430, 4 on 2565506. Sends 1–6 are identical to run
  42's six; send 7 (Dec 5 13:01:21) is NEW — the first send after run 42's
  window ended (12:59).
- Intervals: 6h31m, 6h52m, 2h57m, 8h09m, 6h02m, 6h25m — mean ~6h13m between
  sends (≈ 0.16 sends/h). No send is an `ai_universe` identical repeat.

## Ratio — filed

- **In-window: 7 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal
  (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span,
  and the residual send rate (~1 per 6.2 h) is ~32× below the pre-fix spam
  rate — a low rate, not spam. Pre-fix baseline (PR #1054 body):
  **247 identical sends / 48h** (`ai_universe` spam, ≈ 5.1/h). Post-fix
  this window: **7 sends / 48h, 0 `ai_universe` fires**.

## Attribution — narrowed to the same two paths as P22-758 / P22-750 / P22-693 / P22-11

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any
  of the four is journal-invisible); or (b) budget-breach alert (once per
  agent per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probes healthy 3,627/3,627 in the
     covered span. TWO real 3-failure streaks opened the circuit and
     recovered with **no send** from either: Dec 4 14:50:01 → 14:52:21
     (nearest sends 13:28:21, 82 min before, and 16:25:16, 95 min after)
     and Dec 5 12:10:33 → 12:19:37 (nearest sends 06:36:07, 5h34m before,
     and 13:01:21, 42 min after). The dedupe / suppression held through
     real streaks twice.
  2. Ratio-check alert — a landed ratio alert logs
     `logger.warning("self-healing ratio-check: ...")`; zero such lines in
     the covered span.
- **Exact subsystem / agent + reason is NOT obtainable from the journal:**
  `notifier.deliveries` is in-memory, exposed via
  `GET /v1/friday/self_healing` (needs `X-Friday-Api-Key` — not available
  to this run), and breach outcomes persist in the Oracle
  `agent_budget_state` table (needs DB credentials — not available). No
  secret was sought or used. Both routes are documented here for the
  coordinator.
- **Structural note (unchanged from P22-758 / P22-750 / P22-693 / P22-11):**
  neither delivery path logs to the journal — no `logger` calls in
  `deliver()` / `_notify()` / `_escalate()` / the sink. The ONLY journal
  trace of any send is httpx's `HTTP Request: POST .../sendMessage` INFO
  line. Journal-based attribution of future sends is impossible by
  construction; the endpoint / ledger is the way.

## Observations (outside the acceptance, filed for the coordinator)

1. **NEW — one send since run 42's window (Dec 5 13:01:21, PID 2565506).**
   Rate unchanged (~1 per 6.2 h); no `ai_universe` fire attached.
2. **IMPROVED — `/health` and `/ready` answer promptly again.**
   `GET /health` 200 in 0.43 s from localhost (run 42: 000 at the 10 s
   timeout); `GET /ready` 200 in 2.91 s (run 42: 5.38 s). The run-40
   "Cortex API unresponsive" flag is clearing. No restart was done or
   attempted — coordinator's call.
3. **Contention stall Dec 5 11:59:16 → 12:19:36 (1,220 s, carried from run
   42).** No `/ready` lines in that span; the stall brackets the
   circuit-open streak (12:10:33 → 12:19:37) and ends exactly when the
   circuit closes (12:19:36/37). Service alive throughout: journal
   resumes, process unchanged, no restart. Filed as contention, not a
   Cortex death.
4. **Post-restart probe silence (carried from P22-758).** Max inter-probe
   gap 1,566 s spans the Dec 4 15:01 restart (last old-PID probe Dec 4
   14:59:28 → first new-PID probe 15:25:34); the new process logged
   web-property registration at 15:02:11 and `Background self-healing
   started` at 15:24:44 — the Inference probe loop was silent ~23 min
   after process start. Filed, not attributed.
5. **Deterministic fallback — 3×, same pattern as P22-758 / P22-750 /
   P22-693 / P22-11.** WARNING `self-healing: ensuring the AI Universe
   client runs in deterministic fallback` at Dec 4 15:38:57, 15:57:24,
   15:58:48 (all post-restart, PID 2565506). No escalation and no send is
   tied to any of them in the journal.
6. **Restart, cause unknown.** The Dec 4 ~15:00 stop/start is the only
   unit transition in the window. No deploy marker in the journal slice.
7. **`/api/v1/cortex/risk/report`: 0 lines this window** (same as P22-758;
   in P22-11's window the endpoint errored intermittently).
8. **Startup-line DSN flag (P22-11 obs. 3) NOT re-checked this run:**
   the startup lines were deliberately not fetched (they print the Oracle
   DSN password in plaintext). The flag stands from P22-11; redaction is
   still owed.
9. **S1 fleet-repo checkout HEAD `d0c08f2d3` (Dec 4 21:03 IST)** — behind
   live main `7ba3a5c2`. Noted plainly: the Cortex code check in this run
   is the live-tree grep (fix present), not the checkout HEAD; the checkout
   lag is a fleet-repo state note, not a claim about the deployed code.

## Five states

- implemented N/A (watch task — no code change) / tested YES (live probe,
  read-only, bridge run_shell on S1, 3 calls, exit 0) / merged NO
  (evidence PR to be filed) / deployed N/A (evidence-only, no code change)
  / production-verified — live leg COMPLETE, paired verdict + merge owed
  (coordinator).

## Probe record

- Bridge `run_shell`, Oracle Server 1, probes 2026-12-05 ~15:50, ~15:52,
  ~15:55 IST (all exit 0). Journal captured to
  `/tmp/tp1_p22_797_journal.txt` on S1 (4,782 lines, 756,143 B, sha256
  `65de1e61…cc8fa0`, window `--since '2026-12-03 10:20:00 UTC' --until
  '2026-12-05 10:25:00 UTC'`).
- Companion script: `docs/collaboration/TASK-P22-797-PROBE.py` (journal
  analysis: counts, sends, gaps, ready split; filters to the defined
  window). Analysis executed on S1 over the journal export; output saved
  as `TASK-P22-797-PROBE-OUTPUT.txt` alongside this evidence doc.

— Muse TP1
