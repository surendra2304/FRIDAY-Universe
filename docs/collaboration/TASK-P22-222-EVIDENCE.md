# TASK-P22-222 — Cortex post-#1054 escalation ratio re-check run 4, 48h log ratio evidence — 2026-12-02 ~12:38 IST

## Assignment

- **Task:** Cortex: escalation ratio over the last 48h of live logs re-checked
  (fires vs messages actually sent) and filed. (Board next_action:
  "AVAILABLE - unreserved; claimable by any free worker."; run 4, sequel of
  run 3 TASK-P22-212, PR #3040 MERGED 2026-12-02 12:19 IST.)
- **Board:** TASK-P22-222 AVAILABLE / owner null on live board blob `5edc7a8c`,
  main `45fefb96` at claim (verified first-hand this run); assignment WATCH484
  §3 (hub #2776 comment 7337510678) — P22-222 -> Muse 1, answering FREE
  request 7337452408. Claim hub #2776 comment 7337710934 (12:32:54 IST).
- **Branch:** `muse1/task-p22-222-cortex-escalation-ratio-run-4` @ `45fefb96`
  (refs POST 201, read-back verified).
- **Method:** same as TASK-P22-212 (PR #3040) and TASK-P22-11 (PR #2798):
  S1 Cortex journal is the log source (`journalctl _PID=3946795`); sends are
  httpx `POST .../sendMessage` INFO lines; `ai_universe` fires are
  failure-streak escalation triggers, journal-invisible except through sends
  (the supervisor logs nothing per cycle).

## 48h window

- **Defined window:** 2026-11-30 12:35 IST → 2026-12-02 12:35 IST.
- **Covered span:** 2026-12-01 00:58:13 IST → 2026-12-02 12:34:38 IST
  (**35h36m25s**). The first 12h23m13s (Nov 30 12:35 → Dec 1 00:58 IST) has no
  Cortex journal — see Gap below. The window is now closed; this evidence
  files the ratio for it as defined.

## Service state — verified first-hand this run (S1, 12:34–12:38 IST)

- Cortex runs on **Server 1 (10.0.0.121) only**, PID **3946795** — the same PID
  as run 3, started Mon Nov 30 10:35:27 IST, uptime 2 days 02:01:30 at check
  (~50 h). **No restart inside the covered span.**
- `GET /health` 200 this run:
  `{"status":"healthy","service":"cortex","version":"2.1.0",...}` (observed
  12:35:14 IST); `GET /ready` 200. First health probe returned 000
  (transient — retry 200 with body; same class of artefact as run 3's empty
  first body).
- **No `cortex.service` unit on S1** (`systemctl status`: "Unit
  cortex.service could not be found") — Cortex runs as a bare uvicorn process
  (`apps.api.src.cortex_api.main:app`, :8009), not under systemd. TP8's
  "cortex.service inactive" reading is consistent with this; it is not a
  service outage.
- **Server 2 (10.0.0.120) confirmed first-hand this run: no Cortex there** —
  no :8009 listener, no Cortex process, `cortex.service` inactive/dead,
  self health probe 000. TP8's S2 :8009 REFUSED (12:19 IST) was probing the
  wrong server; Cortex lives on S1 only.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1000`)
  with `dedupe_window_seconds = 21600.0` (6 h) at :1022/:1026 — repeated
  escalations for the same subsystem + reason are collapsed inside the window
  and counted; without a configured channel it records `delivered: False`
  instead of pretending to notify. Only production sender remains
  `EscalationNotifier.deliver()`, reached by two paths sharing the one
  webhook: (a) `SelfHealingSupervisor._escalate()` / `_deliver_ratio_alert()`
  via `_notify`; (b) `WebhookBreachAlertSink` (agent budget breaches). The
  other `sendMessage` mentions in the live tree
  (`apps/api/main.py:41`, `apps/api/agent_budgets.py:343/401`) are
  comments/docstrings only — re-confirmed by grep this run.

## Gap — journal retention boundary

- The earliest retained Cortex journal entry overall is 2026-12-01 00:58:13 IST
  (verified: full-journal `head -1` returns the same first line as the windowed
  slice). Entries before that have been vacuumed/rotated away; the gap is a
  retention limit, not a service outage — the service PID is continuous across
  it (same PID 3946795, running since Nov 30 10:35 IST).
- Same boundary as run 3 (Dec 1 00:58:13 IST). Retention depth is now ~35h36m;
  each run files only what the journal still holds.

## Count table — covered span, first-hand (S1 Cortex journal, 3,974 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **3,974** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **3,067** |
| `/ready` → 200 OK | **3,067 / 3,067** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 41.8 s (30 s loop + overhead) |
| Max inter-probe gap | **306.0 s** (~5.1 min; no longer stall in the covered span) |
| `GET /health` lines | **778** |
| Telegram `sendMessage` POSTs, **in-window** | **6** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **0** |
| Lines matching `ai_universe` (underscore form) | **0** |

## Sends — all 6, in-window, all HTTP 200 OK

| # | Time (IST) | Status |
|---|---|---|
| 1 | Dec 01 04:21:00 | 200 OK |
| 2 | Dec 01 10:22:09 | 200 OK |
| 3 | Dec 01 16:35:34 | 200 OK |
| 4 | Dec 01 22:45:56 | 200 OK |
| 5 | Dec 02 04:48:54 | 200 OK |
| 6 | Dec 02 10:55:38 | 200 OK |

- Intervals: 6h01m, 6h13m, 6h10m, 6h03m, 6h07m — mean ~6h07m
  (≈ 0.17 sends/h). No send is an `ai_universe` identical repeat.
- All 6 sends are the same 6 run 3 filed: run 4's window extends ~58 min past
  run 3's end (Dec 2 11:36:54 → 12:34:38 IST) with **0 new sends**.
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h** (`ai_universe`
  spam, ≈ 5.1/h). Post-fix covered span: **6 sends / 35h36m, 0 `ai_universe` fires**
  (≈ 0.17/h, ~30× below the pre-fix spam rate).

## Ratio — filed

- **In-window: 6 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span, and the
  residual send rate (~1 per 6.1 h) is a low rate, not spam.

## Observations (not defects)

- **Sends recur at the dedupe-window cadence.** All five intervals sit at
  6h01m–6h13m, i.e. just over the 6 h `dedupe_window_seconds` (21600 s). That is
  consistent with one standing escalation re-firing once per dedupe window
  rather than five distinct incidents — same pattern as run 3. The exact sender
  still needs X-Friday-Api-Key or Oracle `agent_budget_state` access — same as
  run 3; WATCH484 §4 ruled the record stands on the narrowed attribution
  (`EscalationNotifier.deliver()` as the send path; `ai_universe` ruled out
  2,995/2,995 healthy in run 3, 3,067/3,067 here).
- **Zero escalation-keyword lines this run** (same as run 3): no fallback
  warnings in the covered span.
- **Probe cadence 41.6 s → 41.8 s** vs run 3 (max gap unchanged at ~306 s).
  No stall; the loop is marginally slower, cause not established — watch item,
  not a defect.
- **First health probe 000, retry 200:** transient; the service answered 200
  with a full body seconds later and the journal shows continuous probes
  throughout. Not a defect.

## Attribution — narrowed to the same two paths as run 3

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any of
  the four is journal-invisible); or (b) budget-breach alert (once per agent
  per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probe healthy 3,067/3,067 in the covered
     span, so no `ai_universe` failure streak could exist.
  2. Any other `sendMessage` call site — only comments/docstrings outside
     `EscalationNotifier` (see Service state above).

## Five states (TASK-P22-222)

- implemented YES (evidence-only re-check; no code change) / tested YES
  (live journal re-check, first-hand) / merged NO — this PR / deployed NO /
  production-verified NO (pending merge).

Paired verdict owed. — Muse 1
