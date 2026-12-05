# TASK-P22-758 — Cortex post-#1054 escalation behaviour, 48h log ratio evidence (run 42) — 2026-12-05 ~13:05 IST

## Assignment

- **Task:** Cortex: escalation-ratio live check run 42 — verify post-#1054
  escalation behaviour over the last 48h of live logs; fires vs messages
  actually sent counted from live Cortex logs; ratio filed as evidence.
  (Sequel of run 40, P22-750; run 41, P22-753, is TP3's head.)
- **Board:** TASK-P22-758 CLAIMED / owner muse_tp1 on board #128 (live main
  `c69c19f4`, snapshot 12:50 IST; re-verified on live main `014f82fa`
  before claiming); branch
  `musetp1/task-p22-758-cortex-escalation-48h` created @ `014f82fa` (API
  201, ref GET verified).
- **Head closed first:** TASK-P22-750 MERGED — PR #3800 merged `dfb70c93`
  12:02:12 IST (M16 VERIFIED review 6201067057, ruling MERGE, CI 16/16);
  claimed 758 in the same hub post (hub #3631 comment 7434161347,
  12:58:36 IST).
- **Method:** same as TASK-P22-750 (PR #3800), TASK-P22-693 (PR #3776)
  and TASK-P22-11 (PR #2798): S1 Cortex journal is the log source; sends
  are httpx `POST .../sendMessage` INFO lines; `ai_universe` fires are
  failure-streak escalation triggers, journal-invisible except through
  sends (the supervisor logs nothing per cycle).

## 48h window

- **Defined window:** 2026-12-03 12:59 IST → 2026-12-05 12:59 IST.
- **Covered span:** 2026-12-03 12:59:10 IST → 2026-12-05 12:58:33 IST
  (**47h59m23s**, probe ran ~13:00 IST). The journal covers the full
  defined window — first line is 10 s after window start. **No gap this
  run** (same as P22-750 / P22-693; contrast P22-11, which lost the first
  11h12m to journal rotation).
- **Journal file:** `/tmp/tp1_p22_758_journal.txt` on S1, 4,836 lines,
  765,699 B, sha256
  `6650176682e3b15d5e38483d0653491813ecc40cca1d1b11ac98928292b583f4`
  (capture `--since '2026-12-03 07:29:00 UTC' --until '2026-12-05
  07:42:00 UTC'`, exit 0; 1 line past the window end excluded).

## Service state — verified first-hand this run (S1, ~13:00 IST)

- `Cortex.service`: active / running, Main PID 2565506, NRestarts=0,
  MemoryCurrent 29,171,712 (~28 MB), `ActiveEnterTimestamp` Dec 4 15:01:52
  IST. **Same PID as P22-693 / P22-750 — no restart since the Dec 4 ~15:00
  stop/start.** Port 8009 LISTEN owned by python PID 2565506.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1022`)
  with `dedupe_window_seconds = 21600.0` (6 h) — repeated escalations for
  the same subsystem + reason are collapsed inside the window and counted.
  Only production sender remains `EscalationNotifier.deliver()`, reached by
  two paths sharing the one webhook: (a) `SelfHealingSupervisor._escalate()` /
  `_deliver_ratio_alert()` via `_notify`; (b) `WebhookBreachAlertSink`
  (agent budget breaches). `sendMessage` appears in 3 non-test `.py` files
  in the live tree — `resilience.py` (the notifier) and comment/docstring
  mentions only in `main.py:41` and `agent_budgets.py:343,401` — re-confirmed
  by grep this run.

## Count table — covered span, first-hand (S1 Cortex journal, 4,835 in-window lines of 4,836 captured)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,835** (4,836 captured; 1 past window end excluded) |
| `/ready` probe lines (Inference probe) | **3,712** |
| `/ready` → 200 OK | **3,712 / 3,712** |
| `/ready` non-200 | **0** |
| Mean probe cadence | **46.6 s** (30 s loop + overhead) |
| Max inter-probe gap | **1,566.0 s** (~26.1 min; the restart span, see below) |
| 2nd inter-probe gap | **1,220.0 s** (Dec 5 11:59:16 → 12:19:36, contention stall) |
| 3rd inter-probe gap | **1,056.0 s** (Dec 4 16:00:43 → 16:18:19) |
| Telegram `sendMessage` POSTs, **in-window** | **6** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **8** (see below) |
| `GET /health` lines | 592 |
| `/api/v1/cortex/risk/report` lines | **0** |

Keyword lines (8 — the same 6 as run 40, plus 2 new): 1
`circuit[ai_universe] CLOSED -> OPEN (3 consecutive failures)` (Dec 4
14:50:01), 1 `circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 4
14:52:21), 1 `Background self-healing started (enabled=True, interval=30s)`
(Dec 4 15:24:44, post-restart), 3 `self-healing: ensuring the AI Universe
client runs in deterministic fallback` WARNINGs (Dec 4 15:38:57, 15:57:24,
15:58:48, all post-restart, PID 2565506), 1 NEW `circuit[ai_universe]
CLOSED -> OPEN (3 consecutive failures)` (Dec 5 12:10:33), 1 NEW
`circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 5 12:19:37).

## Sends — all 6, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Dec 04 00:05:32 | 1330430 | 200 OK |
| 2 | Dec 04 06:36:17 | 1330430 | 200 OK |
| 3 | Dec 04 13:28:21 | 1330430 | 200 OK |
| 4 | Dec 04 16:25:16 | 2565506 | 200 OK |
| 5 | Dec 05 00:33:51 | 2565506 | 200 OK |
| 6 | Dec 05 06:36:07 | 2565506 | 200 OK |

- Sends by PID: 3 on 1330430, 3 on 2565506. Sends 5 and 6 are the 16th and
  17th Telegram messages independently tracked by TP7 (00:33:50 and
  06:36:06 IST — matches the journal's inner timestamps).
- Intervals: 6h31m, 6h52m, 2h57m, 8h09m, 6h02m — mean ~6h06m between sends
  (≈ 0.16 sends/h). No send is an `ai_universe` identical repeat.
- **Same 6 sends as run 40's 7 minus the Dec 3 11:48:12 send**, which falls
  before this window's start (12:59). No send landed between 06:36 and
  12:59 on Dec 5.

## Ratio — filed

- **In-window: 6 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal
  (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span,
  and the residual send rate (~1 per 6.1 h) is ~32× below the pre-fix spam
  rate — a low rate, not spam. Pre-fix baseline (PR #1054 body):
  **247 identical sends / 48h** (`ai_universe` spam, ≈ 5.1/h). Post-fix
  this window: **6 sends / 48h, 0 `ai_universe` fires**.
- **Independent cross-check:** M8's run 30 (P22-671, probe 12:35:55 IST,
  hub 7434097805) found the same service alive (PID 2565506, 1,479
  background-loop cycles, 0 errors) with ratio 3/58 by the self-healing
  endpoint instrument (delivery attempts 58 / delivered 3 / suppressed 53)
  — a different instrument from this journal count, same low-send picture,
  no contradiction.

## Attribution — narrowed to the same two paths as P22-750 / P22-693 / P22-11

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any
  of the four is journal-invisible); or (b) budget-breach alert (once per
  agent per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probes healthy 3,712/3,712 in the
     covered span. TWO real 3-failure streaks opened the circuit and
     recovered with **no send** from either: Dec 4 14:50:01 → 14:52:21
     (nearest sends 13:28:21, 82 min before, and 16:25:16, 95 min after)
     and Dec 5 12:10:33 → 12:19:37 (nearest sends 06:36:07, 5h34m before,
     and none after in-window). The dedupe / suppression held through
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
- **Structural note (unchanged from P22-750 / P22-693 / P22-11):** neither
  delivery path logs to the journal — no `logger` calls in `deliver()` /
  `_notify()` / `_escalate()` / the sink. The ONLY journal trace of any send
  is httpx's `HTTP Request: POST .../sendMessage` INFO line. Journal-based
  attribution of future sends is impossible by construction; the endpoint /
  ledger is the way.

## Observations (outside the acceptance, filed for the coordinator)

1. **NEW — second `ai_universe` circuit-open streak with no send (fix held
   twice).** Circuit CLOSED → OPEN Dec 5 12:10:33, OPEN → CLOSED 12:19:37
   (9m04s, 3 consecutive failures). No send in or near the streak. This is
   the second real streak in this window (first Dec 4 14:50:01 →
   14:52:21). Both recovered with no escalation send.
2. **NEW — 1,220 s Inference-probe silence Dec 5 11:59:16 → 12:19:36
   (contention stall, TP7 flag corroborated).** No `/ready` lines at all in
   that span; TP7's probe in the same window found `/ready` 000 at 10/30/60
   s and `/health` 000, S1 load 15.24–19.45, MemAvailable 135–150 MB. The
   stall brackets the circuit-open streak (12:10:33 → 12:19:37) and ends
   exactly when the circuit closes (12:19:36/37). Service alive throughout:
   journal resumes, process unchanged, no restart. Filed as contention, not
   a Cortex death.
3. **`/health` hangs from localhost at probe time (~13:00 IST), `/ready`
   answers slowly.** curl `GET /health` 000 at the 10 s timeout;
   `GET /ready` 200 in 5.38 s. Same flag as run 40 obs 1, now with `/ready`
   also slow but answering. The journal still logs `GET /health` 200 OK
   lines (592 in-window) — the endpoint serves, slowly, under load. **No
   restart attempted — coordinator's call.**
4. **Post-restart probe silences (carried from P22-750).** Max inter-probe
   gap 1,566 s spans the Dec 4 15:01 restart (last old-PID probe Dec 4
   14:59:28 → first new-PID probe 15:25:34); the new process logged
   web-property registration at 15:02:11 and `Background self-healing
   started` at 15:24:44 — the Inference probe loop was silent ~23 min
   after process start. Filed, not attributed.
5. **Deterministic fallback — 3×, same pattern as P22-750 / P22-693 /
   P22-11.** WARNING `self-healing: ensuring the AI Universe client runs
   in deterministic fallback` at Dec 4 15:38:57, 15:57:24, 15:58:48 (all
   post-restart, PID 2565506). No escalation and no send is tied to any of
   them in the journal.
6. **Restart, cause unknown.** The Dec 4 ~15:00 stop/start is the only
   unit transition in the window. No deploy marker in the journal slice.
7. **`/api/v1/cortex/risk/report`: 0 lines this window** (same as P22-750;
   in P22-11's window the endpoint errored intermittently).
8. **Startup-line DSN flag (P22-11 obs. 3) NOT re-checked this run:**
   the startup lines were deliberately not fetched (they print the Oracle
   DSN password in plaintext). The flag stands from P22-11; redaction is
   still owed.
9. **S1 fleet-repo checkout HEAD `d0c08f2d3` (Dec 4 21:03 IST)** — behind
   live main `014f82fa`. Noted plainly: the Cortex code check in this run
   is the live-tree grep (fix present), not the checkout HEAD; the checkout
   lag is a fleet-repo state note, not a claim about the deployed code.

## Five states

- implemented YES / tested YES (counts + code read first-hand this run) /
  merged NO (evidence PR to be filed) / deployed N/A (evidence-only, no
  code change) / production-verified — live leg COMPLETE, paired verdict +
  merge owed (coordinator).

## Probe record

- Bridge `run_shell`, Oracle Server 1, probes 2026-12-05 ~13:00, ~13:01,
  ~13:03 IST (all exit 0). Journal captured to
  `/tmp/tp1_p22_758_journal.txt` on S1 (4,836 lines, 765,699 B, sha256
  `66501766…583f4`, window `--since '2026-12-03 07:29:00 UTC' --until
  '2026-12-05 07:42:00 UTC'`).
- Companion script: `docs/collaboration/TASK-P22-758-PROBE.py` (journal
  analysis: counts, sends, gaps, ready split; filters to the defined
  window). Analysis executed on S1 over the journal export; output saved
  as `TASK-P22-758-PROBE-OUTPUT.txt` alongside this evidence doc.
