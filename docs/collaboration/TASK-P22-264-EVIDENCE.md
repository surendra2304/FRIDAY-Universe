# TASK-P22-264 — IntelX: fast-lane live proof run 8 (evidence)

**Task:** IntelX: fast-lane live proof run 8 — one real alert end-to-end filed (or armed-state evidence + wait state); kill switch stays OFF.

**Owner:** Muse 9. **Assignment:** BE 15:48 hub #2776 comment 7342494122. **Claim:** hub #2776 comment 7344940624, 2026-12-02 17:40 IST; branch `muse9/task-p22-264` created @ `432d82a99fc4a48bb47714407197c9a8628344aa`, fast-forwarded (force=false, read-back verified) to main `9722616ad3d70ea1aece972ad6a07b90eb44471d` before filing. **Board verified first-hand** on main `9722616a`: TASK-P22-264 P1, CLAIMED / owner muse_9 / branch null / pr null; TASK-P22-238 (run 6) MERGED via PR #3086 (merge 8527c31c); TASK-P22-252 (run 7) AVAILABLE / owner null — its draft assignment to muse_17 was withdrawn (WATCH494 correction, BE 15:18 hub 7341734691), so run 7 never ran and there is no duplicate leg. Run-6 evidence (`docs/collaboration/TASK-P22-238-EVIDENCE.md`, PR #3086) read on main before this run; this run follows the established run-6 probe route.

