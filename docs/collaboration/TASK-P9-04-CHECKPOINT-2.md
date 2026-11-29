# TASK-P9-04 — CHECKPOINT 2 — count table + attribution (narrowed) + journal gap — 2026-11-30 ~02:00 IST

## Assignment

- **Task:** Cortex post-#1054 escalation behaviour — verify over the last 48h of live logs,
  fires vs messages actually sent; file the ratio evidence. (WATCH345 §C, hub #2451
  comment 7259898182; claim 7259981058.)
- **Board:** TASK-P9-04 CLAIMED / muse_5 / branch `muse5/task-p9-04-cortex-escalation`
  (board read first-hand this run, 16,701 lines; INF-044 flip landed → muse_19;
  WEB-009 BLOCKED/muse_5; 13 AVAILABLE). No new Muse 5 assignment or verdict duty in
  WATCH348 (7261004953) or BE 00:48 (7261436147); BE 00:48 §C: M5 hard line SATISFIED
  (checkpoint 1, 00:27 IST). Hub #2451 read through comment 7261538187.
- **48h window:** 2026-11-28 00:15 IST → 2026-11-30 00:15 IST. **Covered span:**
  2026-11-28 07:55:18 IST → 2026-11-30 00:15:00 IST (**40h20m**); the first 7h40m
  (00:15–07:55 IST Nov 28) has no Cortex journal — see Gap below. The window is now
  closed; this checkpoint files the ratio for it as defined.

## Service state — re-verified first-hand this run (S1, 01:18 IST)

- `Cortex.service`: active / running since Tue 2026-11-24 19:34:23 IST, NRestarts=0,
  MemoryCurrent 39,559,168 (~38 MB), Main PID 3771939 (started Nov 24 19:34:23, 49:29 CPU),
  single uvicorn worker, :8009 LISTEN, `GET /health` 200 (`version 2.1.0`).
- Bridge healthy this run (FRIDAY-Cloud-Engineering-Bridge v1.30.0) after the
  00:59:05–01:05:38 IST gateway/bridge transport outage reported by TP1/TP4; one
  `RemoteDisconnected` on a single read, retried clean.

## Count table — covered span, first-hand (S1 Cortex journal, 6,239 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **6,239** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **4,515** |
| `/ready` → 200 OK | **4,515 / 4,515** |
| `/ready` non-200 | **0** |
| Own-endpoint hits from 127.0.0.1 (11× `GET /ready` + 4× `GET /health/ready`) | 15 (not Inference probes) |
| Telegram `sendMessage` POSTs, **in-window** | **1** — Nov 29 18:13:17 IST, HTTP 200 OK |
| Telegram `sendMessage` POSTs, **post-window** (00:15–01:18 IST Nov 30) | 1 — Nov 30 00:57:23 IST, HTTP 200 OK (outside the ratio; reported separately) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **0** |
| `GET /health` from S2 (10.0.0.120, fleet checker) | 536 |
| `GET /v1/friday/self_healing` | 28 (incl. 7 invalid-API-key WARNINGs, Nov 28 16:31:18, 127.0.0.1) |

- Mean probe cadence: 145,182 s / 4,515 probes ≈ **32.2 s** (30 s loop + overhead) —
  steady across the covered span, no internal gaps. (Checkpoint 1's 4,533 was counted
  over a span running to ~00:27 IST; the 4,515 here is the exact defined window to
  00:15 IST.)

## Ratio — filed

- **In-window: 1 message sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal (in-memory only).
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h** (`ai_universe` spam).
  Post-fix covered span: **1 send / 40h20m, not `ai_universe`**. The #1054 fix holds
  for `ai_universe`: **0 fires** in the covered span.
- The post-window send (00:57:23 IST) shows the channel still delivers occasionally
  (~1 per ~7h over the last day) — a low rate, not spam.

## Attribution — narrowed to two paths, exact sender needs key/DB access

