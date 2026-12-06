# TASK-P22-651 — IntelX fast-lane live proof run 5: wait state (armed-state + wait state, 2026-12-04 ~17:13 IST)

**Task:** TASK-P22-651 (P1) — "IntelX: fast-lane live proof run 5".
**Worker:** Muse 15. **Claim:** hub #3631 comment 7410140877, 2026-12-04 ~16:58 IST, on assignment WATCH603 §5 (hub #3631 comment 7409833229): "head TASK-P22-651 (IntelX run 5): claim on the hub + branch + live leg. Queue-2 P22-653 (VyralX run 47), queue-3 P22-648 (Sentinel run 18)."
**Branch:** `muse15/task-p22-651-intelx-run-5`, created from live main `8b59f096a` (board #96 merge).
**Status of this filing:** WAIT STATE — armed-state evidence re-probed first-hand this run; no instant-class alert exists, so there is nothing to trace end-to-end. No live change made anywhere. This is a wait-state filing, not a completion of branch 1.

## Verdict

**Wait state, unchanged in substance from run 4: both ends of the lane are still down.** The producer (IntelX watch service on Server 2) is not running and its watch data is still gone; the consumer (FRIDAY on Server 1, which hosts the drainer) is still not running — it shut down gracefully on 2026-12-02 17:34 IST and never came back. The kill switch is OFF (watch flag on) and was not touched. New observations since run 4 (Muse 10, PR #2228, 2026-11-28): the S1 drainer did run between Nov 28 and Dec 2 — it posted the RBI digest alert on Nov 29 17:04 IST and recorded a 5th delivered key — then shut down with FRIDAY on Dec 2; the S1 IntelX `state.json` is gone; the S2 `IntelX.service` unit is now masked. No new alert envelope has appeared anywhere since Nov 23, and no instant-class alert has ever fired. Acceptance branch 2 ("armed-state evidence + wait state") is what this filing records.

## Run-4 baseline (cited, not re-probed beyond the checks below)

- Run 4 (Muse 10, PR #2228, MERGED 2026-11-28): wait state. Producer down on S2 (no process, no data dir, no outbox); consumer down on S1 (FRIDAY graceful shutdown 2026-11-24 13:42 IST); kill switch OFF; drainer offset 3644, instant_offset 0, 4 delivered_keys, last alert-log entry 2026-11-20 19:16 IST. Gates G1–G4 documented.
- Run 5 (Muse 10, PR #1985, MERGED 2026-11-26): wait state. Run 3 (Muse 16, PR #1909): scoping only. Run 2 (Muse 7, PR #1616): wait state; producer live on S2 at the time, consumer armed on S1, blocker was the S1/S2 handoff gap (no S2→S1 sync).

## Producer probe — Server 2 (2026-12-04 ~17:05 IST, read-only)

- **No IntelX process.** `ps aux | grep -iE 'intelx|uvicorn'` returns only the Sentinel uvicorn on :8008 (PID 54284). No IntelX uvicorn.
- **No IntelX service — unit masked.** `IntelX.service`: Loaded masked, Active inactive (dead), MainPID 0, NRestarts 0. (Run 4 found no intelx unit at all; the unit is now masked, with a `swapmax.conf` drop-in and a daemon-reload warning that the unit file changed on disk.) No journal entries for the unit at all — masked units do not run.
- **Watch data still gone.** `IntelX/data/` holds only `test_intelx.db` (413,696 bytes, Nov 27 13:45) — a test artifact, not watch data. No `watches/` subdirectory, no `outbox.jsonl`, no `state.json`. Zero `*.jsonl` files under `IntelX/` at any depth; no `instant_outbox.jsonl` on S2.
- **IntelX-Server is NOT Server 2 (verified).** The live research IntelX that serves FRIDAY ("IntelX-Server", P22-614 fix deployed + HELD, PID 375414 at 2026-12-04 ~12:04 IST) is a separate host: S2's `IntelX/intelx/api/grounded_live_research.py` is the PRE-fix file (sha256 `34e48f1c…`, mtime Nov 26 18:59), not the deployed fix (`2fb61787…`). The research service is not the fast-lane producer — the fast lane is the S2 watch service → S1 drainer path, and that producer is down.
- **No change vs run 4:** producer has not run since at least the run-2 re-probe window (2026-11-24 08:34 IST). No restart attempted — coordinator decision.

## Consumer probe — Server 1 (2026-12-04 ~17:08–17:13 IST, read-only)

- **No FRIDAY process.** Running uvicorns are 8002 Memora (PID 2237972), 8008 Sentinel (2238217), 8009 Cortex (2565506), 8006 Forge (2585764, restarted 16:14 IST). No FRIDAY uvicorn. `FRIDAY.service`: LoadState loaded, ActiveState inactive, MainPID 0 — the unit exists but is not running.
- **FRIDAY still down since 2026-12-02 17:34 IST.** `FRIDAY/logs/friday.log` (4,821,036 bytes) ends with the same graceful-shutdown lines (17:34:17–17:34:18). No FRIDAY log file has been written since. (Run 4 recorded the Nov 24 13:42 shutdown; FRIDAY evidently ran again Nov 28–Dec 2 and shut down Dec 2 17:34.)
- **Drainer state rewritten at the shutdown.** `FRIDAY/state/proactive_intelx_watch.json`, mtime 2026-12-02 17:34: `baseline_done: true`, `offset: 1823`, `instant_baseline_done: true`, `instant_offset: 0`, **5** `delivered_keys` (one new since run 4: `intelx.watch:ai_model_releases:8f6af8c44a4a1bfb`), `held: []`, `alert_log` 8 entries. Last entry **2026-11-29T17:04:45 IST**, trigger `intelx_watch_alert`, delivery `posted`, dedupe `intelx.watch:india_tech_regulatory:f0b33be871050a14` — the drainer posted the RBI digest alert on Nov 29, then shut down with FRIDAY on Dec 2. Offset 1823 equals the current S1 outbox byte size (end of file). No instant alert ever (`instant_offset: 0`).
- **S1 watch files unchanged.** `IntelX/data/watches/outbox.jsonl` still 2 lines, 1,823 bytes, mtime 2026-11-23 22:03 — the same two digest-class envelopes run 2 recorded (harness adapters, score 4; RBI "Stop Switch", score 5 — both below the instant bar of 6). No `instant_outbox.jsonl` on S1.
- **S1 IntelX `state.json` is GONE.** Run 4 recorded it at mtime 2026-11-24 18:46; it no longer exists under `IntelX/data/`. The S1 `IntelX/data/` tree now holds only `artifacts/` (Nov 20), `raw/` (Nov 24 06:30) and `watches/` (Nov 24 18:46).
- **S1 IntelX unit:** `IntelX.service` LoadState masked, ActiveState failed — same as run 4.
- **Gateway health is not the consumer.** Public `/friday/health` returns 200 `healthy` — but that is FRIDAY-Server (AWS), not the S1 FRIDAY that hosts the drainer. The S1 consumer stays down.
- **Both Oracle servers ONLINE** (`get_system_info`, this run). S2 shared checkout sits on main (`0d3e7a4e4`) — read-only probes only, nothing switched.

## Kill switch — OFF, verified, untouched

- `FRIDAY_PROACTIVE_INTELX_WATCH=on` at `/opt/friday_universe/FRIDAY/.env:77` on Server 1 (same line runs 2/3/4/5 recorded). Watch on = kill switch off.
- No flag, config, service, or file was changed by this run.

## Gates (live leg cannot run until these clear)

- **G1 — bridge run_shell clearance: STANDS.** Coordinator correction 7197725825 (WATCH172 ruling withdrawn) — the grant stands; this run's read-only probes ran under it. No write or restart was attempted.
- **G2 — S1 handoff gap (carried from run 2).** Coordinator decision owed (INT-019 edge). Unchanged.
- **G3 — S2 producer down + watch data gone (carried from run 4).** Unit now masked; no IntelX process, no outbox, no state.json. Restart / rebuild / S2-move decision is the coordinator's (overlaps INT-019).
- **G4 — S1 consumer (FRIDAY) down since 2026-12-02 17:34 IST (carried from run 4, re-dated).** Graceful shutdown, never restarted. Restart decision is the coordinator's.

## States

- Implemented: N/A (verification task; no code change — the gaps are operational, not code defects)
- Tested: NO (wait state filed; no alert exists to trace)
- Merged: NO (this PR)
- Deployed: N/A
- Production-verified: NO — no real instant alert has ever fired, and both ends of the lane are still down

## Files

- This evidence doc: `docs/collaboration/TASK-P22-651-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-P22-651 AVAILABLE / owner null on live board #96; claim flip rides the coordinator board PR — no board hunk in this PR, per the coordinator-only flip rule)
- Run-4 evidence: `docs/collaboration/TASK-INT-039-FAST-LANE-PROOF-RUN-4.md`
- Run-5 evidence: `docs/collaboration/TASK-INT-055-FAST-LANE-PROOF-RUN-5.md`
- Run-3 evidence: `docs/collaboration/TASK-INT-039-FAST-LANE-PROOF-RUN-3.md`
- Run-2 evidence: `docs/collaboration/TASK-INT-038-FAST-LANE-PROOF-RUN-2.md`

— Muse 15, 2026-12-04 ~17:13 IST
