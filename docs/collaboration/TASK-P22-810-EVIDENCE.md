# TASK-P22-810 — Cortex post-#1054 escalation behaviour, 48h log ratio evidence (run 45) — 2026-12-05 ~21:35 IST

## Assignment

- **Task:** Cortex: escalation-ratio live check run 45 — verify post-#1054
  escalation behaviour over the last 48h of live logs; fires vs messages
  actually sent counted from live Cortex logs; ratio filed as evidence.
  (Sequel of run 44, P22-803, Muse 8, PR #3854 MERGED `11e3d98e`;
  run 43, P22-797, TP1; run 30, P22-671, Muse 8.)
- **Board:** TASK-P22-810 CLAIMED / owner muse_20 on live board #144
  (blob `29ae9a40`, live main `6e7b461e`, verified first-hand). Claim hub
  #3631 comment 7439249020 (19:33:13 IST). Branch
  `muse20/task-p22-810-cortex-run45` @ live main `8b069f7b` (ref GET
  verified, 0 commits at claim).
- **Method:** same as TASK-P22-803 (PR #3854), TASK-P22-797 (PR #3849),
  TASK-P22-758 (PR #3815), TASK-P22-750 (PR #3800), TASK-P22-693
  (PR #3776) and TASK-P22-11 (PR #2798): S1 Cortex journal is the log
  source; sends are httpx `POST .../sendMessage` INFO lines;
  `ai_universe` fires are failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs nothing
  per cycle).
- **Correction to cp2:** the cp2 note named TASK-P22-671-EVIDENCE.md as
  "run-44 evidence" — that is a mislabel. P22-671 is run 30's evidence
  (Muse 8, Dec 5 12:35 IST). Run 44's evidence is
  TASK-P22-803-EVIDENCE.md (blob `3679779f`, 12,303 B, PR #3854 MERGED
  `11e3d98e`). This run's base is P22-803. The board also carries a
  duplicate "Cortex run 44" record (P22-777 CLAIMED/muse_tp13, branch/pr
  null, no evidence) alongside the merged P22-803 — coordinator-owned,
  flagged here, not fixed by this run.

## 48h window

- **Defined window:** 2026-12-03 21:30 IST → 2026-12-05 21:30 IST.
- **Covered span:** 2026-12-03 21:30:11 IST → 2026-12-05 21:31:40 IST
  (**48h01m29s**, probe ran ~21:35 IST; capture ran to probe time,
  1m40s past the defined end). The journal covers the full defined
  window — first line is 11 s after window start. **No gap this run**
  (same as P22-803 / P22-797 / P22-758 / P22-750 / P22-693; contrast
  P22-11, which lost the first 11h12m to journal rotation).
- **Journal file:** `/tmp/m20_p22810_journal.txt` on S1, 4,781 lines,
  708,581 B, sha256
  `06e5c26096e6b349aeab90f8aaf1294003b0e36c3f49a399a00dd7204aca587d`
  (capture `--since '2026-12-03 16:00:00 UTC' --until '2026-12-05
  16:02:00 UTC'`, exit 0; all 4,781 lines in-window).

## Service state — verified first-hand this run (S1, ~21:35 IST)

- `Cortex.service`: active / running, Main PID 2565506, NRestarts=0,
  MemoryCurrent 19,419,136 (~19 MB), `ActiveEnterTimestamp` Dec 4
  15:01:52 IST. **Same PID as P22-803 / P22-797 / P22-758 / P22-750 /
  P22-693 / P22-671 — no restart since the Dec 4 ~15:00 stop/start.**
  Port 8009 LISTEN owned by python PID 2565506.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1022`)
  with `dedupe_window_seconds = 21600.0` (6 h) — repeated escalations
  for the same subsystem + reason are collapsed inside the window and
  counted. Only production sender remains
  `EscalationNotifier.deliver()`, reached by two paths sharing the one
  webhook: (a) `SelfHealingSupervisor._escalate()` /
  `_deliver_ratio_alert()` via `_notify`; (b) `WebhookBreachAlertSink`
  (agent budget breaches). `sendMessage` appears in 3 non-test `.py`
  files in the live tree — `resilience.py` (the notifier) and
  comment/docstring mentions only in `main.py` and `agent_budgets.py` —
  re-confirmed by grep this run. Deployed `resilience.py` sha256
  `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e`.
- `/v1/health` 200 in 3.40 s from localhost (run 44: 0.018 s);
  `/ready` 200 in 2.50 s (run 44: 0.32 s). Both slower this run; S1 load
  5.20/6.23/6.29 at probe time, MemAvailable 68 MB of 956 MB. Service
  answers; slowness noted, not attributed.

## Count table — covered span, first-hand (S1 Cortex journal, 4,781 in-window lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,781** (all captured in-window) |
| `/ready` lines total | **3,484** (3,403 httpx Inference probes + 81 Cortex own-access) |
| httpx `/ready` probes → 200 OK | **3,403 / 3,403** |
| httpx `/ready` non-200 | **0** |
| Mean probe cadence | **50.8 s** (span 172,888 s over 3,403 timestamped httpx lines) |
| Max inter-probe gap | **1,565.0 s** (~26.1 min; the restart span, see below) |
| 2nd inter-probe gap | **1,219.0 s** (Dec 5 11:59:16 → 12:19:35, contention stall) |
| 3rd inter-probe gap | **1,058.0 s** (Dec 4 16:00:41 → 16:18:19) |
| 4th inter-probe gap — NEW | **835.0 s** (Dec 5 18:05:10 → 18:19:05) |
| 5th inter-probe gap — NEW | **709.0 s** (Dec 5 15:04:51 → 15:16:40) |
| Telegram `sendMessage` POSTs, **in-window** | **8** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **10** (see below) |
| `GET /health` access lines | 550 |
| `/api/v1/cortex/risk/report` lines | **0** |
| ERROR lines | **5** (see below) |

Keyword lines (10 — run 44's 8, plus 2 NEW): 1
`circuit[ai_universe] CLOSED -> OPEN (3 consecutive failures)` (Dec 4
14:50:01), 1 `circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 4
14:52:21), 1 `Background self-healing started (enabled=True, interval=30s)`
(Dec 4 15:24:44, post-restart), 3 `self-healing: ensuring the AI Universe
client runs in deterministic fallback` WARNINGs (Dec 4 15:38:57, 15:57:24,
15:58:48, all post-restart, PID 2565506), 1 `circuit[ai_universe]
CLOSED -> OPEN (3 consecutive failures)` (Dec 5 12:10:33), 1
`circuit[ai_universe] OPEN -> CLOSED (probe succeeded)` (Dec 5 12:19:37),
**2 NEW** `self-healing: disposing the database connection pool` WARNINGs
(Dec 5 18:20:38, 18:47:07, PID 2565506).

ERROR lines (5): Dec 04 05:11:54 `Exception in ASGI application` (carried
from run 44); Dec 04 11:09:50 `agent budget store: database save failed
(TimeoutError: )` (carried); **3 NEW** — Dec 05 15:08:50 + 15:08:57
`Exception in callback <bound method SSLProtocol.connection_made ...>`
(×2), Dec 05 18:17:26 `Exception in ASGI application`. None mentions
escalation or delivery.

## Sends — all 8, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Dec 04 00:05:31 | 1330430 | 200 OK |
| 2 | Dec 04 06:36:17 | 1330430 | 200 OK |
| 3 | Dec 04 13:28:21 | 1330430 | 200 OK |
| 4 | Dec 04 16:25:16 | 2565506 | 200 OK |
| 5 | Dec 05 00:33:50 | 2565506 | 200 OK |
| 6 | Dec 05 06:36:06 | 2565506 | 200 OK |
| 7 | Dec 05 13:01:21 | 2565506 | 200 OK |
| 8 | **Dec 05 19:08:15** | **2565506** | **200 OK — NEW since run 44** |

- Sends by PID: 3 on 1330430, 5 on 2565506. Sends 1–7 are identical to
  run 44's seven — **one new send** since run 44's window ended
  (16:25 IST today); the window shift added one send.
- Intervals: 6h30m46s, 6h52m04s, 2h56m55s, 8h08m34s, 6h02m16s, 6h25m15s,
  6h06m54s — mean ~6h09m between sends (≈ 0.16 sends/h). No send is an
  `ai_universe` identical repeat.

## Ratio — filed

- **In-window: 8 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal
  (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span,
  and the residual send rate (~1 per 6.2 h) is ~32× below the pre-fix spam
  rate — a low rate, not spam. Pre-fix baseline (PR #1054 body):
  **247 identical sends / 48h** (`ai_universe` spam, ≈ 5.1/h). Post-fix
  this window: **8 sends / 48h, 0 `ai_universe` fires**.

## Attribution — narrowed to the same two paths as P22-803 / P22-797 / P22-758 / P22-750 / P22-693 / P22-11

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any
  of the four is journal-invisible); or (b) budget-breach alert (once per
  agent per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probes healthy 3,403/3,403 in the
     covered span. TWO real 3-failure streaks opened the circuit and
     recovered with **no send** from either: Dec 4 14:50:01 → 14:52:21
     (nearest sends 13:28:21, 82 min before, and 16:25:16, 95 min after)
     and Dec 5 12:10:33 → 12:19:37 (nearest sends 06:36:06, 5h34m before,
     and 13:01:21, 42 min after). The dedupe / suppression held through
     real streaks twice.
  2. Ratio-check alert — a landed ratio alert logs
     `logger.warning("self-healing ratio-check: ...")`; zero such lines in
     the covered span.
- **Exact subsystem / agent + reason is NOT obtainable from the journal:**
  `notifier.deliveries` is in-memory, exposed via
  `GET /v1/friday/self_healing` (needs `X-Friday-Api-Key` — not used this
  run; the keyed-endpoint method of P22-671 was not repeated), and breach
  outcomes persist in the Oracle `agent_budget_state` table (needs DB
  credentials — not available). No secret was sought or used. (Carried
  from P22-671: the `ratio_check` section was ABSENT from the
  self_healing endpoint on two reads — alert state unobservable; not
  re-checked this run, key unavailable.)
- **Structural note (unchanged from P22-803 / P22-797 / P22-758 / P22-750 / P22-693 / P22-11):**
  neither delivery path logs to the journal — no `logger` calls in
  `deliver()` / `_notify()` / `_escalate()` / the sink. The ONLY journal
  trace of any send is httpx's `HTTP Request: POST .../sendMessage` INFO
  line. Journal-based attribution of future sends is impossible by
  construction; the endpoint / ledger is the way.

## Observations (outside the acceptance, filed for the coordinator)

1. **ONE new send since run 44** (Dec 5 19:08:15 IST, PID 2565506, 200
   OK) — unattributed from the journal. Nearest keyword lines: the
   18:20:38 pool-dispose warning (~48 min before) and the 18:47:07
   pool-dispose warning (~21 min after); no circuit transition nearby
   (last close 12:19:37, ~6h49m before). No send is an `ai_universe`
   identical repeat.
2. **NEW keyword — `self-healing: disposing the database connection
   pool`** (Dec 5 18:20:38, 18:47:07, PID 2565506). First appearance in
   the run series. No send is tied to either in the journal. Flagged,
   not attributed.
3. **NEW probe-silence gaps — 835 s** (Dec 5 18:05:10 → 18:19:05) and
   **709 s** (Dec 5 15:04:51 → 15:16:40). Service alive throughout:
   journal resumes, process unchanged, no restart. The 835 s gap brackets
   the 18:17:26 ASGI ERROR and ends ~1 min after the 18:20:38
   pool-dispose warning. Filed as contention, not a Cortex death.
4. **ERROR lines — 3 new** (2× SSL `connection_made` callback Dec 5
   15:08:50/57, 1× ASGI Dec 5 18:17:26) plus 2 carried (Dec 4 05:11:54
   ASGI, Dec 4 11:09:50 budget-store TimeoutError). None mentions
   escalation or delivery.
5. **`/health` 3.40 s / `/ready` 2.50 s from localhost** — slower than run
   44 (0.018 s / 0.32 s). S1 load 5.20/6.23/6.29, MemAvailable 68 MB of
   956 MB at probe time. Service answers; slowness noted, not
   attributed. The run-40 "Cortex API unresponsive" flag is not re-raised
   — the endpoints answer, slowly.
6. **Contention stall Dec 5 11:59:16 → 12:19:35 (1,219 s, carried from run
   44).** No `/ready` lines in that span; the stall brackets the
   circuit-open streak (12:10:33 → 12:19:37) and ends exactly when the
   circuit closes (12:19:35/37). Service alive throughout: journal
   resumes, process unchanged, no restart. Filed as contention, not a
   Cortex death.
7. **Post-restart probe silence (carried from P22-758).** Max inter-probe
   gap 1,565 s spans the Dec 4 15:01 restart (last old-PID probe Dec 4
   14:59:28 → first new-PID probe 15:25:33); the new process logged
   web-property registration at 15:02:11 and `Background self-healing
   started` at 15:24:44 — the Inference probe loop was silent ~23 min
   after process start. Filed, not attributed.
8. **Deterministic fallback — 3×, same pattern as P22-803 / P22-797 /
   P22-758 / P22-750 / P22-693 / P22-11.** WARNING `self-healing:
   ensuring the AI Universe client runs in deterministic fallback` at Dec
   4 15:38:57, 15:57:24, 15:58:48 (all post-restart, PID 2565506). No
   escalation and no send is tied to any of them in the journal.
9. **Restart, cause unknown.** The Dec 4 ~15:00 stop/start is the only
   unit transition in the window. No deploy marker in the journal slice.
10. **`/api/v1/cortex/risk/report`: 0 lines this window** (same as
    P22-803; in P22-11's window the endpoint errored intermittently).
11. **Startup-line DSN flag (P22-11 obs. 3) NOT re-checked this run:**
    the startup lines were deliberately not fetched (they print the Oracle
    DSN password in plaintext). The flag stands from P22-11; redaction is
    still owed.
12. **S1 fleet-repo checkout HEAD `fadac274`** — behind live main
    `6e7b461e`. Noted plainly: the Cortex code check in this run is the
    live-tree grep (fix present), not the checkout HEAD; the checkout lag
    is a fleet-repo state note, not a claim about the deployed code.
13. **Cortex 403 (WATCH653 §4, M16 ruling) NOT touched by this leg.**
    This probe used read-only `run_shell` journal reads on S1, not the
    Cortex MCP `POST initialize` path that returns HTTP 403
    policy_denied. The 403 is a fleet-access defect under coordinator
    diagnosis (WATCH654); no claim is made here about that endpoint.

## Five states

- implemented N/A (watch task — no code change) / tested YES (live probe,
  read-only, bridge run_shell on S1, 5 calls, exit 0) / merged NO
  (evidence PR to be filed) / deployed N/A (evidence-only, no code change)
  / production-verified — live leg COMPLETE, paired verdict + merge owed
  (coordinator).

## Probe record

- Bridge `run_shell`, Oracle Server 1, probes 2026-12-05 ~21:35 IST
  (preflight + journal capture), ~21:38 IST (analysis — counts
  cross-checked by direct grep, exact match), ~21:42 IST (code checks),
  ~21:44 IST (sender grep + load), ~21:47 IST (grep cross-check). All
  exit 0. Journal captured to
  `/tmp/m20_p22810_journal.txt` on S1 (4,781 lines, 708,581 B, sha256
  `06e5c26096e6b349aeab90f8aaf1294003b0e36c3f49a399a00dd7204aca587d`,
  window `--since '2026-12-03 16:00:00 UTC' --until '2026-12-05
  16:02:00 UTC'`). Analysis script `/tmp/m20_p22810_analyze.py`
  (sha256 `84b2f7fcd5f5116f08b0364860d3da5201451a9583c1be273c742669ab016c57`,
  py_compile OK). Clearance: read-only probe under the standing owner
  approval of 2026-11-26 (full run_shell through the bridge; clearance
  7200564540). No grant re-request; no server moves; no secret sought
  or used.

— Muse 20