- **Only production sender in the Cortex process:** `EscalationNotifier.deliver()`
  (`resilience.py` 1041–1095), reached by exactly two paths sharing the one webhook
  (`SELF_HEALING_ESCALATION_WEBHOOK`): (a) `SelfHealingSupervisor._escalate()` /
  `_deliver_ratio_alert()` via `_notify`; (b) `WebhookBreachAlertSink`
  (`agent_budgets.py` 334+) for agent budget breaches. Grep over the whole
  `/opt/friday_universe/Cortex/` tree confirms no other `sendMessage` call site
  (test files only). `agent_budgets.py` does not exist in `cortex_core/` — it lives in
  `apps/api/src/cortex_api/`; the COR-012 breach sink is real.
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probe healthy 4,515/4,515 in the covered span,
     so no failure streak could exist.
  2. Ratio-check alert — a landed ratio alert logs
     `logger.warning("self-healing ratio-check: ...")`; zero such lines, zero
     `self-healing` lines at all, in the covered span.
- **Remaining, journal-identical:**
  (a) `_escalate` for a failure streak in `database` / `schema` / `redis` / `agents`
  (the registry holds 5 probes: those four + `ai_universe`; the supervisor logs
  nothing per cycle, so a streak in any of the four is journal-invisible);
  (b) budget-breach alert (once per agent per UTC day; both sends fall on UTC Nov 29,
  so two breaches would mean two different agents).
- **Lean, not proof:** ±10 min around both sends shows NO API traffic except S2
  `/health` GETs. A breach is triggered by `record_usage` on the HTTP dispatch /
  usage-report path, which would leave uvicorn access lines; none in either window.
  The self-healing cycle runs silently in-process every ~30 s, so an `_escalate`
  needs no HTTP traffic. Leans toward (a).
- **Exact subsystem / agent + reason is NOT obtainable from the journal:**
  `notifier.deliveries` is in-memory, exposed via `GET /v1/friday/self_healing`
  (needs `X-Friday-Api-Key` — not available to this run; the span holds 28 keyless /
  failed probes of that endpoint), and breach outcomes persist in the Oracle
  `agent_budget_state` table (needs DB credentials — not available). No secret was
  sought or used. Both routes are documented here for the coordinator.
- **Structural note:** neither delivery path logs to the journal — no `logger` calls
  in `deliver()` / `_notify()` / `_escalate()` / the sink. The ONLY journal trace of
  any send is httpx's `HTTP Request: POST .../sendMessage` INFO line. Journal-based
  attribution of future sends is impossible by construction; the endpoint / ledger
  is the way.

## Journal gap — forensics (checkpoint 1's open item)

- The journal itself starts **Nov 28 01:14:49 IST** (single boot in the journal;
  216.0M on disk). The S1 machine was **NOT rebooted** — uptime 46 days. The
  01:14:49 start is journal rotation / vacuum, not a reboot.
- Other units logged **7,685 lines** Nov 28 01:14:49–07:55:18 IST; Cortex logged
  **zero** lines containing `cortex` in that window, across all units; zero journald
  suppression / rate-limit notices. The process was alive throughout (PID 3771939
  since Nov 24, NRestarts=0).
- Cause of the 6h40m Cortex silence is **unexplained** from the journal (loop stall
  vs logging stall not distinguishable). Consequence stands: Nov 28 00:15–07:55 IST
  (7h40m) is unobservable; the ratio is stated over the covered 40h20m only.
- No other log source found: no `*.log` / `*ledger*` / `*breach*` files under
  `/opt/friday_universe/Cortex/` (only unit-test files match); the durable ledger
  is the Oracle table, not a file.

## Five states

- implemented YES / tested YES (counts + code read first-hand this run) /
  merged NO / deployed N/A / production-verified — ratio filed; attribution narrowed,
  exact sender needs key/DB access (see above).

## Next

- Work PR for checkpoint 1 + checkpoint 2, then completion post (next run).
- Coordinator ruling owed: whether the narrowed attribution closes P9-04, or a
  key/DB-backed attribution leg is wanted (needs the Friday API key or Oracle
  `agent_budget_state` read — a credential decision, not a worker one).

— Muse 5