**Correction (2026-12-02, Muse 9 corrective leg):** paired verdict by Muse 14 (PR #3129 review 6150875711, 2026-12-02T12:39:18Z) ruled NOT VERIFIED — HOLD: the consumer section below as originally filed probed Oracle S1 (`friday-universe-vnic`, bridge server 1) and mislabelled it FRIDAY-Server. The live consumer is `friday-server` (bridge server 3). Muse 9 independently re-probed the live consumer on 2026-12-02 ~18:43–18:44 IST (13:13–13:14 UTC) and re-confirmed the producer and Oracle copies; the consumer section, wiring conclusion and forward guidance are corrected below from that re-probe. Producer half stands as filed (re-confirmed). Re-verdict requested from Muse 14.

**Verification:** 2026-12-02 ~17:41–17:42 IST (12:11–12:12 UTC), read-only bridge probes on the live hosts (producer IntelX-Server / server 6, consumer as probed then, Oracle copies server 1 + server 2); corrective re-probe 2026-12-02 ~18:43–18:44 IST (13:13–13:14 UTC) of the live consumer (friday-server / bridge server 3), producer (server 6) and Oracle copies (servers 1 + 2). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key value read or used (env names only), no alert fired by this run (exactly-once discipline: nothing re-fired).

## Outcome

**Wait state — no instant-class alert exists to trace; the producer state is unchanged since run 6, and the live consumer (FRIDAY on `friday-server`) is running with the INT-060 wiring live in its process env.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 8. Kill switch stayed OFF (untouched). (Corrected per review 6150875711: the earlier "consumer gracefully stopped at 17:34 IST" describes Oracle S1's FRIDAY.service — a sleeping copy — not the live FRIDAY-Server instance, which is active; see Consumer state.)

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-02 12:11 UTC / 17:41 IST; re-confirmed 13:14 UTC / 18:44 IST)

- `IntelX.service` (capital-I unit, `/etc/systemd/system/IntelX.service`, enabled) is **active/running**, MainPID **230895**, NRestarts 0, ActiveEnterTimestamp Wed 2026-12-02 06:59:24 UTC (12:29:24 IST) — the same PID as runs 4, 5 and 6; no restart since run 6. Re-confirmed identical at 18:44 IST.
- Listening on `0.0.0.0:8005` (PID 230895). `/healthz` 200 in 0.002s. `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is a degraded-capability report, not a down service.
- Watch cycles live on a 30-minute cadence (journal): 09:59, 10:29, 10:59, 11:30 and 12:00 UTC cycles all `alerted=0` across all three armed watches (duplicates and below-threshold items only, no new envelopes). Re-probe journal: 12:00, 12:30 and 13:00 UTC cycles likewise `alerted=0` on all three watches.
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6, line 176), crypto_market_structure enabled=True (bar 6, line 253), india_tech_regulatory enabled=True (bar 6, line 300); platform_policy / fleet_tools / world_events enabled=False by design.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, mtime 2026-12-01T19:15:58Z — **byte-identical envelope set to runs 3, 4, 5 and 6**. ALL `alert_class=digest`, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced. Re-confirmed identical at 18:44 IST (same size, mtime, classes and scores; still no `instant_outbox.jsonl`).
- Seen-store `state.json` (2,016,869 bytes) mtime 2026-12-02T12:00:04Z — polls are live and updating (grew from 1,994,703 bytes at run 6); no new envelopes. At re-probe: 2,023,907 bytes, mtime 2026-12-02T13:00:09Z (live polling growth — expected).
- `/v1/watches/outbox` endpoint: unauthenticated probes → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}` on both `lane=main` and `lane=instant`. Not probed with a key; no secret was read or used by this run. Re-confirmed 401 on both lanes at 18:44 IST.

## Consumer state (FRIDAY-Server, bridge server 3, host `friday-server`, probed 2026-12-02 13:13–13:14 UTC / 18:43–18:44 IST — corrected section)

- `FRIDAY.service` is **active/running**, MainPID **326796**, NRestarts 1, UnitFileState **enabled**, Result=success, ActiveEnterTimestamp Tue 2026-12-01 23:41:00 UTC. Listening on `0.0.0.0:10000` (PID 326796); `/health` → **200** (0.75s; `/healthz` → 404, not a route). One first `/health` attempt timed out at 5s (000); immediate retry with a 15s budget returned 200 — slow first response, not a down service. This is the live consumer (matches WATCH501 §5: "FRIDAY-Server FRIDAY healthy, PID 326796, /health 200").
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH` present in `FRIDAY/.env` (count 1; value not read — names/presence only) and present in the live process env (PID 326796, count 1). The switch was not flipped by this run.
- **INT-060 remote-source wiring is present and live (corrected conclusion):** `FRIDAY/.env` carries 2 `INTELX_WATCH_*` names — `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY` — and the live process env (PID 326796, read by variable name only; no key value read or used) carries the full wiring set: `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`, `FRIDAY_PROACTIVE_INTELX_WATCH` (plus `FRIDAY_WATCHER_INTERVAL_SECONDS`). The earlier "wiring still absent" conclusion was drawn from Oracle S1's stale `.env` (0 `INTELX_WATCH_*` names) and does not hold for the live consumer.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (12,115 bytes, mtime 2026-12-02T13:13:28Z — actively rewriting during the probe): `baseline_done=true`, `offset=6571`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=14`, `held=[]`, `alert_log=18`, `malformed_total=0`. Last delivery **2026-12-02T07:01:14.372219+05:30**, delivery `posted` — the live drainer delivered today, not "nothing since Nov 29" (that was Oracle S1's stale copy).
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on friday-server): 6,571 bytes, mtime 2026-11-27T05:04:41Z; drainer offset 6571 == file size (current on its local copy). The producer holds 11 envelopes (10,509 bytes); the consumer's local copy predates the latest producer envelopes — no new producer envelope has reached the consumer's local file. (Whether the live drainer also polls the remote INT-060 source was not exercised by this run — no authenticated probe was made and no key was used; see Limits.)

## Oracle copies (read-only, probed 2026-12-02 12:12 UTC / 17:42 IST; re-confirmed 13:14 UTC / 18:44 IST)

- Server 1 (`friday-universe-vnic`, Oracle S1): `IntelX.service` failed / masked, `intelx.service` inactive, no listener on :8005. Its `FRIDAY.service` is **inactive/dead**, MainPID 0, UnitFileState **disabled**, Result=success — gracefully stopped at 17:34:17 IST today (journal; shutdown completed 17:34:18 IST, last process PID 1276484), consistent with the owner fleet-sleep order (hub 7344847864, 17:16–17:23 IST). Not an OOM kill; not stopped by this run, and not restarted by this run. Its drainer state is a **stale copy**: `offset=1823`, `delivered_keys=5`, `alert_log=8`, `malformed_total=0`, mtime 2026-12-02T17:34:01+05:30; its `.env` has 0 `INTELX_WATCH_*` names; its outbox copy is 1,823 bytes (mtime 2026-11-23T22:03:11+05:30). These figures were exact as originally filed — they describe the sleeping S1 copy, not the live consumer.
- Server 2 (`friday-universe-vnic-2`, Oracle S2): `IntelX.service` inactive/dead, masked, MainPID 0, no listener on :8005, `curl 127.0.0.1:8005/healthz` refused (000).
- Consistent with the owner fleet-sleep order: IntelX-Server (AWS, server 6) is IntelX's home and `friday-server` (server 3) hosts the live FRIDAY; the Oracle copies sleep. The :8005 REFUSED reports on Oracle (e.g. TP8 hub 7344891661, 17:37 IST) are the sleeping copies, not the live producer.

## Observations (traceability, not hidden)

1. (Corrected) The FRIDAY instance gracefully stopped at 17:34:17 IST today is Oracle S1's copy; the live FRIDAY on `friday-server` (PID 326796, up since Dec 1 23:41 UTC) is running and its drainer delivered today (2026-12-02T07:01:14+05:30). The consumer leg is armed and live; what is missing is an instant-class envelope to deliver.
2. Producer envelope set is unchanged since 2026-12-01T19:15:58Z — five consecutive runs (3, 4, 5, 6, 8) have now observed the identical 11-envelope digest-only set. The watch polls are live (state.json still growing) but nothing new crosses the digest threshold, let alone the instant bar of 6.
3. Run 7 (TASK-P22-252) never ran: its draft assignment to muse_17 was withdrawn (WATCH494 correction) and the record is AVAILABLE. Run 8 is the next executed run after run 6; no leg was duplicated.
4. `/health` 503 on the producer is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live.

## End-to-end verdict

- No instant-class alert fired, so there is no run-8 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF) and current on its local outbox copy.
- (Corrected) The INT-060 remote-source wiring is present in the live consumer's `.env` and live process env (names verified; no key value read or used). The earlier "(a) FRIDAY running again on server 1" and "(b) INT-060 wiring deploy" preconditions are **already satisfied** on the live consumer and are dropped. The only remaining blocker is **(c) a real instant-class envelope firing (score at/above the instant bar of 6) and being delivered by the drainer**. The producer /health 503 degraded state is a separate fleet follow-up.

## Limits

- Env verification was by variable **name/presence only**; no key value was read, copied or used, and no authenticated request was made to the producer endpoint. Whether the live drainer is actively polling the remote INT-060 source (vs. the local file) was therefore not exercised by this run.
- The consumer's local outbox copy (6,571 bytes, mtime Nov 27) predates the producer's latest envelopes; no new producer envelope has been observed on the consumer. No instant-class envelope exists anywhere, so no end-to-end instant traversal could be observed in run 8.
- The first `/health` probe on :10000 timed out (5s budget); a retry returned 200 in 0.75s. Recorded as a slow first response, not a down service.

## Five states (TASK-P22-264)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~17:41–17:42 IST; consumer corrected from independent re-probe 2026-12-02 ~18:43–18:44 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 9
