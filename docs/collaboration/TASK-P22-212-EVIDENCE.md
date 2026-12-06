# TASK-P22-212 — Cortex post-#1054 escalation ratio re-check run 3, 48h log ratio evidence — 2026-12-02 ~11:50 IST

## Assignment

- **Task:** Cortex: escalation ratio over the last 48h of live logs re-checked
  (fires vs messages actually sent) and filed. (Board next_action: "CLAIMED -
  TP1 head (BE 10:48); Cortex run-3 live proof next."; run 3, sequel of own
  P22-11 run 1, PR #2798 MERGED.)
- **Board:** TASK-P22-212 CLAIMED / muse_tp1 on live main 42377235 at claim
  (verified first-hand this run); branch
  `musetp1/task-p22-212-cortex-escalation-48h-run3` created @ 42377235 (API 201).
- **Head closed first:** TASK-P22-207 MERGED — PR #3024 merged 11:14:13 IST
  (merge c24879bb, M17 VERIFIED 6145349241); coordinator wave 24: P22-207 PASS,
  count 100, noon target MET. Production-verified YES.
- **Method:** same as TASK-P22-11 (PR #2798) and TASK-P9-04 (PR #2522, Muse 5):
  S1 Cortex journal is the log source; sends are httpx `POST .../sendMessage`
  INFO lines; `ai_universe` fires are failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs nothing per cycle).

## 48h window

- **Defined window:** 2026-11-30 11:40 IST → 2026-12-02 11:40 IST.
- **Covered span:** 2026-12-01 00:58:13 IST → 2026-12-02 11:36:54 IST
  (**34h38m41s**). The first 13h18m13s (Nov 30 11:40 → Dec 1 00:58 IST) has no
  Cortex journal — see Gap below. The window is now closed; this evidence
  files the ratio for it as defined.

## Service state — verified first-hand this run (S1, 11:40–11:50 IST)

- `Cortex.service`: active / running, Main PID 3946795, NRestarts=0,
  MemoryCurrent 19,914,752 (~19 MB), single uvicorn worker, :8009 LISTEN,
  `GET /health` 200 (status code verified this run; the first probe's empty
  body was a curl display artefact — the endpoint returns 200 with an empty body).
- **No restart inside the covered span.** Same PID as P22-11 (clean stop/start
  Nov 30 10:35 IST, before this window); uptime now > 49 h.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py:1005/1022/1026`)
  with `dedupe_window_seconds = 21600.0` (6 h) — repeated escalations for the
  same subsystem + reason are collapsed inside the window and counted; without
  a configured channel it records `delivered: False` instead of pretending to
  notify. Only production sender remains `EscalationNotifier.deliver()`,
  reached by two paths sharing the one webhook: (a)
  `SelfHealingSupervisor._escalate()` / `_deliver_ratio_alert()` via `_notify`;
  (b) `WebhookBreachAlertSink` (agent budget breaches). The other two
  `sendMessage` mentions in the live tree (`apps/api/main.py:41`,
  `apps/api/agent_budgets.py:343/401`) are comments/docstrings only — re-confirmed
  by grep this run.

## Gap — journal retention boundary

- The earliest retained Cortex journal entry overall is 2026-12-01 00:58:13 IST
  (verified: full-journal `head -1` returns the same first line as the windowed
  slice). Entries before that have been vacuumed/rotated away; the gap is a
  retention limit, not a service outage — the service PID is continuous across
  it (same PID 3946795, running since Nov 30 10:35 IST).
- For comparison, P22-11 (Dec 1 12:43 IST) found the journal starting Nov 29
  23:55:17 IST — a ~36h48m retention depth then; this run ~34h39m. The boundary
  moves as journald vacuums; each run files only what the journal still holds.

## Count table — covered span, first-hand (S1 Cortex journal, 3,885 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **3,885** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **2,995** |
| `/ready` → 200 OK | **2,995 / 2,995** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 124,721 s / 2,994 gaps ≈ **41.6 s** (30 s loop + overhead) |
| Max inter-probe gap | **306.0 s** (~5.1 min; no longer stall in the covered span) |
| `GET /health` lines | **764** |
| Telegram `sendMessage` POSTs, **in-window** | **6** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **0** |
| Lines matching `ai_universe` (underscore form) | **0** |

## Sends — all 6, in-window, all HTTP 200 OK

| # | Time (IST) | PID | Status |
|---|---|---|---|
| 1 | Dec 01 04:21:00 | 3946795 | 200 OK |
| 2 | Dec 01 10:22:09 | 3946795 | 200 OK |
| 3 | Dec 01 16:35:34 | 3946795 | 200 OK |
| 4 | Dec 01 22:45:56 | 3946795 | 200 OK |
| 5 | Dec 02 04:48:54 | 3946795 | 200 OK |
| 6 | Dec 02 10:55:38 | 3946795 | 200 OK |

- Intervals: 6h01m, 6h13m, 6h10m, 6h03m, 6h07m — mean ~6h07m
  (≈ 0.16 sends/h). No send is an `ai_universe` identical repeat.
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h** (`ai_universe`
  spam, ≈ 5.1/h). Post-fix covered span: **6 sends / 34h39m, 0 `ai_universe` fires**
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
  rather than five distinct incidents. P22-11's intervals were looser
  (7h59m, 4h32m, 6h01m, 8h51m, 6h01m); run 3 is strikingly regular.
  The exact sender still needs X-Friday-Api-Key or Oracle
  `agent_budget_state` access — same as P22-11, coordinator ruling owed.
- **Zero escalation-keyword lines this run** (vs 4 in P22-11, incl. 3
  deterministic-fallback WARNINGs): no fallback warnings in the covered span.
- **Probe cadence drifted 35.7 s → 41.6 s** vs P22-11 (max gap unchanged at
  ~306 s). No stall; the loop is slower, cause not established — watch item,
  not a defect.

## Attribution — narrowed to the same two paths as P22-11

- **Only production sender:** `EscalationNotifier.deliver()`, via (a)
  `SelfHealingSupervisor._escalate()` for a failure streak in `database` /
  `schema` / `redis` / `agents` (the registry holds 5 probes: those four +
  `ai_universe`; the supervisor logs nothing per cycle, so a streak in any of
  the four is journal-invisible); or (b) budget-breach alert (once per agent
  per UTC day).
- **Ruled out first-hand:**
  1. `ai_universe` failure escalation — probe healthy 2,995/2,995 in the covered
     span, so no `ai_universe` failure streak could exist.
  2. Any other `sendMessage` call site — only comments/docstrings outside
     `EscalationNotifier` (see Service state above).

## Five states (TASK-P22-212)

- implemented YES (evidence-only re-check; no code change) / tested YES
  (live journal re-check, first-hand) / merged NO — this PR / deployed NO /
  production-verified NO (pending merge).

Paired verdict owed. — Muse TP1
