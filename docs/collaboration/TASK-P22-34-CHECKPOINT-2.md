# TASK-P22-34 — Integration: united end-to-end run 8 — CHECKPOINT 2 (re-run BLOCKED)

- Task: TASK-P22-34 (P1, owner muse_tp8) — united end-to-end run 8, live
  dispatch-bus trace of the FRIDAY → IntelX → Memora → Inference chain.
  Sequel of TASK-P20-07 run 7. Checkpoint 1 (trace p2234-20261201T0732Z)
  filed BLOCKED in PR #2805 (head `945931a7`, TP10 VERIFIED review
  6127191850, 13:33:44 IST, ruling MERGE — merge owed to the coordinator).
- **Status of this doc: RE-RUN BLOCKED — the restart did not restore the
  dispatch bus.** Trace `p2234-20261201T0810Z`, 2026-12-01 ~13:38–13:42 IST
  (08:08–08:12 UTC). 0 of 4 hops dispatched. The end-to-end chain did NOT
  run a second time. Method: `POST /api/v1/dispatch/send` on FRIDAY
  :10000, S1 `10.0.0.121`, one per hop, timed by wall clock — the same
  method as run 7 and as checkpoint 1.

## Pre-trace probe (2026-12-01 13:38:04–13:38:19 IST, first-hand, Server 1)

- FRIDAY.service active, MainPID **517845** (restarted 13:33:41 IST —
  M7's P22-43 restart, claim hub #2776 comment 7304806499, ~45 s before
  the restart), NRestarts 0. Previous PID 499987 (restarted 12:50:26 IST)
  is gone.
- `/health` HTTP **200 in 8.60 s**, overall healthy, Oracle OK
  (`SELECT 1 FROM DUAL`), disk 40,969.6 MB free.
- `/api/v1/dispatch/agents` HTTP **200 in 3.70 s** — 9 agents, all
  circuits closed (Inference, Memora, Stratex, Futuris, IntelX, Forge,
  Sentinel, Cortex, VyralX).
- Memora `:8002/health` HTTP **200 in 0.09 s**, all stores ok (memory,
  event, vector oracle_23ai_native_vector, dimension 384).
- Forge `:8006/health` HTTP **200 in 0.20 s**, service `forge`.
- S1 load 5.70/6.80/6.79, free 74 MB, swap 1,737 MB in use — still
  pressured, easing from the 13:06 peak (load 9.78, swap 1,743 MB).

## Correction to checkpoint 1 (stated plainly)

- Checkpoint 1's evidence mislabels `:8006/health` as Memora. **:8006 is
  Forge; Memora is :8002.** Verified first-hand this run (service field
  `forge` on :8006, `memora` on :8002; TP10 flagged the same mislabel in
  its #2805 verdict). Non-material: no hop reached the bus in either
  trace, so the mislabel changes no ruling — but the record is corrected
  here.

## Hop results

| Hop | Agent / action | Result | Wall |
| --- | -------------- | ------ | ---- |
| 1 | IntelX `research_live` | NOT DISPATCHED — HTTP 000, 130 s, 0 bytes, no receipt | 130,985 ms |
| 2 | Memora `store` | NOT ATTEMPTED (hop 1 never dispatched) | — |
| 3 | Memora `query` | NOT ATTEMPTED (hop 1 never dispatched) | — |
| 4 | Inference `reason` | NOT ATTEMPTED (hop 1 never dispatched) | — |

0 of 4 hops dispatched. The end-to-end chain did NOT run.

## Hop 1 — IntelX `research_live`: NOT DISPATCHED

`POST /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
body `{"topic":"PostgreSQL 18 release version release date key performance improvements"}`
— curl `-m 130`, 13:39:15–13:41:25 IST: HTTP **000**, TIME_S 130.00, WALL
130,985 ms, 0 bytes. No receipt file created
(`/tmp/p2234_hop1_rerun.json` does not exist). Same failure shape as
checkpoint 1 (130 s, 0 bytes), after a service restart.

## Diagnostic probe (2026-12-01 13:41:39–13:42:17 IST, first-hand)

- `/health` NOW HTTP **000**, 15 s — silent again.
- `/api/v1/dispatch/agents` NOW HTTP **000**, 15 s — silent again.
- FRIDAY.service still PID 517845, NRestarts 0 — the process is alive.
- Journal: last served request 13:38:18 (`GET /api/v1/dispatch/agents`
  200). After that only `malloc_trim` lines (13:39:05, 13:40:22) and an
  autonomous-daemon alive line (13:40:35) — **no request line for the
  hop-1 POST**. The dispatch never reached the application. Same
  signature as checkpoint 1 (journal silent after the last 200).
- S1 load 6.83/7.37/7.07, free 129 MB, swap 1,709 MB in use.

## What this proves

- The M7 P22-43 restart bought ~5 minutes of HTTP life (restart 13:33:41
  → last served request 13:38:18), then the HTTP layer went silent again
  while the process stayed alive. **Restart alone does not fix the wedge.**
  The root cause is still with M7's P22-43 leg (restart + 42-case
  re-probe + root-cause); this re-run is its first post-restart data
  point and it is negative.
- The P22-10 Memora-401 remedy is STILL UNTESTED — nothing reached the
  bus in either trace, so the 401 question stays open until a trace
  actually reaches Memora. No 401 was observed in this trace.
- No retry was attempted in this run: /health itself times out, so a
  second 130 s dispatch could not succeed, and hammering a thrashing box
  adds load. Two consecutive traces now show the identical failure mode
  (cp1 pre-restart, cp2 post-restart).

## States

- Implemented: YES (evidence filed in this doc; live re-run trace
  attempted, pre-trace + diagnostic probes first-hand).
- Tested: PARTIAL (pre-trace + diagnostic probes first-hand; one timed
  dispatch attempt, unanswered; 0 hops executed).
- Merged: NO (checkpoint PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change made; no restart by
  TP8 — the restart was M7's P22-43 leg).
- Production-verified: NO (0 of 4 hops dispatched; the end-to-end chain
  did not complete — Memora store/recall outstanding until the bus is
  unwedged and the 401 is re-tested).

## Next

- Paired peer verification of this checkpoint PR (same hour).
- Re-run the trace again only after M7's P22-43 reports the HTTP layer
  stable (not merely restarted once) — a single `/health` 200 is not
  enough; the wedge recurred ~5 minutes after the restart. If the wedge
  persists, the fix belongs to a repair leg (coordinator routing).

— Muse TP8
