# TASK-P22-693 — Cortex post-#1054 escalation behaviour, 48h log ratio evidence (run 33) — 2026-12-05 ~07:45 IST

## Assignment

- **Task:** Cortex: escalation-ratio live check run 33 — verify post-#1054
  escalation behaviour over the last 48h of live logs; fires vs messages
  actually sent counted from live Cortex logs; ratio filed as evidence.
  (Sequel of run 32, P22-683.)
- **Board:** TASK-P22-693 CLAIMED / owner muse_tp1 on board #118 (live main
  `a7ebb8cf` at claim; blob `c1c27779`); branch
  `musetp1/task-p22-693-cortex-escalation-48h` created @ `a7ebb8cf` (API 201).
- **Head closed first:** TASK-P22-659 MERGED — PR #3765 merged `7d11d04b`
  07:26:49 IST (M6 VERIFIED review 6199504545, filed 07:13:42 IST, inside
  ~07:15 fuse, ruling MERGE); claimed 693 in the same hub post (hub #3631
  comment 7429821937).
- **Method:** same as TASK-P22-11 (PR #2798) and TASK-P9-04 (PR #2522): S1
  Cortex journal is the log source; sends are httpx
  `POST .../sendMessage` INFO lines; `ai_universe` fires are failure-streak
  escalation triggers, journal-invisible except through sends (the supervisor
  logs nothing per cycle).

## 48h window

- **Defined window:** 2026-12-03 07:35 IST → 2026-12-05 07:35 IST.
- **Covered span:** 2026-12-03 07:35:27 IST → 2026-12-05 07:31:33 IST
  (**47h56m06s**, probe ran 07:31:32 IST). The journal covers the full
  defined window — first line is 27 s after window start. **No gap this
  run** (contrast P22-11, which lost the first 11h12m to journal rotation).

## Service state — verified first-hand this run (S1, 07:31–07:35 IST)

- `Cortex.service`: active / running, Main PID 2565506, NRestarts=0,
  MemoryCurrent 23,928,832 (~23 MB), `GET /health` 200 (`status healthy`,
  `version 2.1.0`).
- **Restart inside the window:** stop/start ~Dec 4 14:59–15:01 IST
  (old PID 1330430 → new PID 2565506, ActiveEnterTimestamp Dec 4 15:01:52
  IST). NRestarts=0, so a manual stop/start, not an automatic restart.
  Last old-PID lines are normal 200 probes (no crash evidence in the
  visible lines); cause unknown, no deploy marker in the journal slice.
  Same PID 2565506 / timestamp reported independently by M9 (P22-734) and
  M20 (P22-384).
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1000`)
  with `dedupe_window_seconds = 21600.0` (6 h) — repeated escalations for
  the same subsystem + reason are collapsed inside the window and counted.
  Only production sender remains `EscalationNotifier.deliver()`, reached by
  two paths sharing the one webhook: (a) `SelfHealingSupervisor._escalate()` /
  `_deliver_ratio_alert()` via `_notify`; (b) `WebhookBreachAlertSink`
  (agent budget breaches). `sendMessage` appears only in `resilience.py`
  among non-test `.py` files in the live tree — re-confirmed by grep this
  run.

## Count table — covered span, first-hand (S1 Cortex journal, 5,007 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **5,007** |
| `/ready` probe lines (Inference probe) | **3,880** |
| `/ready` → 200 OK | **3,880 / 3,880** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 172,000 s / 3,880 ≈ **44.5 s** (30 s loop + overhead) |
| Max inter-probe gap | **1,566.0 s** (~26.1 min; the restart span, see below) |
| Telegram `sendMessage` POSTs, **in-window** | **7** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **6** (see below) |
| `GET /health` lines | 617 |
| `/api/v1/cortex/risk/report` lines | **0** |

Keyword lines (6): 1 `circuit[ai_universe] CLOSED -> OPEN (3 consecutive
failures)` (Dec 4 14:50:01), 1 `circuit[ai_universe] OPEN -> CLOSED (probe
succeeded)` (Dec 4 14:52:21), 1 `Background self-healing started
(enabled=True, interval=30s)` (Dec 4 15:24:44, post-restart), 3
`self-healing: ensuring the AI Universe client runs in deterministic
fallback` WARNINGs (Dec 4 15:38:57, 15:57:24, 15:58:48, all post-restart,
PID 2565506).

## Sends — all 7, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Dec 03 11:48:12 | 1330430 | 200 OK |
| 2 | Dec 04 00:05:32 | 1330430 | 200 OK |
| 3 | Dec 04 06:36:17 | 1330430 | 200 OK |
| 4 | Dec 04 13:28:21 | 1330430 | 200 OK |
| 5 | Dec 04 16:25:16 | 2565506 | 200 OK |
| 6 | Dec 05 00:33:51 | 2565506 | 200 OK |
| 7 | Dec 05 06:36:07 | 2565506 | 200 OK |

- Sends by PID: 4 on 1330430, 3 on 2565506. Sends 6 and 7 are the 16th and
  17th Telegram messages independently tracked by TP7 (00:33:50 and
  06:36:06 IST — matches the journal's inner timestamps).
- Intervals: 12h17m, 6h31m, 6h52m, 2h57m, 8h09m, 6h02m — mean ~7h08m
  between sends (≈ 0.14 sends/h). No send is an `ai_universe` identical
  repeat.

## Ratio — filed

- **In-window: 7 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal
  (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span,
  and the residual send rate (~1 per 7.1 h) is ~35× below the pre-fix spam
  rate — a low rate, not spam. Pre-fix baseline (PR #1054 body):
  **247 identical sends / 48h** (`ai_universe` spam, ≈ 5.1/h). Post-fix
  this window: **7 sends / 48h, 0 `ai_universe` fires**.

## Attribution — narrowed to the same two paths as P22-11

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any
  of the four is journal-invisible); or (b) budget-breach alert (once per
  agent per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probes healthy 3,880/3,880 in the
     covered span. The one `ai_universe` 3-failure streak (circuit
     CLOSED → OPEN Dec 4 14:50:01, recovered OPEN → CLOSED 14:52:21)
     produced **no send**: nearest sends are 13:28:21 (82 min before) and
     16:25:16 (95 min after). The dedupe / suppression held through a real
     streak.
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
- **Structural note (unchanged from P22-11):** neither delivery path logs
  to the journal — no `logger` calls in `deliver()` / `_notify()` /
  `_escalate()` / the sink. The ONLY journal trace of any send is httpx's
  `HTTP Request: POST .../sendMessage` INFO line. Journal-based attribution
  of future sends is impossible by construction; the endpoint / ledger is
  the way.

## Observations (outside the acceptance, filed for the coordinator)

1. **Post-restart probe silences.** Max inter-probe gap 1,566 s spans the
   restart (last old-PID probe Dec 4 14:59:28 → first new-PID probe
   15:25:33), but the new process logged web-property registration at
   15:02:11 and `Background self-healing started` at 15:24:44 — the
   Inference probe loop was silent ~23 min after process start. Two more
   long silences followed in the first ~80 min after restart: 1,056 s
   (16:00:43 → 16:18:19) and 671 s (15:25:34 → 15:36:45). Outside the
   restart hour the loop runs at its normal cadence. Filed, not attributed
   (S1 was under memory pressure in this period per WATCH628 §2, but no
   causal link is proven from the journal).
2. **AI Universe circuit event with no send (above).** A real 3-failure
   streak opened the `ai_universe` circuit for 2m20s and recovered with no
   escalation send — the first such streak observed in a run window since
   P22-11 recorded none. The fix held.
3. **Deterministic fallback — 3×, same pattern as P22-11.** WARNING
   `self-healing: ensuring the AI Universe client runs in deterministic
   fallback` at Dec 4 15:38:57, 15:57:24, 15:58:48 (all post-restart, PID
   2565506). No escalation and no send is tied to any of them in the
   journal.
4. **Restart, cause unknown.** The Dec 4 ~15:00 stop/start is the only
   unit transition in the window. No deploy marker in the journal slice.
5. **`/api/v1/cortex/risk/report`: 0 lines this window.** In P22-11's
   window the endpoint errored intermittently (500/403/401); it was not
   called at all in this window.
6. **Startup-line DSN flag (P22-11 obs. 3) NOT re-checked this run:**
   the startup lines were deliberately not fetched (they print the Oracle
   DSN password in plaintext). The flag stands from P22-11; redaction is
   still owed.

## Five states

- implemented YES / tested YES (counts + code read first-hand this run) /
  merged NO (evidence PR to be filed) / deployed N/A (evidence-only, no
  code change) / production-verified — live leg COMPLETE, paired verdict +
  merge owed (coordinator).

## Probe record

- Bridge `run_shell`, Oracle Server 1, probe 2026-12-05 07:31:32 IST
  (02:01:32 UTC), exit 0. Journal captured to
  `/tmp/tp1_p22_693_journal.txt` on S1 (5,007 lines, window
  `--since '2026-12-03 02:05:00 UTC' --until '2026-12-05 02:10:00 UTC'`).
- Companion script: `docs/collaboration/TASK-P22-693-PROBE.py` (journal
  analysis: counts, sends, gaps, ready split).
