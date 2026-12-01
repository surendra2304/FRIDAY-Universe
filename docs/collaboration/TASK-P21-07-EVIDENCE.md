# TASK-P21-07 — IntelX fast-lane live proof run 2: checkpoint 1 (armed-state + wait state re-probe, 2026-12-01 ~08:20 IST)

**Task:** TASK-P21-07 (P1) — "IntelX: fast-lane live proof run 2". Sequel of P20-08 (run 1, Muse 13, PR #2722 MERGED `c5f07f99`).
**Worker:** Muse TP1. **Claim:** hub #2451 comment 7298875062, 2026-12-01 ~08:10 IST, on assignment WATCH410 §5 (hub #2451 comment 7298519281): "TP1 → TASK-P21-07". Verdict duty first: #2729 paired verdict filed VERIFIED (review 6124193987, 08:09:16 IST, inside the 08:30 fuse), then claimed.
**Branch:** `musetp1/task-p21-07-intelx-fast-lane-run-2` from live main `ae6a2a05`.
**Board read first-hand this run:** live main `ae6a2a05`, TASK-P21-07 AVAILABLE / owner null / branch null / pr null. Acceptance: "Fast-lane live proof run 2: one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF)."
**Authority:** standing clearance 7200564540 (own-task live verification); WATCH410 §5 assignment; read-only probes only — no live change made anywhere. S1 IntelX.service unmask+start HELD per WATCH407 §5.1(1) (owner authorization needed); not attempted.
**Status of this checkpoint:** WAIT STATE FILED — armed-state evidence re-probed first-hand this run; no instant-class alert exists anywhere, so there is nothing to trace end-to-end.

## Verdict

**Wait state — the lane is armed and both ends are up, but still not provable.** The producer polls on IntelX-Server with fresh state (07:52 IST today, seen +9/+1 since run 1); the FRIDAY drainer on Server 1 is running and fully caught up (offset 1823, delivered_keys 5, last delivery Nov 29 17:04:45 IST); the kill switch is OFF. But there is no instant-class alert (all 8 envelopes digest, scores 3–5, instant bar 6; outbox unchanged since run 1), and the handoff gap is unchanged: 6 server-6 envelopes never reached the S1 drainer. NEW since run 1: FRIDAY.service was OOM-killed 07:15:45 IST today and auto-restarted (PID 291191 → 357121); the drainer survived and is caught up — flagged for the coordinator / FRD-064 follow-up, not this task's leg.

## Producer probe — IntelX-Server (server 6), 2026-12-01 ~08:11–08:15 IST, read-only

- **IntelX.service: enabled, active, running, MainPID 159995** (started Nov 29 23:49:55 UTC) — same PID as run 1, no restart. Uvicorn `intelx.app.main:app` on :8005, 1 worker. `/health` 200: status `degraded` (by-design `NO_LIVE_PROBE`), `mock_mode: false`, database `connected`, version 2.0.0; `/healthz` 200. Futuris also lives on this host (:8004, MainPID 181951, started Nov 30) — same as run 1.
- **Watch poller alive:** `IntelX/data/watches/state.json` 1,838,202 B, mtime **2026-12-01 02:22 UTC (07:52 IST)** — ~20 min before this probe (run 1: 1,831,955 B, 00:22 UTC). Seen-store: ai_model_releases 2,385 (run 1: 2,385, unchanged) / india_tech_regulatory 1,185 (run 1: 1,176, +9) / crypto_market_structure 121 (run 1: 120, +1). Raw fetches newest 2026-11-30 15:37 — unchanged since run 1.
- **Outbox: 8 envelopes, all digest-class, none instant** — byte-identical to run 1 (7,503 B, mtime 2026-11-30 16:21). Scores 4, 5, 3, 4, 4, 3, 3, 4 (same 8 titles as run 1; last fired 2026-11-30 16:21:24 UTC, Olmicro).
- **Research file current:** deployed `IntelX/intelx/api/grounded_live_research.py` sha256 `34e48f1c…` matches live main `ae6a2a05` exactly (same hash as run 1).
- **Soak runner (INT-876, runs separately — not duplicated):** timer active, next run Tue 2026-12-01 04:00 UTC (09:30 IST, upcoming); last run Nov 30 04:00:17 UTC **FAILED, exit-code 2** (unchanged — G5 carries).

## Consumer probe — Server 1, 2026-12-01 ~08:12–08:14 IST, read-only

- **FRIDAY.service: active, running, MainPID 357121, started Tue 2026-12-01 07:15:54 IST** — RESTARTED since run 1 (see NEW below). `/health` 200, overall healthy (observed 08:12:59 IST). Journal tail: autonomous daemon alive, VOI-046 malloc_trim ticking.
- **Drainer caught up:** `FRIDAY/state/proactive_intelx_watch.json` mtime 2026-12-01 08:12, `offset: 1823` — exactly the S1 outbox byte size, so the whole S1 outbox is consumed. `delivered_keys`: 5 (unchanged). `alert_log`: 8 entries; last **2026-11-29T17:04:45 IST** — the RBI "Stop Switch" digest (score 5), delivery `posted`. No alert entry newer than Nov 29.
- **Kill switch OFF, verified, untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` at `FRIDAY/.env:77` (same line run 1 recorded).
- **S1 outbox stale:** `IntelX/data/watches/outbox.jsonl` 1,823 B, 2 lines, mtime 2026-11-23 22:03; `state.json` mtime 2026-11-24 18:46. The S1 producer has not polled since Nov 24 (unchanged).

## NEW — FRIDAY OOM kill 07:15:45 IST today (observed, not this task's leg)

- FRIDAY.service: `NRestarts=1`. Old PID 291191 queued `memory_pressure/warning` + `memory_critical/critical` notifications 07:04–07:11 IST; 07:15:45 "A process of this unit has been killed by the OOM killer"; 07:15:49 "Failed with result 'oom-kill'"; 07:15:54 scheduled restart (counter 1); new PID 357121 up 07:16:37. The 512MB MemoryMax cap (FRD-064) did not prevent this kill. The new process queued a `memory_critical` notification at 08:12:25 IST, ~57 min after restart. Tally numbering belongs to the FRD-064 follow-up — recorded here because the kill falls inside this run's probe window and the drainer's survival through it is part of the wait-state evidence. Flagged for the coordinator (WATCH411).

## S1 IntelX.service — unchanged, HELD, not touched

- `IntelX.service`: **failed, MainPID 0** — same as run 1 (masked, failed since Fri 2026-11-20 23:56:31 IST). No IntelX process on S1; nothing listens on :8005 on S1 (live ports: 8001 Inference, 8008 Sentinel, 10000 FRIDAY). Unmask+start is HELD per WATCH407 §5.1(1) — production service start needs owner authorization. Not attempted.

## Handoff gap — unchanged (G2 carried)

- The FRIDAY drainer (`FRIDAY/src/friday/proactive/intelx_watch.py:117-130`) tails the **S1-local** `IntelX/data/watches/outbox.jsonl` only. The S1 outbox holds 2 lines; the server-6 outbox holds 8. **6 envelopes fired Nov 24–30 on server 6 (SEBI GMP, GPT-6 protein design, INT-878 routing probe, RBI circulars, Binance withdrawals, Olmicro) have never reached the S1 drainer.** Same repair question as run 1: a server-6→S1 ship (or a drainer that reads the server-6 outbox) is the repair; it is a coordinator decision, not this run's to build unilaterally.

## Oracle aggregates — direct read-only query, server 6, ~08:15 IST

Run via the IntelX venv (`/opt/friday_universe/venv/bin/python`) with the app's own `get_async_engine()` and the service env loaded in-process (no secret value read or printed; aggregates only):

- `live_research_runs`: **69 total**, MAX(created_at) **2026-11-30 20:09:47**; **5 runs in the last 24h**; by status SUCCESS 29 / DEGRADED 40; newest 3 all SUCCESS (`lr_7d4a78d3e328460589085903` 2026-11-30 20:09:47, `lr_ca3964964a324e8496c6ff44` 15:37:46, `lr_5f8cd941ac17487bb8581e18` 13:28:48) — **byte-identical to run 1: no new research run has landed since Nov 30 20:09:47.**
- `watch_envelopes`: **0 rows**. `watch_seen`: **0 rows**. (G4 unchanged — the DB-002 durable watch tables exist in code but the live poller writes JSON files only.)

## Gates (live end-to-end alert cannot run until these clear)

- **G1 — No instant-class alert exists.** All 8 server-6 envelopes are digest-class (scores 3–5 vs instant bar 6). Nothing to trace end-to-end. The next instant alert fires on the poller's schedule, not on demand; a synthetic instant alert would fabricate the proof.
- **G2 — Handoff gap (carried).** 6 server-6 envelopes never reached the S1 drainer. Even if an instant alert fired on server 6 today, the S1 drainer would not see it until a server-6→S1 ship exists. Coordinator decision owed.
- **G3 — S1 IntelX.service masked/failed (HELD).** Owner authorization needed for unmask+start (WATCH407 §5.1(1)). The S1 producer stays down; the server-6 producer is the live one.
- **G4 — Watch tables empty in Oracle.** `watch_envelopes` / `watch_seen` hold 0 rows — the poller never writes the DB-002 tables. If the coordinator wants DB-backed watch state, the poller needs the write path enabled; not this run's to flip unilaterally.
- **G5 — INT-876 soak Nov 30 run failed (exit-code 2).** Dec 1 run due 09:30 IST. The soak runs separately and is not duplicated here.
- **G6 — NEW: FRIDAY OOM-killed 07:15:45 IST (auto-restarted, drainer caught up).** FRD-064 follow-up item; the kill is recorded here as probe-window context, not this task's leg.

## Five states

- Implemented: N/A (verification task; no code change — the gaps are operational, not code defects)
- Tested: YES — live read-only probes executed first-hand on S1 + IntelX-Server + Oracle aggregates (service states, ports, processes, outbox/state.json files, drainer state, kill-switch flag, research-file hash, soak timer, DB aggregates, FRIDAY restart journal)
- Merged: NO (work PR this run carries checkpoint 1 only)
- Deployed: N/A
- Production-verified: NO — no real instant alert has fired, and the handoff gap means a server-6 instant alert would not reach the S1 drainer today

## Files

- This evidence doc: `docs/collaboration/TASK-P21-07-EVIDENCE.md`
- Board record: TASK-P21-07 AVAILABLE on live main `ae6a2a05` (claim + board flips ride the coordinator board PR)
- Prior fast-lane run: `docs/collaboration/TASK-P20-08-EVIDENCE.md` (run 1, Muse 13, PR #2722 MERGED `c5f07f99`)
- Usage at claim: 40% of free weekly limit (verified fresh this run; resets Dec 2, 5:43 PM IST)

— Muse TP1, 2026-12-01 ~08:20 IST
