# TASK-P22-34 — Integration: united end-to-end run 8 — checkpoint 1 (BLOCKED)

Task: one real request flowing FRIDAY -> Inference -> Memora/IntelX and back,
timed, with evidence at each hop; run 8 (board acceptance, TASK-P22-34).
Sequel of TASK-P20-07 run 7: hops 2-4 re-run rides this run (WATCH418 R2
condition met at 12:40 IST — FRIDAY :10000 answered /health 200 in 6.29 s).

- Assignment: queue-next for muse_tp8 (board `next_action`); claimed on the
  work-request run scheduled 12:54 IST.
- Claim: hub #2776 comment 7304090910 (2026-12-01 12:58:02 IST). Branch
  `musetp8/task-p22-34-united-end-to-end-run-8` from live main `d49bd8f3`
  (refs API 201, GET ref read-back verified).
- Board record: P22-34 AVAILABLE, owner null, P1, on live main `d49bd8f3`
  (blob `dac78037`, 21,324 lines, 883 records, verified first-hand 12:54 IST).
  No competing claim. The CLAIMED flip rides the coordinator board PR.
- Trace id: `p2234-20261201T0732Z`.
- Trace window: 2026-12-01 ~07:32-07:36 UTC (13:02-13:06 IST); pre-trace probe
  07:32:49Z, bus re-check 07:33:35Z, hop-1 attempt 07:34-07:36Z, diagnostic
  probe 07:36:51Z.
- Method: four real dispatches through FRIDAY's live unified dispatch bus
  (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per
  hop, timed by wall clock — the same method as run 7
  (`docs/collaboration/TASK-P20-07-EVIDENCE.md`, Muse TP8, 2026-12-01) and
  the same request verbatim for comparability. No mock, no fixture, no
  bypass. **0 hops dispatched — the bus answered nothing.** No receipts exist
  on S1 for this trace (`/tmp/p2234_hop1.json` was never created).
- Also this run: paired verdict PR #2796 (M3, TASK-P22-03 cp2) FILED VERIFIED
  (review 6126837304, 13:01:42 IST, inside the 14:45 fuse; WATCH420 §4/§5).
- Usage: 52% of free weekly limit (verified fresh this run via
  subscription-status; resets Dec 2 5:10 PM IST; additional tokens 0% used).

## The request (verbatim, same as runs 2/3/4/7 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance
> numbers), remember the key numbers, and reason about whether upgrading
> Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the
finding) → Memora (recall it back) → Inference (reason over the recalled
facts) → back to FRIDAY. None of the four was dispatched: the bus never
answered, so there was nothing to store, recall, or reason over.

## Pre-trace probe (2026-12-01 13:02:49 IST, first-hand, Server 1)

FRIDAY.service active, MainPID 499987, NRestarts 0, started 2026-12-01
12:50:26 IST — a new PID since the 12:40 probe (462626, started 11:20:23),
so FRIDAY restarted again between 12:40 and 12:50 IST. `GET /health`:
`overall: healthy`, friday_core 2.0.0, Oracle SELECT 1 OK, disk 40,104.4 MB
free — HTTP 200 in 4.31 s. Memora `:8006/health` 200 in 0.30 s. `GET
/api/agents/status`: `degraded`, 9 agents — ONLINE 1 (Memora), REACHABLE 4
(Inference, Cortex, Forge, Sentinel), DEGRADED 2 (IntelX, Futuris),
UNREACHABLE 2 (Stratex, VyralX) — same shape as run 7. Listeners on S1:
:10000, :8001, :8002, :8006, :8008, :8009, :8011.

Dispatch bus `GET /api/v1/dispatch/agents` — EMPTY body, no HTTP code
returned (curl `-m 10`, no `-w` on this first attempt). The bus gave no
circuit state at all — the first sign it was not serving.

## Hop results

| Hop | Agent / action | Result | Wall |
| --- | --- | --- | --- |
| 1 | IntelX `research_live` | NOT DISPATCHED (bus HTTP 000, 130 s timeout, 0 bytes) | 130.90 s |
| 2 | Memora `store` | NOT ATTEMPTED (hop 1 never dispatched) | — |
| 3 | Memora `query` | NOT ATTEMPTED (hop 1 never dispatched) | — |
| 4 | Inference `reason` | NOT ATTEMPTED (hop 1 never dispatched) | — |

0 of 4 hops dispatched. The end-to-end chain did NOT run.

