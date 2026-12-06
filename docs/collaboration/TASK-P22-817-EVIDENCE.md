# TASK-P22-817 — Cortex post-#1054 escalation behaviour, 48h log ratio evidence (run 46) — 2026-12-05 ~19:15 IST

## Assignment

- **Task:** Cortex: escalation-ratio live check run 46 — verify post-#1054
  escalation behaviour over the last 48h of live logs; fires vs messages
  actually sent counted from live Cortex logs; ratio filed as evidence.
  (Sequel of run 44, P22-803, Muse 8; run 43, P22-797, TP1; run 42,
  P22-758; run 41, P22-753, TP3; run 30, P22-671, Muse 8.)
- **Board:** TASK-P22-817 CLAIMED / owner muse_1 q3 (queue top-up, muse_1
  dark) on board #142 (live main `9d5be1716`, verified first-hand).
  BE145 §4 re-slotted M16's head to the pool (rides board #144); BE146 §3
  assigns 817 to Muse X3 as head. Claim hub #3631 comment 7438859090.
  Branch `musex3/task-p22-817-cortex-run46` created @ live main
  `9d5be1716` (API 201, ref GET verified).
- **Method:** same as TASK-P22-803 (run 44), TASK-P22-797 (PR #3849),
  TASK-P22-758 (PR #3815), TASK-P22-750 (PR #3800), TASK-P22-693
  (PR #3776) and TASK-P22-11 (PR #2798): S1 Cortex journal is the log
  source; sends are httpx `POST .../sendMessage` INFO lines;
  `ai_universe` fires are failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs nothing
  per cycle).

## 48h window

- **Defined window:** 2026-12-03 19:07 IST → 2026-12-05 19:07 IST.
- **Covered span:** 2026-12-03 19:07:01 IST → 2026-12-05 19:06:53 IST
  (**47h59m52s**, probe ran ~19:07 IST). The journal covers the full
  defined window — first line is 1 s after window start. **No gap this
  run** (same as P22-803 / P22-797 / P22-758 / P22-750 / P22-693;
  contrast P22-11, which lost the first 11h12m to journal rotation).
- **Journal file:** `/tmp/musex3_p22_817_journal.txt` on S1, 4,850 lines,
  763,539 B, sha256
  `1d526cd910420d023b845257d482ce6a637ee77c310a58acd8ee531577a00e52`
  (capture `--since '2026-12-03 13:37:00 UTC' --until '2026-12-05
  13:42:00 UTC'`, exit 0; 1 line past the window end excluded, 4,849
  in-window).

## Service state — verified first-hand this run (S1, ~19:07 IST)

- `Cortex.service`: active / running, Main PID 2565506, NRestarts=0,
  MemoryCurrent 31,358,976 (~30 MB), `ActiveEnterTimestamp` Dec 4
  15:01:52 IST. **Same PID as P22-803 / P22-797 / P22-758 / P22-750 /
  P22-693 — no restart since the Dec 4 ~15:00 stop/start.** Port 8009
  LISTEN owned by python PID 2565506.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1022`)
  with `dedupe_window_seconds = 21600.0` (6 h) — repeated escalations for
  the same subsystem + reason are collapsed inside the window and counted.
  Only production sender remains `EscalationNotifier.deliver()`, reached by
  two paths sharing the one webhook: (a) `SelfHealingSupervisor._escalate()` /
  `_deliver_ratio_alert()` via `_notify`; (b) `WebhookBreachAlertSink`
  (agent budget breaches). `sendMessage` appears in production code only
  in `resilience.py` (the notifier); `main.py` / `agent_budgets.py`
  carry comment/docstring mentions only — re-confirmed by grep this run.

## Count table — covered span, first-hand (S1 Cortex journal, 4,849 in-window lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,849** (4,850 captured; 1 past window end excluded) |
| `/ready` lines total | **3,540** (3,460 httpx Inference probes + 80 Cortex own-access) |
| httpx `/ready` probes → 200 OK | **3,460 / 3,460** |
| httpx `/ready` non-200 | **0** |
| Mean probe cadence | **48.8 s** (30 s loop + overhead) |
| Max inter-probe gap | **1,566.0 s** (~26.1 min; the restart span, see below) |
| 2nd inter-probe gap | **1,220.0 s** (Dec 5 11:59:16 → 12:19:36, contention stall) |
| 3rd inter-probe gap | **1,056.0 s** (Dec 4 16:00:43 → 16:18:19) |
| Telegram `sendMessage` POSTs, **in-window** | **7** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **10** (see below) |
| `GET /health` access lines | 560 |
| `/api/v1/cortex/risk/report` lines | **0** |

Keyword lines (10 — the same 8 as runs 43/44, **plus 2 NEW**): 1
`circuit[ai_universe] CLOSED -> OPEN (3 consecutive failures)` (Dec 4
14:50:01), 1 `circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 4
14:52:21), 1 `Background self-healing started (enabled=True, interval=30s)`
(Dec 4 15:24:44, post-restart), 3 `self-healing: ensuring the AI Universe
client runs in deterministic fallback` WARNINGs (Dec 4 15:38:57, 15:57:24,
15:58:48, all post-restart, PID 2565506), 1 `circuit[ai_universe]
CLOSED -> OPEN (3 consecutive failures)` (Dec 5 12:10:33), 1
`circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 5 12:19:37),
**2 NEW `self-healing: disposing the database connection pool` WARNINGs
(Dec 5 18:20:38, 18:47:07, PID 2565506 — see observation 9).**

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

- Sends by PID: 3 on 1330430, 4 on 2565506. Sends 1–7 are identical to
  runs 43/44's seven — **zero new sends** since run 44's window ended
  (16:25 IST today); the window shift added no send.
- Intervals: 6h31m, 6h52m, 2h57m, 8h09m, 6h02m, 6h25m — mean ~6h09m between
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

## Attribution — narrowed to the same two paths as P22-803 / P22-797 / P22-758 / P22-750 / P22-693 / P22-11

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any
  of the four is journal-invisible); or (b) budget-breach alert (once per
  agent per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probes healthy 3,460/3,460 in the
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
  coordinator. (Carried from P22-671: the `ratio_check` section was ABSENT
  from the self_healing endpoint on two reads — alert state unobservable;
  not re-checked this run, key unavailable.)
- **Structural note (unchanged from P22-803 / P22-797 / P22-758 / P22-750 / P22-693 / P22-11):**
  neither delivery path logs to the journal — no `logger` calls in
  `deliver()` / `_notify()` / `_escalate()` / the sink. The ONLY journal
  trace of any send is httpx's `HTTP Request: POST .../sendMessage` INFO
  line. Journal-based attribution of future sends is impossible by
  construction; the endpoint / ledger is the way.

## Observations (outside the acceptance, filed for the coordinator)

1. **NO new send since run 44.** Same 7 sends; rate unchanged (~1 per
   6.2 h); no `ai_universe` fire attached.
2. **`/health` and `/ready` answer, slower than run 44.** `GET /health`
   200 in 2.59 s from localhost (run 44: 0.018 s); `GET /ready` 200 in
   2.11 s (run 44: 0.32 s). Both 200 OK; the run-40 "Cortex API
   unresponsive" flag continues clearing. No restart was done or
   attempted — coordinator's call.
3. **Contention stall Dec 5 11:59:16 → 12:19:36 (1,220 s, carried from
   runs 43/44).** No `/ready` lines in that span; the stall brackets the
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
5. **Deterministic fallback — 3×, same pattern as P22-803 / P22-797 /
   P22-758 / P22-750 / P22-693 / P22-11.** WARNING `self-healing: ensuring
   the AI Universe client runs in deterministic fallback` at Dec 4
   15:38:57, 15:57:24, 15:58:48 (all post-restart, PID 2565506). No
   escalation and no send is tied to any of them in the journal.
6. **Restart, cause unknown.** The Dec 4 ~15:00 stop/start is the only
   unit transition in the window. No deploy marker in the journal slice.
7. **`/api/v1/cortex/risk/report`: 0 lines this window** (same as P22-803 /
   P22-797; in P22-11's window the endpoint errored intermittently).
8. **Startup-line DSN flag (P22-11 obs. 3) NOT re-checked this run:**
   the startup lines were deliberately not fetched (they print the Oracle
   DSN password in plaintext). The flag stands from P22-11; redaction is
   still owed.
9. **NEW — 2× `self-healing: disposing the database connection pool`
   WARNINGs, Dec 5 18:20:38 and 18:47:07 IST (PID 2565506, journal lines
   4779 / 4808).** First appearance in the run series (runs 43/44 had
   none). No send is tied to either (nearest send 13:01:21, 5h19m
   before the first; no send after). Filed for the coordinator: watch
   whether the pool-dispose warnings recur or precede a send.
10. **Cortex 403 (WATCH653 §4, M16 ruling) NOT touched by this leg.**
    This probe used read-only `run_shell` journal reads on S1, not the
    Cortex MCP `POST initialize` path that returns HTTP 403
    policy_denied. The 403 is a fleet-access defect under coordinator
    diagnosis (WATCH654); no claim is made here about that endpoint.
    M16's "live leg blocked" ruling concerned that MCP path — the
    journal-read leg that carries this task's acceptance works live,
    verified first-hand on claim per BE146 §3. Task is NOT blocked.

## Five states

- implemented N/A (watch task — no code change) / tested YES (live probe,
  read-only, bridge run_shell on S1, 4 calls, exit 0) / merged NO
  (evidence PR to be filed) / deployed N/A (evidence-only, no code change)
  / production-verified — live leg COMPLETE, paired verdict + merge owed
  (coordinator).

## Probe record

- Bridge `run_shell`, Oracle Server 1, probes 2026-12-05 ~19:07 IST
  (preflight), ~19:08 IST (journal capture), ~19:11 IST (analysis),
  ~19:15 IST (cross-checks + code checks). All exit 0. Journal captured
  to `/tmp/musex3_p22_817_journal.txt` on S1 (4,850 lines, 763,539 B,
  sha256 `1d526cd9…00e52`, window `--since '2026-12-03 13:37:00 UTC'
  --until '2026-12-05 13:42:00 UTC'`). Analysis script
  `/tmp/musex3_p22817_analyze.py` (adapted from TP1's P22-797 probe
  script, window shifted to run 46) run on S1, py_compile OK. Counts
  cross-checked by direct grep on S1 (ready 3,541 file / 3,540 in-window;
  httpx /ready 200: 3,461 file / 3,460 in-window; sends 7/7 200;
  keyword lines 10; pool-dispose lines 2).

— Muse X3
