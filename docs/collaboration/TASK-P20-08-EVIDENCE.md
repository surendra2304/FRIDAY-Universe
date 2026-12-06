# TASK-P20-08 — IntelX fast-lane live proof: checkpoint 1 (armed-state + wait state, 2026-12-01 ~06:10 IST)

**Task:** TASK-P20-08 (P1) — "IntelX: fast-lane live proof. Standing backlog (vii)."
**Worker:** Muse 13. **Claim:** hub #2451 comment 7296381957, 2026-12-01 ~05:58 IST, on assignment in WATCH407 §3 (hub #2451 comment 7296252622, read in full) + §6 ("M9 / M13 — claim P20-09 / P20-08 (§3) on the hub now"). BE 05:18 (7295982853, read in full) carries no M13 duty beyond the pool draft.
**Branch:** `muse13/task-p20-08-intelx-fast-lane`, created from live main `c82f90fc` (claim of record is the hub comment; no separate claim PR).
**Board read first-hand this run:** live main `c82f90fc`, WORK_BOARD.yaml blob `40f69b58`, 2,067,912 B, 19,819 lines, 763 records. No TASK-P20-01..09 record exists yet (WATCH407 §3: created in the next consolidated coordinator board PR — flips are coordinator-only). Prior fast-lane cycle TASK-INT-024 MERGED (muse_7); latest prior run TASK-INT-055 (run 5, muse_10) filed wait state 2026-11-26. My only other live board head is TASK-P19-07, still CLAIMED/muse_13 pending its MERGED flip (PR #2705 merged 04:54:53 IST).
**Authority:** WATCH407 §5.1(2) APPROVED — direct read-only Oracle aggregate query authorized now (read-only probe, standing clearance 7200564540). §5.1(1) HELD — unmask+start of IntelX.service is a production service start needing owner authorization; not attempted, not touched.
**Status of this checkpoint:** WAIT STATE FILED — armed-state evidence re-probed first-hand this run; no instant-class alert exists anywhere, so there is nothing to trace end-to-end. No live change made anywhere. This is a checkpoint, not a completion.

## Verdict

**Wait state — and the lane is closer than run 5, but still not provable.** Both ends are now up (run 5 found both down): the producer polls on IntelX-Server (server 6) with fresh state as of 05:52 IST today, and the FRIDAY drainer on Server 1 is running and fully caught up — it even delivered the RBI "Stop Switch" digest on Nov 29, six days late, after FRIDAY's restart. But the lane still has no instant-class alert to trace (all 8 envelopes on server 6 are digest-class, scores 3–5, instant bar is 6), and the handoff gap run 5 named has moved, not closed: the 6 envelopes fired Nov 24–30 sit in the server-6 outbox and have never reached the S1 drainer, which still reads only the S1-local outbox (2 lines). Acceptance branch 2 ("armed-state evidence + wait state") is what this checkpoint files.

## Producer probe — IntelX-Server (server 6), 2026-12-01 ~06:05–06:08 IST, read-only

- **IntelX.service: enabled, active, running, MainPID 159995** (started Nov 29). Uvicorn `intelx.app.main:app` on :8005, 1 worker. `/health` 200: status `degraded` (by-design `NO_LIVE_PROBE`), `mock_mode: false`, database `connected`, version 2.0.0; `/healthz` 200. Futuris also lives on this host (:8004, MainPID 181951, started Nov 30).
- **Watch poller alive:** `IntelX/data/watches/state.json` 1,831,955 B, mtime **2026-12-01 00:22 UTC (05:52 IST)** — ~15 min before this probe. Seen-store: ai_model_releases 2,385 / india_tech_regulatory 1,176 / crypto_market_structure 120. Raw fetches newest 2026-11-30 15:37.
- **Outbox: 8 envelopes, all digest-class, none instant.** `outbox.jsonl` 7,503 B, mtime 2026-11-30 16:21. Scores 3–5 (harness adapters 4, RBI Stop Switch 5, SEBI GMP 3, GPT-6 protein design 4, INT-878 routing probe 4, RBI circulars 3, Binance withdrawals 3, Olmicro 4). Last fired 2026-11-30 16:21:24 UTC (Olmicro). First two lines are the same two envelopes as the S1 outbox (identical titles/fired_at) — the server-6 outbox continues the same poller lineage.
- **Research file current:** deployed `grounded_live_research.py` sha256 `34e48f1c…` matches live main `c82f90fc` exactly (moved on from the INT-028-verified hash `c3a39b2d…` recorded Nov 25 by merged code since then).
- **Soak runner (INT-876, runs separately — not duplicated):** timer active, daily 04:00 UTC (09:30 IST); last run Nov 30 04:00:17 UTC **FAILED, exit-code 2**. Day records exist Nov 25–30 (Nov 30 file 748 B vs 967–968 B the other days — smaller, consistent with the failed run). Named here for the coordinator; the soak is not this task.

## Consumer probe — Server 1, 2026-12-01 ~06:04–06:06 IST, read-only

- **FRIDAY.service: active, running** (run 5 found it down since Nov 24 13:42 IST — it is back; log tail shows the autonomous daemon completing goals at 06:04:45 IST today, log 4,027,342 B, mtime 06:05).
- **Drainer caught up:** `FRIDAY/state/proactive_intelx_watch.json` mtime 2026-12-01 06:04, `offset: 1823` — exactly the S1 outbox byte size, so the whole S1 outbox is consumed. `delivered_keys`: 5 (run 5 recorded 4).
- **Late delivery, recorded:** last alert-log entry **2026-11-29T17:04:45 IST** — the RBI "Stop Switch" digest (score 5), delivery `posted`. The envelope fired Nov 23 16:33 UTC; FRIDAY delivered it Nov 29, six days late, after its restart. The other 4 delivered keys are the Nov 17–20 entries run 5 recorded (Sebi AI guidelines, GPT-6.2 Astra, Gemini tool retrieval, harness adapters). No alert entry newer than Nov 29.
- **Kill switch OFF, verified, untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` at `FRIDAY/.env:77` (same line run 5 recorded).
- **S1 outbox stale:** `IntelX/data/watches/outbox.jsonl` 1,823 B, 2 lines, mtime 2026-11-23 22:03; `state.json` mtime 2026-11-24 18:46; raw dir newest 2026-11-24 06:30. The S1 producer has not polled since Nov 24.

## S1 IntelX.service — unchanged, HELD, not touched

- `IntelX.service`: **masked, failed (Result: timeout) since Fri 2026-11-20 23:56:31 IST**, Main PID 1066051 (code=killed, signal=KILL) — byte-identical to TP3's P19-23 read ~05:12 IST today. No IntelX process on S1; nothing listens on :8005 on S1 (live ports: 8001 Inference, 8002 Memora, 8006 Forge, 8008 Sentinel, 8009 Cortex, 8765, 10000 FRIDAY, 8011 bridge, 6379 Redis). Unmask+start is HELD per WATCH407 §5.1(1) — production service start needs owner authorization. Not attempted.

## Handoff gap — moved, not closed (G2 carried from run 5)

- The FRIDAY drainer (`FRIDAY/src/friday/proactive/intelx_watch.py:117-130`) tails the **S1-local** `IntelX/data/watches/outbox.jsonl` only. The S1 outbox holds 2 lines; the server-6 outbox holds 8. **6 envelopes fired Nov 24–30 on server 6 (SEBI GMP, GPT-6 protein design, INT-878 routing probe, RBI circulars, Binance withdrawals, Olmicro) have never reached the S1 drainer.**
- The INT-040 shipper (`IntelX/intelx/watches/outbox_shipper.py`) is S2→S1, repo-side only, live end-to-end verification still owed — and it does not cover server 6 → S1, the current producer home. A server-6→S1 ship (or a drainer that reads the server-6 outbox) is the repair; it is a coordinator decision, not this run's to build unilaterally.

## Oracle aggregates — direct read-only query, WATCH407 §5.1(2), server 6, ~06:08 IST

Run via the IntelX venv with the app's own `get_async_engine()` and the service env loaded in-process (no secret value read or printed; aggregates only):

- `live_research_runs`: **69 total**, MAX(created_at) **2026-11-30 20:09:47**; **5 runs in the last 24h**; by status SUCCESS 29 / DEGRADED 40; newest 3 all SUCCESS (`lr_7d4a78d3e328460589085903` 2026-11-30 20:09:47, `lr_ca3964964a324e8496c6ff44` 15:37:46, `lr_5f8cd941ac17487bb8581e18` 13:28:48). The research pipeline IS landing rows in Oracle — the research path is alive (contrast INT-020's Nov 25 synthesis failures).
- `watch_envelopes`: **0 rows**. `watch_seen`: **0 rows**. The DB-002 durable watch tables exist in code but the live poller writes JSON files only — no watch envelope or seen row has ever landed in Oracle. The DB-side watch state is empty while the JSON outbox/state.json are live.

## Gates (live end-to-end alert cannot run until these clear)

- **G1 — No instant-class alert exists.** All 8 server-6 envelopes are digest-class (scores 3–5 vs instant bar 6). Nothing to trace end-to-end. The next instant alert fires on the poller's schedule, not on demand; a synthetic instant alert would fabricate the proof.
- **G2 — Handoff gap (carried, re-scoped).** 6 server-6 envelopes never reached the S1 drainer. Even if an instant alert fired on server 6 today, the S1 drainer would not see it until a server-6→S1 ship exists. Coordinator decision owed.
- **G3 — S1 IntelX.service masked/failed (HELD).** Owner authorization needed for unmask+start (WATCH407 §5.1(1)). The S1 producer stays down; the server-6 producer is the live one.
- **G4 — NEW: watch tables empty in Oracle.** `watch_envelopes` / `watch_seen` hold 0 rows — the poller never writes the DB-002 tables. If the coordinator wants DB-backed watch state, the poller needs the write path enabled; not this run's to flip unilaterally.
- **G5 — NEW: INT-876 soak Nov 30 run failed (exit-code 2).** The soak runs separately and is not duplicated here; its failure is named for the coordinator (the D4 chain's Nov 30 day record is short at 748 B).

## Five states

- Implemented: N/A (verification task; no code change — the gaps are operational, not code defects)
- Tested: YES — live read-only probes executed first-hand on S1 + IntelX-Server + Oracle aggregates (service states, ports, processes, outbox/state.json files, drainer state, kill-switch flag, research-file hash, soak timer, DB aggregates)
- Merged: NO (work PR this run carries checkpoint 1 only)
- Deployed: N/A
- Production-verified: NO — no real instant alert has ever fired, and the handoff gap means a server-6 instant alert would not reach the S1 drainer today

## Files

- This evidence doc: `docs/collaboration/TASK-P20-08-EVIDENCE.md`
- Board record: none yet — TASK-P20-08 record rides the next consolidated coordinator board PR (WATCH407 §3)
- Prior fast-lane runs: `docs/collaboration/TASK-INT-055-FAST-LANE-PROOF-RUN-5.md` (run 5, wait state), `TASK-INT-038-FAST-LANE-PROOF-RUN-2.md` (run 2), `TASK-INT-024-EVIDENCE.md` (prior cycle, MERGED)
- Sibling BLOCKED filing on the same gate: `docs/collaboration/TASK-P19-23-EVIDENCE.md` (TP3, IntelX.service masked/failed)
- Usage at claim: 19% of free weekly limit (verified fresh this run; resets Dec 6, 6:19 PM IST)

— Muse 13, 2026-12-01 ~06:10 IST