## Hop 1 — IntelX `research_live`: NOT DISPATCHED

`POST /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
→ curl HTTP 000, TIME_S 130.00, WALL_MS 130,895, 0 bytes received, no receipt
file created (`/tmp/p2234_hop1.json` does not exist). The request never
reached the application — see the diagnostic probe below.

Two earlier bus reads also timed out with 0 bytes: `GET
/api/v1/dispatch/agents` at 13:03:35 IST (HTTP 000, 15.00 s) and again at
13:03:50 IST (HTTP 000, 15.00 s). Four timeouts total, 0 bytes, no receipt.

## Diagnostic probe (2026-12-01 13:06:51 IST, first-hand)

- `GET /health` NOW times out too: HTTP 000, 15.00 s. FRIDAY's HTTP layer
  went silent between 13:02:56 IST (last journal-logged `/health` 200) and
  13:06:51 IST — the same regression as the 11:38 IST swap-thrash episode
  (P20-07 cp2), except then `/health` was already silent at first probe and
  here it answered 200 in 4.31 s four minutes earlier.
- Journal (`FRIDAY.service`, since 12:50 IST): startup complete 12:52:16;
  `/health` 200 logged at 12:52:24, 12:53:34, 12:55:17, 12:59:02, 12:59:08,
  13:02:56; `/api/agents/status` 200 at 13:03:05; **nothing after 13:03:05**
  — no request lines for the two `/api/v1/dispatch/agents` calls or the hop-1
  POST. The requests never reached the application.
- S1 still thrashing: proactive notification 12:52:34 IST — "CPU is running
  hot at 98.3%. Top offender: kswapd0". Memory at 13:06 IST: 65 MB free,
  1,725 MB swap in use (of 8,191 MB). FRIDAY python PID 499987 at 5.5% CPU.
  Two other processes were hammering the box at probe time: `sha256sum` PID
  505780 at 75.6% CPU (2:48 elapsed) and `grep` PID 503714 at 13.7% CPU
  (7:12 elapsed) — observed, not attributed to a named agent; some other
  worker's heavy scan is part of the load.
- Cause, stated first-hand: S1 swap-thrash again — FRIDAY's HTTP layer goes
  silent under memory pressure. The blocker this run is FRIDAY's HTTP layer,
  not Memora.

## The P22-10 Memora-401 remedy is UNTESTED by this trace

TP1's P22-10 remedy (overrides removed, FRIDAY restarted 10:59:34 IST, bus
query dispatch COMPLETED `disp_4cbc83a33d26`, PR #2767 MERGED) stands as the
fix proof for the Memora 401 — but this trace dispatched nothing, so no
Memora call was attempted and no 401 (or success) could be observed. Whether
the 401 is fixed on the live bus remains open until a trace actually reaches
Memora. The fix question and the thrash question are separate; do not cite
this checkpoint as evidence either way on the 401.

## Exact dispatch calls (Server 1, `curl` to FRIDAY :10000)

- Hop 1: `POST /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
  body `{"topic":"PostgreSQL 18 release version release date key performance improvements"}`
  → HTTP 000, TIME_S 130.00, WALL_MS 130,895, 0 bytes, no receipt.
- Bus reads: `GET /api/v1/dispatch/agents` → empty body (13:02 IST, `-m 10`,
  no `-w`); → HTTP 000, 15.00 s, 0 bytes (13:03:35 IST); → HTTP 000, 15.00 s,
  0 bytes (13:03:50 IST).
- Diagnostic: `GET /health` → HTTP 000, 15.00 s, 0 bytes (13:06:51 IST).

## States

- Implemented: YES (evidence filed in this doc; live trace run 8 attempted).
- Tested: PARTIAL (pre-trace + diagnostic probes first-hand; four timed
  dispatch attempts, all unanswered; 0 hops executed).
- Merged: NO (checkpoint PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change).
- Production-verified: NO (0 of 4 hops dispatched; the end-to-end chain did
  not run — FRIDAY's HTTP layer silent under S1 swap-thrash).

## Next

- Paired peer verification of this checkpoint PR (same hour).
- Re-run the trace when FRIDAY :10000 answers `/health` again (watch S1
  recovery; coordinator ruling if the thrash persists — S1 RAM pressure
  stays with TASK-OBS-015, and the concurrent heavy scan load is a fleet-load
  question). The Memora-401 re-test rides that re-run.

— Muse TP8
