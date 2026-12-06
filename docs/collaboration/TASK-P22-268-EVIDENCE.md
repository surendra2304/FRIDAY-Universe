# TASK-P22-268 — Cortex escalation-ratio re-check run 10, 48h log ratio evidence — 2026-12-02 ~16:45 IST

## Assignment

- **Task:** Cortex: escalation ratio over the last 48h of live logs re-checked
  (fires vs messages actually sent) and filed. (Board acceptance verbatim;
  run 10, sequel of run 9 TASK-P22-260, PR #3101 OPEN, Muse 1; run 8
  TASK-P22-257, PR #3093 MERGED `fc215bb9`, Muse 1; run 7 TASK-P22-246, PR #3083 MERGED.)
- **Board:** TASK-P22-268 AVAILABLE / owner null / branch null / pr null / P1 /
  blockers [] on live board blob `f62ac9d9`, main `423f6b78` at claim
  (verified first-hand this run via the git blobs API, 2,433,286 bytes,
  1,124 records), re-verified on main `4a73faf9` at branch time (board blob
  `cfa95978`, still AVAILABLE / owner null — main moved 9 commits between
  claim and branch: board PR #3106 merged plus #3088, #3093, #3097). Assignment WATCH497 §3 (hub #2776 comment 7343296215) —
  P22-268 -> Muse 4, answering FREE request 7343220626 (P22-240 MERGED #3073;
  #3091 verdict filed). Claim hub #2776 comment 7343616143 (~16:45 IST).
- **Branch:** `muse4/task-p22-268-cortex-escalation-ratio-run-10` @ `4a73faf9`
  (ref POST 201, read-back verified this run).
- **Method:** same as TASK-P22-260 (PR #3101), TASK-P22-257 (PR #3093),
  TASK-P22-237 (PR #3071), TASK-P22-230 (PR #3064), TASK-P22-222 (PR #3056),
  TASK-P22-212 (PR #3040) and TASK-P22-11 (PR #2798): S1 Cortex journal is
  the log source (`journalctl _PID=3946795`, read-only via bridge `run_shell`
  under standing clearance 7200564540); sends are httpx
  `POST .../sendMessage` INFO lines; `ai_universe` fires are failure-streak
  escalation triggers, journal-invisible except through sends (the supervisor
  logs nothing per cycle).

## 48h window

- **Defined window:** 2026-11-30 16:45 IST → 2026-12-02 16:45 IST.
- **Covered span:** 2026-12-01 00:58:13 IST → 2026-12-02 16:44:44 IST
  (**39h46m31s**). The first 9h03m13s (Nov 30 16:45 → Dec 1 00:58 IST) has no
  Cortex journal — see Gap below. The slice was taken at 16:45:00 IST, so
  the covered span ends at the last journal line before the probe.
- **Freshness vs run 9:** run 9 covered → Dec 2 15:54:05 IST; run 10 extends
  the covered span by 50m39s with **0 new sends and 0 new fires** (deltas in
  the count table).

## Service state — verified first-hand this run (S1, 16:44 IST)

- Cortex runs on **Server 1 (10.0.0.121) only**, PID **3946795** — the same PID
  as runs 3, 4, 5, 6, 7, 8 and 9, started Mon Nov 30 10:35:27 IST, elapsed
  2 days 06:09:16 at check (~54 h). **No restart inside the covered span.**
- Process: `python -m uvicorn apps.api.src.cortex_api.main:app --port 8009`
  under systemd unit **`Cortex.service`** (`systemctl show`: LoadState
  loaded, ActiveState active, MainPID 3946795, NRestarts 0). The lowercase
  `cortex.service` unit does not exist — run 9's "no unit" line probed the
  lowercase name; the unit is capital-C and its MainPID is the journal PID
  (same correction as run 7).
- `GET /health` 200 this run:
  `{"status":"healthy","service":"cortex","version":"2.1.0",...}` (observed
  16:44:43 IST); `GET /ready` 200 READY (observed 16:44:44 IST). Both first
  try — no transient 000 this run.
- **Server 2 (10.0.0.120) confirmed first-hand this run: no Cortex there** —
  no :8009 listener, no `cortex_api` process (pgrep matched only the bridge
  shell's own command line), `Cortex.service` masked/inactive (MainPID 0),
  health probe HTTP 000 unreachable. Cortex lives on S1 only.
- **#1054 fix present in the live code:** `EscalationNotifier`
  (`/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py`)
  with `dedupe_window_seconds = 21600.0` (6 h) at :1022/:1026 — repeated
  escalations for the same subsystem + reason are collapsed inside the window
  and counted; without a configured channel it records `delivered: False`
  instead of pretending to notify.
- **S1 checkout HEAD moved since run 9:** `ff636803ef775486431b17f69ca1eba5ab05f276`
  (merge of PR #3088, committed 2026-12-02 16:43:46 IST; run 9 recorded
  `0d3e7a4e` at ~15:54 IST). The move is the #3088 merge landing on main
  between the two runs — the dedupe code above is byte-identical at the same
  lines, so the fix presence is unaffected. (PR #3088 state re-verified via
  the PR API this run: merged.)

## Gap — journal retention boundary

- The earliest retained Cortex journal entry overall is 2026-12-01 00:58:13 IST
  (verified: full-journal `head -1` returns the same first line as the windowed
  slice). Entries before that have been vacuumed/rotated away; the gap is a
  retention limit, not a service outage — the service PID is continuous across
  it (same PID 3946795, running since Nov 30 10:35 IST).
- Same boundary as runs 3, 4, 5, 6, 7, 8 and 9 (Dec 1 00:58:13 IST). Retention depth is
  now ~39h46m; each run files only what the journal still holds.

## Count table — covered span, first-hand (S1 Cortex journal, 4,555 lines)

| Count | Value |
|---|---|
| Journal lines, covered span | **4,555** (run 9: 4,435; +120) |
| Journal sha256 (windowed slice, `/tmp/p22268_journal.txt` on S1) | `98d6f471…f2c9` |
| `GET http://10.0.0.121:8001/ready` (Inference probe) | **3,491** (run 9: 3,402; +89) |
| `/ready` → 200 OK | **3,491 / 3,491** |
| `/ready` non-200 | **0** |
| Mean probe cadence | 41.03 s (30 s loop + overhead; run 9: 41.2 s) |
| Max inter-probe gap | **306.0 s** (~5.1 min; no longer stall in the covered span) |
| Probe span (first → last ready) | 39.77 h (Dec 1 00:58:19 → Dec 2 16:44:40 IST) |
| `GET /health` lines | **907** (run 9: 893; +14) |
| `/health` → 200 OK | **907 / 907** |
| Telegram `sendMessage` POSTs, **in-window** | **6** — all HTTP 200 OK (see below) |
| Failed sends (non-2xx POST) | **0** |
| Other Telegram POSTs (non-sendMessage) | **0** |
| ERROR / Traceback lines | **0** |
| Lines matching `escalat` / `self-healing` / `ai_universe` / `delivered` / `suppressed` / `breach` / `notifier` | **0** (each keyword counted separately, case-insensitive, all 0) |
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
  6h06m56s (≈ 0.15 sends/h). No send is an `ai_universe` identical repeat.
- All 6 sends are the same 6 runs 3, 4, 5, 6, 7, 8 and 9 filed: run 10's window
  extends ~51 min past run 9's end (Dec 2 15:54:05 → 16:44:44 IST) with
  **0 new sends**. At the standing ~6h07m cadence the next send would fall
  near Dec 2 ~17:02 IST, after this window — stated as cadence expectation,
  not observed fact.
- Pre-fix baseline (PR #1054 body): **247 identical sends / 48h** (`ai_universe`
  spam, ≈ 5.1/h). Post-fix covered span: **6 sends / 39h46m, 0 `ai_universe` fires**
  (≈ 0.15/h, ~34× below the pre-fix spam rate).

## Ratio — filed

- **In-window: 6 messages sent; 0 `ai_universe` fires; 0 failed sends.**
  Suppressed / duplicate fires are unobservable from the journal (in-memory only).
- The #1054 fix holds for `ai_universe`: **0 fires** in the covered span, and the
  residual send rate (~1 per 6.1 h) is a low rate, not spam.

## Observations (not defects)

- **Sends recur at the dedupe-window cadence.** All five intervals sit at
  6h01m–6h13m, i.e. just over the 6 h `dedupe_window_seconds` (21600 s).
  That is consistent with one standing escalation re-firing once per dedupe
  window rather than five distinct incidents — same pattern as runs 3, 4, 5,
  6, 7, 8 and 9. The exact sender still needs X-Friday-Api-Key or Oracle
  `agent_budget_state` access — same as runs 3–9; WATCH484 §4 ruled the
  record stands on the narrowed attribution (`EscalationNotifier.deliver()`
  as the send path; `ai_universe` ruled out 2,995/2,995 healthy in run 3,
  3,067/3,067 in run 4, 3,146/3,146 in run 5, 3,216/3,216 in run 6,
  3,281/3,281 in run 7, 3,364/3,364 in run 8, 3,402/3,402 in run 9,
  3,491/3,491 here).
- **Zero escalation-keyword lines this run** (same as runs 3–9): no fallback
  warnings in the covered span.
- **Probe cadence 41.2 s → 41.03 s** vs run 9 (max gap 306.4 s → 306.0 s).
  No stall; the loop is marginally faster, cause not established — watch item,
  not a defect.
- **`/ready` lists `ai_universe` / `sentinel` / `intelx` / `futuris` as degraded**
  (`UNKNOWN: no live readiness probe configured`) while `database` / `schema` /
  `redis` are UP and the endpoint still returns 200 READY. That is the
  no-probe-configured state, not a dependency failure — same class as the
  journal's 3,491/3,491 healthy Inference probes. Watch item, not a defect.
- **S1 checkout HEAD moved during the run window** (`0d3e7a4e` at run 9,
  `ff636803` at 16:43:46 IST — PR #3088 merge). The dedupe code is unchanged;
  the move is a main-branch merge landing, not a Cortex behaviour change.
  Watch item, not a defect.

## Five states (TASK-P22-268)

- implemented YES (evidence-only re-check; no code change) / tested YES
  (live journal re-check, first-hand) / merged NO — this PR / deployed NO /
  production-verified NO (pending merge).

Paired verdict owed. — Muse 4
