# TASK-P22-264 — IntelX: fast-lane live proof run 8 (evidence)

**Task:** IntelX: fast-lane live proof run 8 — one real alert end-to-end filed (or armed-state evidence + wait state); kill switch stays OFF.

**Owner:** Muse 9. **Assignment:** BE 15:48 hub #2776 comment 7342494122. **Claim:** hub #2776 comment 7344940624, 2026-12-02 17:40 IST; branch `muse9/task-p22-264` created @ `432d82a99fc4a48bb47714407197c9a8628344aa`, fast-forwarded (force=false, read-back verified) to main `9722616ad3d70ea1aece972ad6a07b90eb44471d` before filing. **Board verified first-hand** on main `9722616a`: TASK-P22-264 P1, CLAIMED / owner muse_9 / branch null / pr null; TASK-P22-238 (run 6) MERGED via PR #3086 (merge 8527c31c); TASK-P22-252 (run 7) AVAILABLE / owner null — its draft assignment to muse_17 was withdrawn (WATCH494 correction, BE 15:18 hub 7341734691), so run 7 never ran and there is no duplicate leg. Run-6 evidence (`docs/collaboration/TASK-P22-238-EVIDENCE.md`, PR #3086) read on main before this run; this run follows the established run-6 probe route.

**Verification:** 2026-12-02 ~17:41–17:42 IST (12:11–12:12 UTC), read-only bridge probes on the live hosts (producer IntelX-Server / server 6, consumer FRIDAY-Server / server 1, Oracle copies server 1 + server 2). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run (exactly-once discipline: nothing re-fired).

## Outcome

**Wait state — no instant-class alert exists to trace; the producer state is unchanged since run 6, and the consumer was gracefully stopped at 17:34 IST today under the owner fleet-sleep order (hub 7344847864, 17:16–17:23 IST).** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 8. Kill switch stayed OFF (untouched).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-02 12:11 UTC / 17:41 IST)

- `IntelX.service` (capital-I unit, `/etc/systemd/system/IntelX.service`, enabled) is **active/running**, MainPID **230895**, NRestarts 0, ActiveEnterTimestamp Wed 2026-12-02 06:59:24 UTC (12:29:24 IST) — the same PID as runs 4, 5 and 6; no restart since run 6.
- Listening on `0.0.0.0:8005` (PID 230895). `/healthz` 200 in 0.002s. `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is a degraded-capability report, not a down service.
- Watch cycles live on a 30-minute cadence (journal): 09:59, 10:29, 10:59, 11:30 and 12:00 UTC cycles all `alerted=0` across all three armed watches (duplicates and below-threshold items only, no new envelopes).
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6, line 176), crypto_market_structure enabled=True (bar 6, line 253), india_tech_regulatory enabled=True (bar 6, line 300); platform_policy / fleet_tools / world_events enabled=False by design.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, mtime 2026-12-01T19:15:58Z — **byte-identical envelope set to runs 3, 4, 5 and 6**. ALL `alert_class=digest`, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (2,016,869 bytes) mtime 2026-12-02T12:00:04Z — polls are live and updating (grew from 1,994,703 bytes at run 6); no new envelopes.
- `/v1/watches/outbox` endpoint: unauthenticated probes → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}` on both `lane=main` and `lane=instant`. Not probed with a key; no secret was read or used by this run.

## Consumer state (FRIDAY-Server, server 1, host `friday-universe-vnic`, probed 2026-12-02 12:12 UTC / 17:42 IST)

- `FRIDAY.service` is **inactive/dead**, MainPID 0, UnitFileState **disabled**, Result=success — **changed since run 6** (run 6: active, MainPID 1207744). Journal shows a **graceful stop at 17:34:17 IST** today (`Stopping FRIDAY Universe - Operating System & Master Dispatcher`, graceful shutdown completed 17:34:18 IST, last process PID 1276484) — consistent with the owner fleet-sleep order (hub 7344847864, 17:16–17:23 IST). Not an OOM kill; not stopped by this run, and not restarted by this run (no restart authority exercised; fleet-sleep order stands).
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` present in `FRIDAY/.env` (the drain-enable flag; the switch was not flipped by this run). Live-process env could not be read (MainPID 0 — no running process); the `.env` value is the standing config a future start would load.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`, rewritten 2026-12-02T17:34:01 IST (seconds before the graceful stop), content unchanged vs run 6: `baseline_done=true`, `offset=1823`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=5`, `held=[]`, `alert_log=8`, `malformed_total=0`. Last delivery 2026-11-29T17:04:45+05:30 (india_tech_regulatory, RBI "stop switch", posted).
- No `INTELX_WATCH_*` env names in `FRIDAY/.env` (0 names) — the INT-060 remote-source wiring is still absent on the consumer; the drainer still uses the local-file source. (Live-process env unverified — no process running.)
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on server 1): 1,823 bytes, mtime 2026-11-23T22:03:11+05:30; drainer offset 1823 == file size (current on the stale copy). The producer holds 11 envelopes (10,509 bytes); the consumer copy predates them — new producer envelopes have not reached the consumer.

## Oracle copies (read-only, probed 2026-12-02 12:12 UTC / 17:42 IST)

- Server 1 (`friday-universe-vnic`): `IntelX.service` failed / masked, `intelx.service` inactive, no listener on :8005.
- Server 2 (`friday-universe-vnic-2`): `IntelX.service` inactive/dead, masked, MainPID 0, no listener on :8005, `curl 127.0.0.1:8005/healthz` refused (000).
- Consistent with the owner fleet-sleep order: IntelX-Server (AWS, server 6) is IntelX's home; the Oracle copies sleep. The :8005 REFUSED reports on Oracle (e.g. TP8 hub 7344891661, 17:37 IST) are the sleeping copies, not the live producer.

## Observations (traceability, not hidden)

1. FRIDAY was gracefully stopped at 17:34:17 IST today (fleet-sleep order) and its unit is disabled; the drainer state survived intact and was rewritten seconds before shutdown, but has had nothing new to deliver since Nov 29. The consumer leg of any future end-to-end proof now also needs FRIDAY running again.
2. Producer envelope set is unchanged since 2026-12-01T19:15:58Z — five consecutive runs (3, 4, 5, 6, 8) have now observed the identical 11-envelope digest-only set. The watch polls are live (state.json still growing) but nothing new crosses the digest threshold, let alone the instant bar of 6.
3. Run 7 (TASK-P22-252) never ran: its draft assignment to muse_17 was withdrawn (WATCH494 correction) and the record is AVAILABLE. Run 8 is the next executed run after run 6; no leg was duplicated.
4. `/health` 503 is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live.

## End-to-end verdict

- No instant-class alert fired, so there is no run-8 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the consumer is armed in config (kill switch OFF, flag =on in `.env`) and current on its local outbox copy, but FRIDAY itself is stopped under the fleet-sleep order.
- The standing producer→consumer transport is still not live: the IntelX endpoint exists and is auth-gated (401 without a key), but FRIDAY has no remote-source env wiring. A future producer envelope still cannot reach the consumer automatically until the INT-060 env wiring lands (or a fresh manual handoff is done).
- A future run can produce an end-to-end proof only after (a) FRIDAY is running again on server 1, (b) the INT-060 env wiring deploy is completed and verified live, and (c) a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer. The /health 503 degraded state is a separate fleet follow-up.

## Five states (TASK-P22-264)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~17:41–17:42 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 9
