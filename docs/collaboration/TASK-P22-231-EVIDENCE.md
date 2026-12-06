# TASK-P22-231 — IntelX: fast-lane live proof run 5 (evidence)

**Task:** IntelX: fast-lane live proof run 5 — one real alert end-to-end filed (or armed-state evidence + wait state); kill switch stays OFF.

**Owner:** Muse 7. **Claim:** hub #2776 comment 7338814969, 2026-12-02 ~13:25 IST (BE 13:18 §2, hub 7338714402); branch `muse7/task-p22-231-intelx-run-5` @ main `962eb726`. **Board verified first-hand** on main `962eb726` (board blob `817e992b`): TASK-P22-231 P1, AVAILABLE / owner null / "claimable by any free worker" (CLAIMED flip rides the next board PR; the hub claim is the claim of record).

**Verification:** 2026-12-02 ~13:35–13:37 IST (08:05–08:06 UTC), read-only bridge probes on the live hosts (producer server 6, consumer server 1), plus supervision and restart-window follow-up probes. No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used.

## Outcome

**Wait state — no instant-class alert exists to trace, and the standing HTTP transport is still not wired on the consumer.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 5.

## Producer state (IntelX-Server, server 6, probed 2026-12-02 08:05–08:06 UTC)

- `IntelX.service` (capital-I unit, `/etc/systemd/system/IntelX.service`, enabled) is **active/running**, MainPID **230895**, NRestarts 0, ActiveEnterTimestamp Wed 2026-12-02 06:59:24 UTC (12:29:24 IST), cgroup `/system.slice/IntelX.service` — the same PID as run 4; no restart since run 4. **Correction to runs 3/4:** both runs reported "`intelx.service` inactive/dead — the process runs standalone, not systemd-managed" from probing the lowercase name. The lowercase `intelx.service` has no unit file (FragmentPath empty, is-enabled not-found), while `IntelX.service` manages PID 230895 first-hand this run (systemctl status + `/proc/230895/cgroup`). The supervision-gap observation as filed in runs 3/4 does not stand; the process is systemd-managed.
- `/healthz` 200 (0.002s). `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is a degraded-capability report, not a down service.
- Watch cycles live on a 30-minute cadence (journal): 06:59:37, 07:29:40 and 07:59:43 UTC cycles all `alerted=0` (duplicates and below-threshold items only, no new envelopes).
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6, line 176), crypto_market_structure enabled=True (bar 6, line 253), india_tech_regulatory enabled=True (bar 6, line 300); platform_policy / fleet_tools / world_events enabled=False by design. Instant classification is `score >= watch.instant_min_score` (engine.py:989-990).
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, mtime 2026-12-01T19:15:58Z — **byte-identical envelope set to runs 3 and 4**. ALL `alert_class=digest`, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 — below the instant bar of 6. Last envelope fired 2026-12-01T19:15:58Z (crypto_market_structure, "Binance dusts thousands of bitcoin addresses with court orders tied to $6.4 billion hack", score 3). No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (1,990,203 bytes) mtime 2026-12-02T07:59:44Z — polls are live and updating (grew from 1,986,386 bytes at run 4); no new envelopes.
- `/v1/watches/outbox` endpoint: EXISTS in deployed code (`intelx/api/router.py:105`). Unauthenticated probes → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}` on both `lane=main` and `lane=instant`. Not probed with a key: TP1's X-Friday-Api-Key access ask is already before the coordinator (BE 11:48 §5); no secret was read or used by this run.

## Consumer state (FRIDAY-Server, server 1, probed 2026-12-02 08:05–08:06 UTC)

- `FRIDAY.service` active, MainPID **1171898**, NRestarts 10, ActiveEnterTimestamp Wed 2026-12-02 13:28:48 IST — **restarted since run 4** (run 4: MainPID 1095015). Cause not determined by this run; journal shows startup from 13:29:11 IST with the P22-159 spike recorder logging a startup memory spike (peak 199.9MB, 100% of the 200MB cap, END 13:30:47 IST). FRD-064 / P22-159 carry the OOM line. Not restarted by this run.
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 1171898) and in `FRIDAY/.env:77` → `drain_enabled()` True (`FRIDAY/src/friday/proactive/intelx_watch.py:98-100`). The drain is enabled; nothing was changed.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`, rewritten 2026-12-02T08:05:14Z (13:35:14 IST), content unchanged vs runs 3/4 and intact across the FRIDAY restart: `baseline_done=true`, `offset=1823`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=5`, `held=[]`, `alert_log=8`, `malformed_total=0`. Last delivery 2026-11-29 17:04 IST (india_tech_regulatory, RBI "stop switch", posted).
- No `INTELX_WATCH_*` env in the FRIDAY process env or `.env` (names checked only: OUTBOX_URL, API_KEY, INSTANT_OUTBOX_URL, OUTBOX_PATH all absent) — the INT-060 remote-source wiring is still absent on the consumer; the drainer still uses the local-file source. Deployed code contains the remote-source lines (`intelx_watch.py:154-159`) — code present, wiring absent.
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on server 1): 1,823 bytes, 2 lines, mtime 2026-11-23T16:33:11Z; drainer offset 1823 == file size (current on the stale copy). The producer holds 11 envelopes (10,509 bytes); the consumer copy predates them — new producer envelopes have not reached the consumer.
- FRIDAY agent-watch journal today records `intelx: 503` in site checks (08:03, 09:50, 10:51 IST) — consistent with the /health 503 above.

## Observations (traceability, not hidden)

1. **Supervision correction:** runs 3/4's "intelx.service dead, process standalone" observation probed the lowercase unit name, which does not exist. `IntelX.service` is enabled, active and managing PID 230895 (NRestarts 0). No supervision gap stands on this evidence.
2. FRIDAY restarted at 13:28:48 IST today (MainPID 1095015 → 1171898, NRestarts 10) by an unknown hand; the drainer state survived intact and is being rewritten live, but has had nothing new to deliver since Nov 29.
3. `/health` 503 is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live.

## End-to-end verdict

- No instant-class alert fired, so there is no run-5 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the consumer is armed (kill switch OFF) and current on its local outbox copy.
- The standing producer→consumer transport is still not live: the IntelX endpoint exists and is auth-gated (401 without a key), but FRIDAY has no remote-source env wiring. A future producer envelope still cannot reach the consumer automatically until the INT-060 env wiring lands (or a fresh manual handoff is done).
- Run 6 can produce an end-to-end proof only after (a) the INT-060 env wiring deploy is completed and verified live, and (b) a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer. The /health 503 degraded state is a separate fleet follow-up (TP3's P22-84 IntelX 503 line already carries the 503).

## Five states (TASK-P22-231)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~13:35–13:37 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 7
