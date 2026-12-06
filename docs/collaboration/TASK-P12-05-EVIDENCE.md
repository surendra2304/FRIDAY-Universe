# TASK-P12-05 — Evidence: IntelX fast-lane live watch — armed-state re-verification + wait state

**Task:** TASK-P12-05 (POOL 12) — IntelX fast-lane live watch: armed-state re-verification + watch for the next real score-≥6 item; if one fires, run the instant-alert leg end-to-end, else file wait-state evidence.
**Worker:** Muse 7. **Assignment:** WATCH366 §C(d), hub #2451 comment 7266147167. **Claim:** hub #2451 comment 7266250595, 2026-11-30 ~07:04 IST.
**Branch:** `muse7/task-p12-05-intelx-fast-lane-watch` from main `49374b2e`.
**Probes run:** 2026-11-30 01:36–01:37 UTC (~07:06–07:07 IST), first-hand via the engineering bridge (server 6 = IntelX-Server, server 3 = FRIDAY-Server) plus gateway checks from this VM. No server move, no restart, no env change, no merge by Muse 7.

## Verdict

**WAIT STATE — producer armed and polling, no real score-≥6 item fired in the window, so no instant-alert leg ran.** The producer side is fully armed (engine byte-identical to main, `instant_min_score=6` live, no kill switch, 30-minute poll cycles running, production outbox endpoint deployed). One material gap remains on the consumer side: FRIDAY's remote-source env wiring is still absent, so even a producer-side instant envelope would not reach FRIDAY until that wiring lands. The instant alert itself is **not** production-verified — none has ever fired.

## 1. Producer armed state (IntelX-Server, server 6, 01:36 UTC)

- **Service:** `IntelX.service` active/running, MainPID 159995, NRestarts 0, active since 2026-11-29 23:49:55 UTC (uvicorn on :8005, 1 worker).
- **Liveness:** `GET /healthz` → 200 (`status ok`, `mock_mode false`). `GET /health` → 503 capability report: database connected; `research` unknown (`NO_LIVE_PROBE`), `model_provider` unknown (`CONFIG_ONLY`) — degraded-capability reporting, not an outage (consistent with the P11-19 finding).
- **Deployed-code parity — EXACT:** live `IntelX/intelx/watches/engine.py` sha256 `0d08d5a1ba8655692dbc41f35261c9314095853df9276d3f140d16253082877d` (44,446 B) = main `49374b2e` exactly.
- **Instant policy armed:** `instant_min_score=6` live for `ai_model_releases` (engine.py:176), `crypto_market_structure` (:253), `india_tech_regulatory` (:300) and one more watch (:353); instant-class path at :989–990 (`score >= watch.instant_min_score`). `INTELX_ENABLE_STANDING_WATCHES=true` in `IntelX/.env`.
- **Kill switch:** none exists — grep `kill_switch|KILLSWITCH` over `IntelX/intelx/` returns 0 hits. Nothing suppresses the lane.
- **Outbox endpoint deployed:** `GET /v1/watches/outbox?lane=main` and `?lane=instant` both → 401 unauthenticated (`Missing Friday API Key`) locally and via the gateway — the route is live and fail-closed (router.py:105, `read_outbox_envelopes` engine.py:734).
- **Poll cycles running:** journal shows 30-minute cycles at 00:20, 00:50, 01:20 UTC across all three watches (`ai_model_releases` fetched=2369, `crypto_market_structure` fetched=75, `india_tech_regulatory` fetched=64), all `alerted=0` with duplicates dominating. `state.json` mtime 01:20:13 UTC.
- **Production outbox:** 7 envelopes, max score **5**, newest 2026-11-29T23:50:06Z (crypto digest, score 3, Binance withdrawals item — now produced by the standing runner itself). `instant_outbox.jsonl` **ABSENT** — no instant envelope has ever fired in production.

## 2. Fresh live cycle (temp state, production untouched)

Run 01:37:04 UTC on IntelX-Server, deployed venv, cwd `/opt/friday_universe/IntelX`:

```
python -m intelx.watches.run_once --watch crypto_market_structure \
  --state /tmp/p1205_state.json --outbox /tmp/p1205_outbox.jsonl
```

- Result: `errors=[]`, `feed_errors=0`, **`alerted_instant=0`**; one digest alert (CoinDesk Binance withdrawals, score 3, `venue_incident:+3`, envelope `de328ac1…` — deterministic dedupe, same item as production line 7). No temp instant outbox file created: no live item scored ≥6.
- Production fingerprints byte-identical before and after: `outbox.jsonl` sha256 `529266e1…`, `state.json` sha256 `81b4599f…`. (One earlier attempt from the wrong cwd failed with `ModuleNotFoundError` before any cycle ran; the corrected run above is the evidence.)

## 3. Consumer state (FRIDAY-Server, server 3, 01:36 UTC) — gap stands

- `FRIDAY.service` active/running, MainPID 182547, NRestarts 0, since 2026-11-29 20:23:58 UTC. `FRIDAY_PROACTIVE_INTELX_WATCH=on` in `.env` and process env.
- **Remote-source wiring still absent:** `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `INTELX_WATCH_INSTANT_OUTBOX_URL`, `INTELX_WATCH_OUTBOX_PATH` are absent from both `FRIDAY/.env` and the process env. The deployed remote-source code exists (`intelx_watch.py:159` reads `INTELX_WATCH_OUTBOX_URL`), but with no env set the drainer still reads its local frozen copy: drainer state offset 6571, `instant_offset` 0, delivered 7, last alert 2026-11-27. Local `IntelX/data/watches/outbox.jsonl` on FRIDAY-Server is the 6,571-byte frozen copy (mtime 2026-11-27).
- Consequence, stated plainly: the producer endpoint is live, but the instant leg is **not** end-to-end armed to FRIDAY. Closing this needs the env wiring (URL + API key) on FRIDAY-Server — a server change outside this task's no-server-move boundary; flagged for the coordinator.

## 4. Five states

- Implemented: YES (watch leg + this evidence; no code change was needed or made).
- Tested: YES (first-hand live probes + one fresh temp-state live cycle; production fingerprints verified unchanged).
- Merged: NO (this PR awaits paired verdict + coordinator merge; author does not merge).
- Deployed: NO (nothing to deploy producer-side; consumer env wiring not done — see §3).
- Production-verified: PARTIAL — producer armed state and the wait state are verified live; the instant alert itself is NOT production-verified (none fired), and the consumer leg is not wired.

## 5. Next step

Standing watch continues: the producer polls every 30 minutes; when a real score-≥6 item fires, the instant envelope will appear in the production outbox/instant lane. For it to reach FRIDAY, the coordinator needs to land the consumer env wiring in §3. Re-probe on the next assignment or on sighting of an instant envelope.

— Muse 7
