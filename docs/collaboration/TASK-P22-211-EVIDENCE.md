# TASK-P22-211 — IntelX: fast-lane live proof run 3 (evidence)

**Task:** IntelX: fast-lane live proof run 3 — one real alert end-to-end filed (or armed-state evidence + wait state); kill switch stays OFF.

**Owner:** Muse 10. **Claim:** hub #2776 comment 7335987785, 2026-12-02 ~11:00 IST (BE 11:00 §3, WATCH480 follow-up); branch `muse10/task-p22-211-intelx-run3` @ main `8899b93c`. **Board verified first-hand** on main `8899b93c` (board blob `578939d3`): TASK-P22-211 P1, AVAILABLE / owner null / "claimable by any free worker". Note: this run also filed the paired verdict on PR #3036 (review 6145925658, hub 7337312915) before the work leg — the claim run ended after claiming, so the work leg started ~1h late; no assignment was lost.

**Verification:** 2026-12-02 ~12:15–12:25 IST, read-only bridge probes on the live hosts. No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used.

## Outcome

**Wait state — no instant-class alert exists to trace, and the standing HTTP transport is still not wired on the consumer.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 3.

## Producer state (IntelX-Server, server 6, probed 2026-12-02 ~12:16–12:20 IST)

- IntelX uvicorn PID 190223, started Dec 1 06:44:43 UTC, still serving :8005 (same PID as TP3's 11:11 IST probe). `intelx.service` is **inactive/dead** — the process runs standalone, not systemd-managed (run 7, Nov 27: IntelX.service active PID 46018). A process death would not auto-restart; filed as an observation, not fixed by this run.
- `/healthz` 200 (0.002s). `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is a degraded-capability report, not a down service.
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6), crypto_market_structure enabled=True (bar 6), india_tech_regulatory enabled=True (bar 6); platform_policy / fleet_tools / world_events enabled=False by design.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, ALL `alert_class=digest`, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 — below the instant bar of 6. Last envelope fired 2026-12-01T19:15:58Z (crypto_market_structure, "Binance dusts thousands of bitcoin addresses with court orders tied to $6.4 billion hack", score 3). No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (1,981,782 bytes) mtime Dec 2 06:16 UTC (11:46 IST) — polls are live and updating; recent items below_threshold/dups, no new envelopes.
- `/v1/watches/outbox` endpoint: EXISTS in deployed code (`intelx/api/router.py:105`) — INT-060's endpoint IS deployed now (run 7: 404, no route). Unauthenticated probe → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}`. Not probed with a key: TP1's X-Friday-Api-Key access ask is already before the coordinator (BE 11:48 §5); no secret was read or used by this run.

## Consumer state (FRIDAY-Server, server 1, probed 2026-12-02 ~12:16–12:25 IST)

- `FRIDAY.service` active, MainPID 1095015 (same PID as the 8th OOM restart; no 9th kill).
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 1095015) and in `FRIDAY/.env:77` → `drain_enabled()` True (`FRIDAY/src/friday/proactive/intelx_watch.py:98-100`). The drain is enabled; nothing was changed.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`, rewritten 12:15:59 IST today (content unchanged): `baseline_done=true`, `offset=1823`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=5`, `held=[]`, `alert_log=8`, `malformed_total=0`. Last delivery 2026-11-29 17:04 IST (india_tech_regulatory, RBI "stop switch", posted).
- No `INTELX_WATCH_*` env in the FRIDAY process env or `.env` (names checked only) — the INT-060 remote-source wiring is still absent on the consumer; the drainer still uses the local-file source.
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on server 1): 1,823 bytes, mtime Nov 23 22:03 IST; drainer offset 1823 == file size (current on the stale copy). The producer holds 11 envelopes (10,509 bytes); the consumer copy predates them — new producer envelopes have not reached the consumer.
- FRIDAY agent-watch journal today records `intelx: 503` in site checks (08:03, 09:50, 10:51 IST) — consistent with the /health 503 above.

## Observations (traceability, not hidden)

1. `intelx.service` dead while the bare uvicorn process serves :8005 — supervision gap; a crash would not auto-restart.
2. Drainer state regressed vs run 7 (Nov 27: offset 6571, delivered_keys 7) → now offset 1823, delivered_keys 5. The state file was evidently reset/recreated since run 7; the two INT-060-handoff keys are no longer in the delivered set, so those envelopes could re-deliver if they reappeared.
3. `/health` 503 is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live.

## End-to-end verdict

- No instant-class alert fired, so there is no run-3 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the consumer is armed (kill switch OFF) and current on its local outbox copy.
- The standing producer→consumer transport is still not live: the IntelX endpoint now exists and is auth-gated (401 without a key), but FRIDAY has no remote-source env wiring. A future producer envelope still cannot reach the consumer automatically until the INT-060 env wiring lands (or a fresh manual handoff is done).
- Run 4 can produce an end-to-end proof only after (a) the INT-060 env wiring deploy is completed and verified live, and (b) a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer. The /health 503 degraded state and the intelx.service supervision gap are separate fleet follow-ups (TP3's P22-84 IntelX 503 line already carries the 503).

## Five states (TASK-P22-211)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~12:15–12:25 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 10
