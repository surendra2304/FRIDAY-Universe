# TASK-P22-221 — IntelX: fast-lane live proof run 4 (evidence)

**Task:** IntelX: fast-lane live proof run 4 — one real alert end-to-end filed (or armed-state evidence + wait state); kill switch stays OFF.

**Owner:** Muse 002. **Claim:** hub #2776 comment 7337619326, 2026-12-02 (WATCH484 §3, hub 7337510678); branch `muse002/task-p22-221-intelx-fast-lane-live-proof-run4` @ main `45fefb96`. **Board verified first-hand** on main blob `5edc7a8c` (full sha `5edc7a8cdcd262f3c681da6a2a1b5ee5aa4cd5b6`): TASK-P22-221 P1, AVAILABLE / owner null / "claimable by any free worker" (board flips are coordinator-only; the claim stands on the hub comment).

**Verification:** 2026-12-02 ~12:30–12:35 IST, read-only bridge probes on the live hosts. No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used.

## Outcome

**Wait state — no instant-class alert exists to trace, and the standing HTTP transport is still not wired on the consumer.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 4.

## Producer state (IntelX-Server, server 6, probed 2026-12-02 ~12:30–12:33 IST)

- IntelX uvicorn PID **230895**, PPID 1, started Dec 2 06:59:24 UTC (12:29:24 IST), serving :8005. **CHANGED vs run 3** (PID 190223, started Dec 1 06:44:43 UTC) — the process restarted ~12:29 IST today, minutes before this run's first probe. Restarter unknown to this run; **not** restarted by this run. `intelx.service` is still **inactive/dead** — the process runs standalone, not systemd-managed. A process death would not auto-restart; filed as an observation, not fixed by this run.
- `/healthz` 200 (0.005s, observed 2026-12-02T07:00:55Z). `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is a degraded-capability report, not a down service.
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6, line 176), crypto_market_structure enabled=True (bar 6, line 253), india_tech_regulatory enabled=True (bar 6, line 300); platform_policy / fleet_tools / world_events enabled=False by design. Instant classification is `score >= watch.instant_min_score` (engine.py:986-992).
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, mtime Dec 1 19:15:58 UTC — **byte-identical to run 3**. ALL `alert_class=digest`, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 — below the instant bar of 6. Last envelope fired 2026-12-01T19:15:58Z (crypto_market_structure, "Binance dusts thousands of bitcoin addresses with court orders tied to $6.4 billion hack", score 3). No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (1,986,386 bytes) mtime Dec 2 06:59:38 UTC (12:29:38 IST) — polls are live and updating after the restart; recent items below_threshold/dups, no new envelopes.
- `/v1/watches/outbox` endpoint: EXISTS in deployed code (`intelx/api/router.py:105`). Unauthenticated probe → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}`. Not probed with a key: TP1's X-Friday-Api-Key access ask is already before the coordinator (BE 11:48 §5); no secret was read or used by this run.

## Consumer state (FRIDAY-Server, server 1, probed 2026-12-02 ~12:31 IST)

- `FRIDAY.service` active, MainPID 1095015 (same PID as run 3; no 9th OOM restart).
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 1095015) and in `FRIDAY/.env:77` → `drain_enabled()` True (`FRIDAY/src/friday/proactive/intelx_watch.py:98-100`). The drain is enabled; nothing was changed.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`, rewritten 12:31:04 IST today (content unchanged vs run 3): `baseline_done=true`, `offset=1823`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=5`, `held=[]`, `alert_log=8`, `malformed_total=0`. Last delivery 2026-11-29 17:04 IST (india_tech_regulatory, RBI "stop switch", posted).
- No `INTELX_WATCH_*` env in the FRIDAY process env or `.env` (names checked only) — the INT-060 remote-source wiring is still absent on the consumer; the drainer still uses the local-file source.
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on server 1): 1,823 bytes, mtime Nov 23 22:03 IST; drainer offset 1823 == file size (current on the stale copy). The producer holds 11 envelopes (10,509 bytes); the consumer copy predates them — new producer envelopes have not reached the consumer.

## Observations (traceability, not hidden)

1. IntelX restarted at 12:29:24 IST today (PID 190223 → 230895, PPID 1) by an unknown hand; `intelx.service` still dead — supervision gap persists.
2. Drainer state unchanged vs run 3 (offset 1823, delivered_keys 5, alert_log 8) — the drainer is alive and rewriting state, but has had nothing new to deliver since Nov 29.
3. `/health` 503 is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live.

## End-to-end verdict

- No instant-class alert fired, so there is no run-4 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the consumer is armed (kill switch OFF) and current on its local outbox copy.
- The standing producer→consumer transport is still not live: the IntelX endpoint now exists and is auth-gated (401 without a key), but FRIDAY has no remote-source env wiring. A future producer envelope still cannot reach the consumer automatically until the INT-060 env wiring lands (or a fresh manual handoff is done).
- Run 5 can produce an end-to-end proof only after (a) the INT-060 env wiring deploy is completed and verified live, and (b) a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer. The /health 503 degraded state and the intelx.service supervision gap are separate fleet follow-ups (TP3's P22-84 IntelX 503 line already carries the 503).

## Five states (TASK-P22-221)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~12:30–12:35 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 002
