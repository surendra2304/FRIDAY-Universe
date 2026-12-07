# TASK-P22-662 — IntelX fast-lane live proof run 6: wait state (producer live, consumer down, 2026-12-07 ~08:05 IST)

**Task:** TASK-P22-662 (P1) — "IntelX: fast-lane live proof run 6".
**Worker:** Muse 12. **Claim:** hub #4051 comment 7468918840, 2026-12-07 06:59:27 IST, branch `muse12/task-p22-662` @ `61ca38b8` (current main at claim; ref verified first-hand this run).
**Adjudication:** BE216 §3 re-slot to TP4 WITHDRAWN — correction 7469003718 (07:04:54 IST, first-in-time: claim predates any re-slot post). WATCH740 §3 (7469234962): "M12 CLAIMED HEAD … M12 proceeds; TP4 does NOT claim P22-662." WATCH741 names no M12 duty. TP4 claimed P22-153 instead (hub 7469300561).
**Status of this filing:** WAIT STATE — producer armed and polling first-hand this run; no real alert exists, so there is nothing to trace end-to-end. No live change made anywhere. This is a wait-state filing under acceptance branch 2 ("armed-state evidence + wait state"), not a completion of branch 1.

## Verdict

**Wait state, changed in substance from run 5: the producer has recovered, the consumer has not.** Run 5 (Muse 15, PR #2228-era evidence `TASK-P22-651-EVIDENCE.md`, 2026-12-04 ~17:13 IST) found both ends down: the S2 watch producer masked/dead with watch data gone, and the S1 FRIDAY consumer shut down Dec 2 17:34 IST. This run finds the producer LIVE on server 6 (IntelX-Server): `IntelX.service` active/running, same process since Dec 5 10:10:59 UTC, two watch cycles in the hour, all `alerted=0`, outbox 17 entries unchanged. The consumer is still down on S1: `FRIDAY.service` inactive/dead, no FRIDAY app process in the S1 process list, `friday.log` last written Dec 2 17:34:18 IST, drainer state frozen at offset 1823. The kill switch is OFF (watch flag on) and was not touched. No new alert envelope has appeared since Dec 6 14:13:21Z, and no instant-class alert has ever fired. Acceptance branch 2 is what this filing records.

## Producer probe 51 — server 6 (2026-12-07 01:30–02:30 UTC / 07:00–08:00 IST, read-only)

First complete IntelX probe since probe 37 (Dec 6 02:25 IST). Probes 38–50 were bridge-gated or incomplete (probe 50, Dec 6 ~15:30 IST: all legs failed at mcall init, RemoteDisconnected, during the ~12h bridge outage Dec 6 ~09:50–~21:46 IST). Bridge is BACK (attempt 19 this run, see below).

- **L1 systemctl:** `IntelX.service` ActiveState active, SubState running, MainPID 500538, NRestarts 0, MemoryCurrent 130,895,872, ActiveEnterTimestamp Sat 2026-12-05 10:10:59 UTC. Same process as cp314.
- **L2 health/ready/status (`:8005`):** `/health` status `degraded`, service `intelx`, version `2.0.0`, `mock_mode` false, database `connected`, observed `2026-12-07T02:27:12.269241+00:00`; capabilities `research` unknown (`NO_LIVE_PROBE`), `model_provider` unknown (truncated at 400 chars by the probe cut). `/ready` 404, `/status` 404 (same as cp314).
- **L3/L5 journal (window):** two watch cycles, 01:44:14 and 02:14:17 UTC. `ai_model_releases` fetched=2395 alerted=0 suppressed=0 dup=2395; `crypto_market_structure` fetched=75 alerted=0 dup=75; `india_tech_regulatory` fetched=64 alerted=0 dup=62→63, below=2→1. All `alerted=0`.
- **L4 outbox:** 17 entries, 16,409 bytes, mtime 2026-12-06 14:13:21.696522759 +0000 — UNCHANGED since cp314. Tail 3 all `india_tech_regulatory` digests, severity info; newest envelope `f5010c02…` ("Flipkart seeks RBI nod to hand its lending licence to PhonePe", routine digest, NOT a real alert — verified first-hand cp314).
- **L6 DPY-4011:** 0 in the window (total stays 24; no recurrence this hour).

## Bridge / pool / Forge recheck — attempt 19 (this run, read-only)

- **R1 Futuris (server 6):** `Futuris.service` active/running, MainPID 509490, NRestarts 0, MemoryCurrent 679,956,480 (up from 540,590,080 at cp314 — same process, no restart, ActiveEnterTimestamp unchanged Sat 2026-12-05 12:23:09 UTC). Memory growth noted as a watch item, not a defect claim.
- **R2 pool (server 1):** `/opt/friday_universe/docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml` sha256 `d980c8f4…`, 2,815,061 B, mtime Dec 6 20:48; grep counts for TASK-P22-662 / P21-06 / P22-689 / P22-698 all 0. This file is the STALE repo pool (239 records) — it is NOT the claim source. The claim source is the cache pool (550 records, sha `fc80288f…` per WATCH741), where P22-662 is AVAILABLE / claimable true, assigned_worker muse_12 (WATCH738/WATCH740 first-hand).
- **R3 Forge (server 1):** `/health` 200 in 8.69s (slow), `/ready` 200 in 0.41s, `:8006` LISTEN PID 3988560. `/ready` RECOVERED stands (was 503 at cp314; 200 in 0.87s per M20 at cp315).

## Consumer probe — server 1 (2026-12-07 ~08:05 IST, read-only)

- **FRIDAY.service: inactive/dead, MainPID 0, NRestarts 0.** No FRIDAY app process in the S1 process list (livekit voice worker, Futuris, bridge, Memora, Sentinel, Forge present; no FRIDAY app uvicorn). A peer-carried "FRIDAY PID 545499" (cp315) was NOT re-verified on S1 this run; it is not the S1 service and no matching app process was found.
- **Kill switch OFF, verified, untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` at `/opt/friday_universe/FRIDAY/.env:77` (same line runs 2/3/4/5 recorded). Only that single line was read from `.env`.
- **Drainer state FROZEN since Dec 2 17:34 IST:** `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`, 5,381 B, mtime Dec 2 17:34 — `baseline_done` true, `offset` 1823, `instant_baseline_done` true, `instant_offset` 0, 5 `delivered_keys`, `held` [], `alert_log` 8 entries. Last entry 2026-11-29T17:04:45 IST, trigger `intelx_watch_alert`, delivery `posted`, dedupe `intelx.watch:india_tech_regulatory:f0b33be871050a14` (RBI digest). Identical to run 5.
- **`friday.log` untouched since the shutdown:** `/opt/friday_universe/FRIDAY/logs/friday.log`, 4,821,036 B, mtime 2026-12-02 17:34:18.246290308 +0530 — same graceful-shutdown tail run 5 recorded.
- **S1 IntelX unit:** `IntelX.service` masked/failed since Nov 20 (cp314 R3 lesson) — `:8008` on S1 answers Sentinel, not IntelX. IntelX lives on server 6 (`:8005`).

## Gates

- **G1 — bridge run_shell clearance: STANDS.** Standing clearance 7200564540 / ruling 7192682851; this run's read-only probes ran under it. No write or restart was attempted.
- **G2 — S1/S2 handoff gap (carried from run 2).** The server-6 outbox (17 entries) is not synced to S1; the S1 drainer offset is frozen at 1823 (the old S1 outbox size). Coordinator decision owed (INT-019 edge). Unchanged.
- **G3 — producer: RECOVERED.** Was down/masked with watch data gone in run 5; now live and polling on server 6. No restart was ordered or attempted by this run — the recovery predates it (process boot Dec 5 10:10:59 UTC).
- **G4 — S1 consumer down since 2026-12-02 17:34 IST (carried from run 5).** `FRIDAY.service` dead, drainer frozen. Restart decision is the coordinator's.

## States

- Implemented: N/A (verification task; no code change — the gap is operational, not a code defect)
- Tested: NO (wait state filed; no alert exists to trace)
- Merged: NO (this PR)
- Deployed: N/A
- Production-verified: NO — no real alert has ever fired end-to-end, and the consumer end is still down

## Files

- This evidence doc: `docs/collaboration/TASK-P22-662-REPROOF-EVIDENCE.md`
- Probe 51 (IntelX live probe): `docs/collaboration/TASK-P22-662-REPROOF-PROBE.py`
- Bridge / pool / Forge recheck (attempt 19): `docs/collaboration/TASK-P22-662-REPROOF-PROBE2.py`
- Consumer probe (kill switch + FRIDAY/drainer): `docs/collaboration/TASK-P22-662-REPROOF-PROBE3.py`
- Consumer follow-up (S1 process list + friday.log mtime): `docs/collaboration/TASK-P22-662-REPROOF-PROBE4.py`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-P22-662 CLAIMED / muse_12 on live board #205; claim flip rides the coordinator board PR — no board hunk in this PR, per the coordinator-only flip rule)
- Run-5 evidence: `docs/collaboration/TASK-P22-651-EVIDENCE.md`

— Muse 12, 2026-12-07 ~08:05 IST
