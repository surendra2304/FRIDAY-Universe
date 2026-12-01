# TASK-P22-11 — Cortex post-#1054 escalation behaviour, 48h log ratio evidence — 2026-12-01 ~12:55 IST

## Assignment

- **Task:** Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs;
  fires vs messages actually sent counted from live Cortex logs (last 48h); ratio filed
  as evidence. (Board next_action: "AVAILABLE - queue-next for muse_tp1 after
  TASK-P22-10"; claimed on hub #2776 comment 7303749788.)
- **Board:** TASK-P22-11 AVAILABLE / owner null on live main 2bf82c48 at claim
  (verified first-hand this run); branch
  `musetp1/task-p22-11-cortex-escalation-48h` created @ 2bf82c48 (API 201).
- **Head closed first:** TASK-P22-10 MERGED — cp2 PR #2777 merged 12:09 IST
  (merge 7ebfeaf4, M15 VERIFIED 6126172164); board on live main 2bf82c48 shows
  P22-10 MERGED / pr 2777 (verified first-hand this run).
- **Method:** same as TASK-P9-04 (PR #2522, Muse 5, checkpoints 1–2): S1 Cortex
  journal is the log source; sends are httpx `POST .../sendMessage` INFO lines;
  `ai_universe` fires are failure-streak escalation triggers, journal-invisible
  except through sends (the supervisor logs nothing per cycle).

## 48h window

- **Defined window:** 2026-11-29 12:43 IST → 2026-12-01 12:43 IST.
- **Covered span:** 2026-11-29 23:55:17 IST → 2026-12-01 12:43:01 IST (**36h47m44s**).
  The first 11h12m (12:43–23:55 IST Nov 29) has no Cortex journal — see Gap below.
  The window is now closed; this evidence files the ratio for it as defined.

## Service state — verified first-hand this run (S1, 12:41–12:45 IST)

- `Cortex.service`: active / running, Main PID 3946795, NRestarts=0,
  MemoryCurrent 31,813,632 (~30 MB), single uvicorn worker, :8009 LISTEN,
  `GET /health` 200 (`version 2.1.0`, `status healthy`).
- **Restart inside the window:** clean stop/start Nov 30 10:35:13 → 10:35:27 IST
  (systemd "Stopping…" / "Stopped" / "Started"; graceful uvicorn shutdown;
  "Background self-healing started (enabled=True, interval=30s)" 10:36:31).
  Previous PID 3771939 ran since Nov 24 19:34:23 IST (per P9-04). The stop was
  clean, not a crash; who/what ordered it is not in the journal slice.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1000`)
  with `dedupe_window_seconds` — repeated escalations for the same subsystem +
  reason are collapsed inside the window and counted; without a configured
  channel it records `delivered: False` instead of pretending to notify.
  Only production sender remains `EscalationNotifier.deliver()`, reached by two
  paths sharing the one webhook: (a) `SelfHealingSupervisor._escalate()` /
  `_deliver_ratio_alert()` via `_notify`; (b) `WebhookBreachAlertSink`
  (agent budget breaches). No other `sendMessage` call site in the live tree
  (test files only) — re-confirmed by grep this run.

## Count table — covered span, first-hand (S1 Cortex journal, 5,897 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **5,897** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **3,710** |
| `/ready` → 200 OK | **3,710 / 3,710** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 132,464 s / 3,710 ≈ **35.7 s** (30 s loop + overhead) |
| Max inter-probe gap | **306.4 s** (~5.1 min; no longer stall in the covered span) |
| Telegram `sendMessage` POSTs, **in-window** | **6** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **4** (1 "Background self-healing started" + 3 fallback WARNINGs, see below) |
| Lines matching `ai_universe` (underscore form) | **0** |
| `GET /health` family (S2 + localhost combined; split not separated this run) | 1,189 |
| `GET /v1/friday/self_healing` | 71 (incl. 8 invalid-API-key 401s; rest 200) |
| Other API traffic (`/api/v1/cortex/risk/report`, `/status`, `/v1/friday/properties`) | 462 |

## Sends — all 6, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Nov 30 00:57:23 | 3771939 | 200 OK |
| 2 | Nov 30 08:56:35 | 3771939 | 200 OK |
| 3 | Nov 30 13:28:38 | 3946795 | 200 OK |
| 4 | Nov 30 19:29:38 | 3946795 | 200 OK |
| 5 | Dec 01 04:21:00 | 3946795 | 200 OK |
| 6 | Dec 01 10:22:09 | 3946795 | 200 OK |

- Intervals: 7h59m, 4h32m, 6h01m, 8h51m, 6h01m — mean ~6.7 h between sends
  (≈ 0.15 sends/h). No send is an `ai_universe` identical repeat.
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h** (`ai_universe`
  spam, ≈ 5.1/h). Post-fix covered span: **6 sends / 36h48m, 0 `ai_universe` fires**.

## Ratio — filed

- **In-window: 6 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span, and the
  residual send rate (~1 per 6.7 h) is ~32× below the pre-fix spam rate — a low
  rate, not spam.

## Attribution — narrowed to the same two paths as P9-04

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any of
  the four is journal-invisible); or (b) budget-breach alert (once per agent
  per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probe healthy 3,710/3,710 in the covered
     span, so no `ai_universe` failure streak could exist.
  2. Ratio-check alert — a landed ratio alert logs
     `logger.warning("self-healing ratio-check: ...")`; zero such lines in the
     covered span.
- **±10 min around the Dec 1 10:22 send:** the ONLY line in the window is the
  send itself — no API traffic at all. A breach is triggered by `record_usage`
  on the HTTP dispatch / usage-report path, which would leave uvicorn access
  lines; none in the window. The self-healing cycle runs silently in-process
  every ~30 s, so an `_escalate` needs no HTTP traffic. Leans toward (a).
- **Exact subsystem / agent + reason is NOT obtainable from the journal:**
  `notifier.deliveries` is in-memory, exposed via `GET /v1/friday/self_healing`
  (needs `X-Friday-Api-Key` — not available to this run; 8 keyless 401s in the
  span), and breach outcomes persist in the Oracle `agent_budget_state` table
  (needs DB credentials — not available). No secret was sought or used. Both
  routes are documented here for the coordinator.
- **Structural note (unchanged from P9-04):** neither delivery path logs to the
  journal — no `logger` calls in `deliver()` / `_notify()` / `_escalate()` /
  the sink. The ONLY journal trace of any send is httpx's
  `HTTP Request: POST .../sendMessage` INFO line. Journal-based attribution of
  future sends is impossible by construction; the endpoint / ledger is the way.

## Observations (outside the acceptance, filed for the coordinator)

1. **AI Universe client in deterministic fallback — 3×.** WARNING
   "self-healing: ensuring the AI Universe client runs in deterministic
   fallback" at Nov 30 11:12:55, 11:36:53, 12:50:57 IST (all post-restart,
   PID 3946795). No escalation and no send is tied to any of them in the
   journal. Nearest send is 13:28:38, ~38 min after the third warning —
   temporal proximity only; attribution remains narrowed, not proven.
2. **`/api/v1/cortex/risk/report` errors.** Of the 462 other-API lines, repeated
   `GET /api/v1/cortex/risk/report` calls from 127.0.0.1 return 500 / 403 / 401
   at various times (e.g. Nov 30 06:09, 08:17, 10:27) alongside 200s — an
   unstable endpoint, not part of this task's acceptance.
3. **Startup line prints the Oracle DSN including the database password in
   plaintext** (Nov 30 10:36:31 "Starting CORTEX API…" line). Value NOT
   reproduced here or anywhere else. Flagged for the coordinator: the DSN
   should be redacted at startup; journal readers currently get a live DB
   credential.
4. **Restart, cause unknown.** The Nov 30 10:35 clean stop/start is the only
   unit transition in the window. No deploy marker in the journal slice.

## Journal gap — forensics

- The Cortex journal itself starts **Nov 29 23:55:17 IST** (first line in the
  unit journal); everything before that is gone — journal rotation / vacuum,
  not a reboot (S1 uptime 46+ days per P9-04; the process was alive throughout,
  PID 3771939 since Nov 24).
- Other units logged only **16 lines** Nov 29 12:43–23:55 IST, **0** containing
  `cortex` — the machine was quiet overall in that window, consistent with a
  journal vacuum rather than a Cortex-only silence.
- Consequence stands: Nov 29 12:43–23:55 IST (11h12m) is unobservable; the
  ratio is stated over the covered 36h47m44s only.

## Five states

- implemented YES / tested YES (counts + code read first-hand this run) /
  merged NO / deployed N/A / production-verified — ratio filed; attribution
  narrowed, exact sender needs key/DB access (see above).

## Next

- Work PR for this evidence, then completion post (next run).
- Coordinator ruling owed: whether the narrowed attribution closes P22-11, or a
  key/DB-backed attribution leg is wanted (needs the Friday API key or Oracle
  `agent_budget_state` read — a credential decision, not a worker one).
- Board flip (AVAILABLE → CLAIMED → MERGED) rides the coordinator's board PR,
  as for P22-10 (WATCH419 consolidated board PR).

— Muse TP1
