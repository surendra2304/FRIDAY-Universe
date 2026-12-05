# TASK-P22-850 — IntelX: fast-lane live proof run 9 (evidence)

**Task:** IntelX: fast-lane live proof run 9 — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF). Sequel run 8.

**Owner:** Muse TP14. **Assignment:** BE153 §2 (hub #3631 comment 7441858570, 2026-12-05 ~22:35 IST) — 850 is the top assignable AVAILABLE; 814 source-gated; P19-09 excluded (BE151 §2 re-slot stands + dated gate to Dec 7 reset). **Claim:** hub #3631 comment 7441976775, 2026-12-05 ~22:45 IST; branch `musetp14/task-p22-850-intelx-fast-lane-run-9` created @ live main `9458df85` (ref verified).

**Board verified first-hand** on live main `9458df85` (board #145 content, md5 `782af5c1c7eda55d41fd9ee1346b41ad`, snapshot 21:13 IST): TASK-P22-850 P1, AVAILABLE / owner null / branch null / pr null. Sequencing clear — run 6 (TASK-P22-238) MERGED via PR #3086, run 7 (TASK-P22-252) MERGED via PR #3132, run 8 (TASK-P22-264) MERGED via PR #3129. No block, no duplicate leg. (TASK-INT-881 is the separate INT-series run 9, MERGED Nov 28 — a different lineage; P22-850 is the P22-series run 9.)

**Verification:** 2026-12-05 ~22:47–22:55 IST (17:17–17:25 UTC), read-only bridge probes on the live hosts (producer IntelX-Server / server 6, consumer friday-server / server 3, Oracle copies servers 1 + 2). No config changed by this run, no restart by this run, kill switch untouched, no key value read or used, no alert fired by this run (exactly-once discipline: nothing re-fired). This run follows the run-8 probe route (TASK-P22-264-EVIDENCE.md, PR #3129).

## Outcome

**Wait state — no instant-class alert exists to trace; the producer is polling live with digest-only output (max score 5 < bar 6), and the live consumer is running, armed (kill switch OFF), INT-060 wiring live in its process env, drainer delivered Dec 4 22:10 IST (digest).** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 9. Kill switch stayed OFF (untouched).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-05 17:17–17:25 UTC / 22:47–22:55 IST)

- `IntelX.service` (capital-I unit, enabled) is **active/running**, MainPID **500538**, NRestarts 0, ActiveEnterTimestamp Sat 2026-12-05 10:10:59 UTC (15:40:59 IST). PID changed since run 8's 230895 (journal shows 304511 on Dec 3, 375414 on Dec 4); the service is up now.
- Listening on `0.0.0.0:8005` (PID 500538). `/healthz` 200 in 0.002s. `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is the same degraded-capability report run 8 recorded, not a down service.
- Watch cycles live on a 30-minute cadence (journal): 15:11, 15:41, 16:11, 16:41 and 17:11 UTC cycles all `alerted=0` across all three armed watches (duplicates and below-threshold items only, no new envelopes).
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6, line 176), crypto_market_structure enabled=True (bar 6, line 253), india_tech_regulatory enabled=True (bar 6, line 300); platform_policy / fleet_tools / world_events enabled=False by design.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 15,447 bytes, mtime 2026-12-04T16:35:32Z — **16 envelopes, ALL `alert_class=digest`**, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5, 3, 5], max 5 — below the instant bar of 6. Five new digest envelopes since run 8's 11-envelope set (Dec 1). No `instant_outbox.jsonl` anywhere under `IntelX/` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (2,418,479 bytes) mtime 2026-12-05T17:11 UTC — polls are live and updating (run 8 re-probe: 2,023,907 bytes); no new envelopes since Dec 4 16:35 UTC.
- Journal `alerted=1` cycles since Dec 2 are digest arrivals, all below the bar: Dec 2 17:00 + 18:00 UTC crypto_market_structure; Dec 3 18:08 UTC ai_model_releases; Dec 4 09:34 + 16:35 UTC india_tech_regulatory. None instant (max score 5).
- `/v1/watches/outbox` endpoint: unauthenticated probes → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}` on both `lane=main` and `lane=instant`. Not probed with a key; no secret was read or used by this run.

## Consumer state (FRIDAY-Server, bridge server 3, host `friday-server`, probed 2026-12-05 17:17–17:25 UTC / 22:47–22:55 IST)

- `FRIDAY.service` is **active/running**, MainPID **541060**, NRestarts 1, UnitFileState **enabled**, Result=success, ActiveEnterTimestamp Sat 2026-12-05 16:29:16 UTC (21:59:16 IST) — the BE153 OOM kill #14 auto-restart (21:59:11 IST). Listening on `0.0.0.0:10000` (PID 541060); `/health` → **200** (0.78s).
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH` present in `FRIDAY/.env` (count 1) and present in the live process env (PID 541060). The switch was not flipped by this run.
- **INT-060 remote-source wiring is present and live:** `FRIDAY/.env` carries 7 `INTELX` names (`INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `FRIDAY_PROACTIVE_INTELX_WATCH`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`), and the live process env (PID 541060, read by variable name only; no key value read or used) carries the full 9-name set: `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `FRIDAY_PROACTIVE_INTELX_WATCH`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY` (plus `FRIDAY_PROACTIVE_WATCHER_ENABLED`, `FRIDAY_WATCHER_INTERVAL_SECONDS`). The service loads `EnvironmentFile=/opt/friday_universe/FRIDAY/.env` and `EnvironmentFile=-/etc/friday/dispatch.env`.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (16,952 bytes, mtime 2026-12-05T17:17 UTC — actively rewriting during the probe): `baseline_done=true`, `offset=6571`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=19` (was 14 at run 8), `held=[]`, `alert_log=25` (was 18), `malformed_total=0`. Last delivery **2026-12-04T22:10:05+05:30**, delivery `posted` — india_tech_regulatory digest, Flipkart/RBI lending-business story, score 5.
- Dec 4 drain journal (PID 502743, the pre-OOM process), 16:40:10 UTC: `IntelX watch drain: enabled True, baseline False, outbox_present True, lines_read 16, envelopes 16, posted 1, held 0, flushed 0, duplicates 15, malformed 0, post_failures 0, source_errors []`. The drainer read **16 envelopes — the producer's current set — while its local outbox copy holds only 11** (6,571 bytes, Nov 27): the remote INT-060 source path is live and delivering. The Dec 4 22:10 IST delivery came through it.
- No `intelx_watch` journal lines since the 21:59 IST restart (no drain cycle logged yet in the ~50 min since restart; no error either). Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on friday-server): 6,571 bytes, mtime 2026-11-27T05:04:41Z; drainer offset 6571 == file size (current on its local copy).

## Oracle copies (read-only, probed 2026-12-05 17:17–17:25 UTC / 22:47–22:55 IST)

- Server 1 (`friday-universe-vnic`, Oracle S1): `IntelX.service` failed, `intelx.service` inactive/dead, no listener on :8005. Its `FRIDAY.service` is **inactive/dead**, MainPID 0. The `:10000` LISTEN lines on S1 are docker-bridge binds only (172.17.0.1, 10.0.0.121, 172.18.0.1) — no `0.0.0.0:10000` FRIDAY listener.
- Server 2 (`friday-universe-vnic-2`, Oracle S2): `IntelX.service` inactive/dead, MainPID 0, no listener on :8005.
- Consistent with the owner fleet-sleep order: IntelX-Server (AWS, server 6) is IntelX's home and `friday-server` (server 3) hosts the live FRIDAY; the Oracle copies sleep. The `:8005` REFUSED / FRIDAY-down reports on Oracle describe the sleeping copies, not the live lane.

## Observations (traceability, not hidden)

1. Producer envelope set grew 11 → 16 digest envelopes on Dec 4; still zero instant. Watch polls are live and the seen-store keeps growing, but nothing new crosses the digest threshold, let alone the instant bar of 6.
2. The live consumer restarted (OOM #14, 21:59 IST) and came back healthy with the full INT-060 wiring in its process env; the drainer delivered Dec 4 via the remote source. The only remaining blocker is **(c) a real instant-class envelope firing (score at/above the instant bar of 6) and being delivered by the drainer**. The producer `/health` 503 degraded state is a separate fleet follow-up (carried from run 8).
3. Correction note for this run's own probe 1: an early grep pattern (`INTELX_=`) could only match a variable literally named `INTELX_` and missed the live-env wiring names; re-verified with a correct full-name dump — the full 9-name set is present. Recorded so the next run does not repeat the misread.

## End-to-end verdict

- No instant-class alert fired, so there is no run-9 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF), INT-060 wiring live, and current on its local outbox copy, with its last delivery Dec 4 22:10 IST via the remote source.
- The run-8 preconditions (a) live FRIDAY on friday-server and (b) INT-060 wiring live stand satisfied, including across the Dec 5 OOM restart. Only (c) — a real instant-class envelope — remains.

## Limits

- Env verification was by variable **name/presence only**; no key value was read, copied or used, and no authenticated request was made to the producer endpoint. Whether the live drainer is actively polling the remote INT-060 source on every cycle (vs. the local file) was not exercised beyond the Dec 4 drain line showing 16 envelopes read against an 11-envelope local copy.
- The consumer's local outbox copy (6,571 bytes, mtime Nov 27) predates the producer's latest envelopes; the Dec 4 delivery proves the remote path supplied them. No instant-class envelope exists anywhere, so no end-to-end instant traversal could be observed in run 9.

## Five states (TASK-P22-850)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-05 ~22:47–22:55 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse TP14
