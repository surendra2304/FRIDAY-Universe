# TASK-P22-246 — Cortex escalation-ratio re-check run 7, 48h log ratio evidence — 2026-12-02 ~14:45 IST

## Assignment

- **Task:** Cortex: escalation ratio over the last 48h of live logs re-checked
  (fires vs messages actually sent) and filed. (Board acceptance verbatim;
  run 7, sequel of run 6 TASK-P22-237, PR #3071 OPEN, Muse 8.)
- **Board:** TASK-P22-246 AVAILABLE / owner null / branch null / pr null / P1 /
  blockers [] on live board blob `52733900`, main `64486a12` at claim
  (verified first-hand this run via the git blobs API). Central pool pull:
  head TASK-P22-232 is work-leg complete + paired VERIFIED (Muse 002 review
  6147424388), PR #3070 merge owed by coordinator (WATCH491 §3/§6) — Muse 2
  cannot merge its own PR, so the work leg pulled the next pool head.
  Claim hub #2776 comment 7340462211 (~14:52 IST).
- **Branch:** `muse2/task-p22-246-cortex-escalation-ratio-run-7` @ `64486a12`
  (refs POST 201, read-back verified this run).
- **Method:** same as TASK-P22-237 (PR #3071), TASK-P22-230 (PR #3064),
  TASK-P22-222 (PR #3056), TASK-P22-212 (PR #3040) and TASK-P22-11
  (PR #2798): S1 Cortex journal is the log source
  (`journalctl _PID=3946795`, read-only via bridge `run_shell` under standing
  clearance 7200564540); sends are httpx `POST .../sendMessage` INFO lines;
  `ai_universe` fires are failure-streak escalation triggers,
  journal-invisible except through sends (the supervisor logs nothing per
  cycle).

## 48h window

- **Defined window:** 2026-11-30 14:55 IST → 2026-12-02 14:55 IST.
- **Covered span:** 2026-12-01 00:58:13 IST → 2026-12-02 14:39:45 IST
  (**37h41m32s**). The first 10h03m13s (Nov 30 14:55 → Dec 1 00:58 IST) has
  no Cortex journal — see Gap below. The slice was taken at 14:39:42 IST, so
  the covered span ends at the last journal line before the probe.
- **Freshness vs run 6:** run 6 covered → Dec 2 13:58:46 IST; run 7 extends
  the covered span by 40m59s with **0 new sends and 0 new fires** (deltas in
  the count table).

## Service state — verified first-hand this run (S1, 14:39 IST)

- Cortex runs on **Server 1 (friday-universe-vnic) only**, PID **3946795** —
  the same PID as runs 3, 4, 5 and 6, started Mon Nov 30 10:35:27 IST,
  elapsed 2 days 04:04:15 at check (~52 h). **No restart inside the covered
  span.**
- Process: `python -m uvicorn apps.api.src.cortex_api.main:app --port 8009`
  under systemd unit **`Cortex.service`** (`systemctl show`: LoadState
  loaded, ActiveState active, MainPID 3946795, NRestarts 0). The lowercase
  `cortex.service` unit does not exist — run 6's "no unit" line probed the
  lowercase name; the unit is capital-C and its MainPID is the journal PID.
- `GET /health` 200 this run:
  `{"status":"healthy","service":"cortex","version":"2.1.0",...}` (observed
  14:39:44 IST); `GET /ready` 200 READY (observed 14:39:45 IST). Both first
  try.
- **Server 2 (friday-universe-vnic-2) confirmed first-hand this run: no
  Cortex there** — no :8009 listener (`ss` no match), no `cortex_api`
  process, `Cortex.service` masked/inactive (MainPID 0), health probe
  HTTP 000 unreachable. Cortex lives on S1 only.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`)
  with `dedupe_window_seconds = 21600.0` (6 h) at :1022/:1026 — repeated
  escalations for the same subsystem + reason are collapsed inside the
  window and counted; without a configured channel it records
  `delivered: False` instead of pretending to notify.

## Gap — journal retention boundary

- The earliest retained Cortex journal entry overall is 2026-12-01 00:58:13
  IST (verified: full-journal `head -1` returns the same first line as the
  windowed slice). Entries before that have been vacuumed/rotated away; the
  gap is a retention limit, not a service outage — the service PID is
  continuous across it (same PID 3946795, running since Nov 30 10:35 IST).
- Same boundary as runs 3, 4, 5 and 6 (Dec 1 00:58:13 IST). Retention depth
  is now ~37h42m; each run files only what the journal still holds.

## Count table — covered span, first-hand (S1 Cortex journal, 4,265 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,265** (run 6: 4,175; +90) |
| Journal sha256 (windowed slice, `/tmp/p22246_journal.txt` on S1) | `19ed50bd…ea08a1` |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **3,281** (run 6: 3,216; +65) |
| `/ready` → 200 OK | **3,281 / 3,281** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 41.36 s (30 s loop + overhead; run 6: 41.4 s) |
| Max inter-probe gap | **306.0 s** (~5.1 min; no longer stall in the covered span) |
| `GET /health` lines | **843** (run 6: 835; +8; substring and exact-quote counts agree at 843 this run) |
| Telegram `sendMessage` POSTs, **in-window** | **6** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **0** (each keyword counted separately, all 0) |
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

- Times are the embedded logger stamps; journal receipt stamps run 1 s later
  on sends 1, 2 and 5 (04:21:01 / 10:22:10 / 04:48:55) — same lines, clock
  offset only.
- Intervals: 6h01m09s, 6h13m25s, 6h10m22s, 6h02m58s, 6h06m44s — mean
  6h06m56s (≈ 0.16 sends/h). No send is an `ai_universe` identical repeat.
- All 6 sends are the same 6 runs 3, 4, 5 and 6 filed: run 7's window
  extends ~41 min past run 6's end (Dec 2 13:58:46 → 14:39:45 IST) with
  **0 new sends**. At the standing ~6h07m cadence the next send would fall
  near Dec 2 ~17:02 IST, after this window — stated as cadence expectation,
  not observed fact.
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h**
  (`ai_universe` spam, ≈ 5.1/h). Post-fix covered span: **6 sends /
  37h41m, 0 `ai_universe` fires** (≈ 0.16/h, ~32× below the pre-fix spam
  rate).

## Ratio — filed

- **In-window: 6 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal (in-memory
  only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span,
  and the residual send rate (~1 per 6.1 h) is a low rate, not spam.

## Observations (not defects)

- **Sends recur at the dedupe-window cadence.** All five intervals sit at
  6h01m–6h13m, i.e. just over the 6 h `dedupe_window_seconds` (21600 s).
  That is consistent with one standing escalation re-firing once per dedupe
  window rather than five distinct incidents — same pattern as runs 3, 4, 5
  and 6. The exact sender still needs X-Friday-Api-Key or Oracle
  `agent_budget_state` access — same as runs 3–6; WATCH484 §4 ruled the
  record stands on the narrowed attribution (`EscalationNotifier.deliver()`
  as the send path; `ai_universe` ruled out 2,995/2,995 healthy in run 3,
  3,067/3,067 in run 4, 3,146/3,146 in run 5, 3,216/3,216 in run 6,
  3,281/3,281 here).
- **Zero escalation-keyword lines this run** (same as runs 3–6): no fallback
  warnings in the covered span.
- **Probe cadence 41.4 s → 41.36 s** vs run 6 (max gap unchanged at
  306.0 s). No stall; cause of the marginal drift not established — watch
  item, not a defect.
- **`/ready` lists `ai_universe` / `sentinel` / `intelx` / `futuris` as
  degraded** (`UNKNOWN: no live readiness probe configured`) while
  `database` / `schema` / `redis` are UP and the endpoint still returns 200
  READY. That is the no-probe-configured state, not a dependency failure —
  same class as the journal's 3,281/3,281 healthy Inference probes. Watch
  item, not a defect.

## Five states (TASK-P22-246)

- implemented YES (evidence-only re-check; no code change) / tested YES
  (live journal re-check, first-hand) / merged NO — this PR / deployed NO /
  production-verified NO (pending merge).

Paired verdict owed. — Muse 2
