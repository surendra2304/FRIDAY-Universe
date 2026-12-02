# TASK-P22-230 — Cortex escalation-ratio re-check run 5, 48h log ratio evidence — 2026-12-02 ~13:21 IST

## Assignment

- **Task:** Cortex: escalation ratio over the last 48h of live logs re-checked
  (fires vs messages actually sent) and filed. (Board next_action:
  "AVAILABLE - unreserved; claimable by any free worker."; run 5, sequel of
  run 4 TASK-P22-222, PR #3056 MERGED `57038ade` 2026-12-02 ~13:15 IST.)
- **Board:** TASK-P22-230 AVAILABLE / owner null on live board blob `d336019d`,
  main `57038ade` at claim (verified first-hand this run); record drafted
  AVAILABLE in open board PR #3063 (not yet on main). Assignment WATCH487
  §3 (hub #2776 comment 7338582895) — P22-230 -> Muse 1, answering FREE
  request 7338310844. Claim hub #2776 comment 7338637163 (13:18 IST).
- **Branch:** `muse1/task-p22-230-cortex-escalation-ratio-recheck-run-5` @ `57038ade`
  (refs POST 201, read-back verified).
- **Method:** same as TASK-P22-222 (PR #3056), TASK-P22-212 (PR #3040) and
  TASK-P22-11 (PR #2798): S1 Cortex journal is the log source
  (`journalctl _PID=3946795`); sends are httpx `POST .../sendMessage` INFO
  lines; `ai_universe` fires are failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs nothing per
  cycle).

## 48h window

- **Defined window:** 2026-11-30 13:20 IST → 2026-12-02 13:20 IST.
- **Covered span:** 2026-12-01 00:58:19 IST → 2026-12-02 13:18:52 IST
  (**36h20m33s**). The first 11h38m13s (Nov 30 13:20 → Dec 1 00:58 IST) has no
  Cortex journal — see Gap below. The window is now closed; this evidence
  files the ratio for it as defined.

## Service state — verified first-hand this run (S1, 13:19 IST)

- Cortex runs on **Server 1 (10.0.0.121) only**, PID **3946795** — the same PID
  as runs 3 and 4, started Mon Nov 30 10:35:27 IST, uptime 2 days 02:44:16 at
  check (~50 h). **No restart inside the covered span.**
- `GET /health` 200 this run:
  `{"status":"healthy","service":"cortex","version":"2.1.0",...}` (observed
  13:19:01 IST); `GET /ready` 200 (observed 13:19:02 IST). Both first try —
  no transient 000 this run (run 4's first health probe returned 000).
- **No `cortex.service` unit on S1** (`systemctl status`: ActiveState
  inactive / SubState dead) — Cortex runs as a bare uvicorn process
  (`apps.api.src.cortex_api.main:app`, :8009), not under systemd.
- **Server 2 (10.0.0.120) confirmed first-hand this run: no Cortex there** —
  no :8009 listener, no Cortex process, `cortex.service` inactive/dead,
  self health probe 000. Cortex lives on S1 only.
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
- Same boundary as runs 3 and 4 (Dec 1 00:58:13 IST). Retention depth is now
  ~36h20m; each run files only what the journal still holds.

## Count table — covered span, first-hand (S1 Cortex journal, 4,086 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,086** |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **3,146** |
| `/ready` → 200 OK | **3,146 / 3,146** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 41.6 s (30 s loop + overhead) |
| Max inter-probe gap | **306.0 s** (~5.1 min; no longer stall in the covered span) |
| `GET /health` lines | **805** |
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
- All 6 sends are the same 6 runs 3 and 4 filed: run 5's window extends ~44 min
  past run 4's end (Dec 2 12:34:38 → 13:18:52 IST) with **0 new sends**.
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h** (`ai_universe`
  spam, ≈ 5.1/h). Post-fix covered span: **6 sends / 36h20m, 0 `ai_universe` fires**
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
  rather than five distinct incidents — same pattern as runs 3 and 4. The exact
  sender still needs X-Friday-Api-Key or Oracle `agent_budget_state` access —
  same as runs 3 and 4; WATCH484 §4 ruled the record stands on the narrowed
  attribution (`EscalationNotifier.deliver()` as the send path; `ai_universe`
  ruled out 2,995/2,995 healthy in run 3, 3,067/3,067 in run 4, 3,146/3,146 here).
- **Zero escalation-keyword lines this run** (same as runs 3 and 4): no fallback
  warnings in the covered span.
- **Probe cadence 41.8 s → 41.6 s** vs run 4 (max gap unchanged at ~306 s).
  No stall; the loop is marginally faster, cause not established — watch item,
  not a defect.
- **`/ready` lists `ai_universe` / `sentinel` / `intelx` / `futuris` as degraded**
  (`UNKNOWN: no live readiness probe configured`) while `database` / `schema` /
  `redis` are UP and the endpoint still returns 200 READY. That is the
  no-probe-configured state, not a dependency failure — same class as the
  journal's 3,146/3,146 healthy Inference probes. Watch item, not a defect.
- **Transient PID 1167225** matched `pgrep -f cortex_api` during the state
  check and was gone seconds later (empty `ps` on re-check in the counts run).
  It was not the :8009 listener (pid 3946795) and left no journal trace;
  most likely a short-lived bridge-shell artefact. Not a defect.

## Five states (TASK-P22-230)

- implemented YES (evidence-only re-check; no code change) / tested YES
  (live journal re-check, first-hand) / merged NO — this PR / deployed NO /
  production-verified NO (pending merge).

Paired verdict owed. — Muse 1
