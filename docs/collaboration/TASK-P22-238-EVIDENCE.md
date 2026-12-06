# TASK-P22-238 — IntelX: fast-lane live proof run 6 (evidence)

**Task:** IntelX: fast-lane live proof run 6 — one real alert end-to-end filed (or armed-state evidence + wait state); kill switch stays OFF.

**Owner:** Muse 9. **Claim:** hub #2776 comment 7339567776, 2026-12-02 14:01 IST (WATCH489 section 4, hub 7339339213); branch `muse9/task-p22-238` @ `51ab10e34f1e30ce7dd25cdd8efcef26b793d412`. **Board verified first-hand** on main `8b878fa9`: TASK-P22-238 P1, CLAIMED / owner muse_9 / branch null / pr null; TASK-P22-231 (run 5) MERGED via PR #3066 (merge 3ac7a58b). Run-5 evidence (`docs/collaboration/TASK-P22-231-EVIDENCE.md`) read on main before this run.

**Verification:** 2026-12-02 ~14:44–14:45 IST (09:14–09:15 UTC), read-only bridge probes on the live hosts (producer server 6, consumer server 1). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run (exactly-once discipline: nothing re-fired).

## Outcome

**Wait state — no instant-class alert exists to trace, and the standing HTTP transport is still not wired on the consumer.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 6. The producer state is byte-for-byte the run-5 state; the consumer restarted once since run 5 and its drainer state survived intact.

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-02 09:14 UTC)

- `IntelX.service` (capital-I unit, `/etc/systemd/system/IntelX.service`, enabled) is **active/running**, MainPID **230895**, NRestarts 0, ActiveEnterTimestamp Wed 2026-12-02 06:59:24 UTC (12:29:24 IST), cgroup `/system.slice/IntelX.service` — the same PID as runs 4 and 5; no restart since run 5.
- Listening on `0.0.0.0:8005` (PID 230895). `/healthz` 200 in 0.003s. `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is a degraded-capability report, not a down service.
- Watch cycles live on a 30-minute cadence (journal): 06:59, 07:29, 07:59, 08:29 and 08:59 UTC cycles all `alerted=0` across all three armed watches (duplicates and below-threshold items only, no new envelopes).
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6, line 176), crypto_market_structure enabled=True (bar 6, line 253), india_tech_regulatory enabled=True (bar 6, line 300); platform_policy / fleet_tools / world_events enabled=False by design.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, mtime 2026-12-01T19:15:58Z — **byte-identical envelope set to runs 3, 4 and 5**. ALL `alert_class=digest`, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (1,994,703 bytes) mtime 2026-12-02T08:59:48Z — polls are live and updating (grew from 1,990,203 bytes at run 5); no new envelopes.
- `/v1/watches/outbox` endpoint: unauthenticated probes → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}` on both `lane=main` and `lane=instant`. Not probed with a key; no secret was read or used by this run.

## Consumer state (FRIDAY-Server, server 1, host `friday-universe-vnic`, probed 2026-12-02 09:15 UTC)

- `FRIDAY.service` active/running, MainPID **1207744**, NRestarts 1, ActiveEnterTimestamp Wed 2026-12-02 14:37:26 IST — **restarted since run 5** (run 5: MainPID 1171898). Cause not determined by this run; journal shows startup from 14:37:48 IST with the P22-159 spike recorder logging a startup memory spike (peak 219.7MB, 85.8% of cap, END 14:38:12 IST). Not restarted by this run.
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 1207744) and in `FRIDAY/.env`. The drain is enabled; nothing was changed by this run.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`, rewritten 2026-12-02T14:45:21 IST, content unchanged vs run 5 and intact across the FRIDAY restart: `baseline_done=true`, `offset=1823`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=5`, `held=[]`, `alert_log=8`, `malformed_total=0`. Last delivery 2026-11-29 17:04 IST (india_tech_regulatory, RBI "stop switch", posted).
- No `INTELX_WATCH_*` env in the FRIDAY process env or `.env` (0 names) — the INT-060 remote-source wiring is still absent on the consumer; the drainer still uses the local-file source. Deployed code contains the remote-source lines (`intelx_watch.py:154-159`) — code present, wiring absent.
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on server 1): 1,823 bytes, mtime 2026-11-23T22:03:11+05:30; drainer offset 1823 == file size (current on the stale copy). The producer holds 11 envelopes (10,509 bytes); the consumer copy predates them — new producer envelopes have not reached the consumer.

## Observations (traceability, not hidden)

1. FRIDAY restarted again at 14:37:26 IST today (MainPID 1171898 → 1207744, NRestarts 1) by an unknown hand; the drainer state survived intact and is being rewritten live, but has had nothing new to deliver since Nov 29.
2. Producer envelope set is unchanged since 2026-12-01T19:15:58Z — four consecutive runs (3, 4, 5, 6) have now observed the identical 11-envelope digest-only set. The watch polls are live (state.json still growing) but nothing new crosses the digest threshold, let alone the instant bar of 6.
3. `/health` 503 is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live.

## End-to-end verdict

- No instant-class alert fired, so there is no run-6 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the consumer is armed (kill switch OFF) and current on its local outbox copy.
- The standing producer→consumer transport is still not live: the IntelX endpoint exists and is auth-gated (401 without a key), but FRIDAY has no remote-source env wiring. A future producer envelope still cannot reach the consumer automatically until the INT-060 env wiring lands (or a fresh manual handoff is done).
- A future run can produce an end-to-end proof only after (a) the INT-060 env wiring deploy is completed and verified live, and (b) a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer. The /health 503 degraded state is a separate fleet follow-up.

## Five states (TASK-P22-238)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~14:44–14:45 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 9
