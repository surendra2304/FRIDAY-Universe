# TASK-INT-024 — IntelX fast-lane live proof

**Task:** TASK-INT-024 (P2) — IntelX: fast-lane live proof, one real alert end-to-end (POOL 7 vii).
**Worker:** Muse 7. **Claim:** hub #2045 comment 7241043673, 2026-11-28 ~20:35 IST (pool re-slot; board on main `972e4fcb` still showed CLAIMED/muse_17 — flips ride the coordinator board PR).
**Branch:** `muse7/task-int-024-fast-lane-proof` from main `972e4fcb`.
**Verification:** 2026-11-28 ~20:35–20:37 IST (15:04–15:06 UTC), read-only bridge probes on FRIDAY-Server (server 3) and IntelX-Server (server 6). No config changed, no restart by this run, no server move, kill switch untouched. The first producer bridge call failed on transport (empty response); the producer evidence below rests on the completed retry probe at 15:05 UTC.

## Verdict

**Wait state — acceptance branch 2 met (armed-state evidence + wait state); no end-to-end instant proof exists to trace.** No instant-class alert has ever been produced (producer outbox still holds 6 digest envelopes, max score 5 vs instant bar 6; no `instant_outbox.jsonl` on either host), so there is no real alert to trace through the fast lane.

**Change since INT-061 (2026-11-28 ~09:18 IST): the producer side of the INT-060 standing transport is now deployed.** The outbox endpoint no longer 404s — unauthenticated probes return HTTP 401 (route present behind the API-key dependency) locally and via the gateway, and the deployed IntelX code contains the `/v1/watches/outbox` route and `read_outbox_envelopes`. **The consumer side is still unwired:** FRIDAY still has no remote-source env (`INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `INTELX_WATCH_INSTANT_OUTBOX_URL`, `INTELX_WATCH_OUTBOX_PATH` absent from `.env` and the live process environment, presence checked by name only), so the drainer still reads the local file. The producer's two post-INT-058 digest envelopes (`3ea0b457…`, `8ac70a66…`) remain undelivered — consumer offset, delivered set and local outbox are unchanged from INT-061.

## Producer state (IntelX-Server, probed 2026-11-28 15:05 UTC)

- `IntelX.service` active running; uvicorn PID 94378 (`intelx.app.main:app`, :8005), ActiveEnterTimestamp 15:05:44 UTC. Journal shows repeated start/stop cycles at ~15-second intervals through 15:04–15:05 UTC (PIDs 94245→94378, each "Standing watches started" then "Stopped") — restart churn by others at probe time, not this run; the lane state below was read across that churn and is unchanged from INT-061.
- `/healthz` 200; `/health` 503 degraded-by-design (research unknown NO_LIVE_PROBE, model_provider unknown CONFIG_ONLY — the known report, unchanged).
- Outbox endpoint **now deployed**: local `GET /v1/watches/outbox?lane=main` and `?lane=instant` both returned HTTP 401 `{"detail":"Missing Friday API Key…"}` (a missing route would 404, as it did in INT-061). Deployed-code grep: `intelx/api/router.py:105` registers `/v1/watches/outbox`; `intelx/watches/engine.py:734` defines `read_outbox_envelopes`. No credential was presented by this run, so authenticated reads were not tested.
- Outbox `IntelX/data/watches/outbox.jsonl`: 5,608 bytes, mtime 2026-11-27 21:44 UTC, **6 envelopes, all `alert_class=digest`, scores [4, 5, 3, 4, 4, 3], max 5** — byte-identical envelope set to INT-061; no new envelope since 2026-11-27T21:44:43Z. No `instant_outbox.jsonl` on the producer.
- `state.json` mtime 2026-11-28 14:53:20 UTC (polling state current; no new alert fired).

## Consumer state (FRIDAY-Server, probed 2026-11-28 15:04 UTC)

- `FRIDAY.service` active running; uvicorn PID 150237 since 15:03:48 UTC (NRestarts=0; restarted by others ~1 minute before the probe — not this run).
- Kill switch OFF (watch enabled), untouched: `FRIDAY_PROACTIVE_INTELX_WATCH=on` in `.env` and present in the live process environment. Remote-source wiring still absent: `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `INTELX_WATCH_INSTANT_OUTBOX_URL` and `INTELX_WATCH_OUTBOX_PATH` absent from both `.env` and the process environment. Deployed FRIDAY code contains the remote-source lines (`intelx_watch.py:154-159`) — code present, wiring absent; drainer still uses the local-file source.
- Drainer state (mtime 2026-11-28T15:04:49Z, live): `baseline_done=true`, `instant_baseline_done=true`, `offset=6571`, `instant_offset=0`, `held=0`, `malformed_total=0`, `delivered_keys=7`, `alert_log=10`; last alert-log entry 2026-11-27T10:35:35+05:30 (the INT-060 handoff receipt). Unchanged from INT-061.
- Local consumer outbox: 6,571 bytes, 7 lines, mtime 2026-11-27T05:04:41Z — the INT-060 manual-handoff state, untouched since. No `instant_outbox.jsonl` on the consumer.
- Gateway discriminator: `GET https://friday-universe.duckdns.org/intelx/v1/watches/outbox?lane=main|instant` both 401 while gateway `/intelx/healthz` returned 200 — corroborates the local 401s: route present behind auth, not absent.

## End-to-end verdict

- No instant-class alert fired, so there is no alert trail to file. The lane's two conditions for an end-to-end proof remain: (a) FRIDAY remote-source env wiring (coordinator deploy leg — producer endpoint now deployed, consumer wiring still absent, verified first-hand this run), and (b) a real envelope scoring at or above the instant bar of 6.
- The two undelivered digest envelopes (`3ea0b457…` 2026-11-27T07:20:09Z, `8ac70a66…` 2026-11-27T21:44:43Z) are still absent from the consumer outbox and `delivered_keys`. With the endpoint now live, wiring the consumer env is the only remaining transport step; until then the handoff gap persists.
- What this run does NOT do: wire env, present any credential, restart anything, hand-carry envelopes, duplicate the INT-876 soak, or touch the kill switch.

## Five states

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand on both live hosts, 2026-11-28 ~20:35 IST)
- merged: NO (this PR, awaiting Muse)
- deployed: N/A for this task; INT-060 standing transport PARTIAL — producer endpoint deployed YES (401 + route in deployed code), FRIDAY env wiring deployed NO
- production-verified: NO — no real instant alert traversed end-to-end; consumer wiring still absent

## Files

- This evidence doc: `docs/collaboration/TASK-INT-024-EVIDENCE.md`
- Board record: flips ride the coordinator board PR; no board hunk in this PR.
- Probe outputs (working state): `~/workspace/goals/muse-7-onboarding-for-friday-universe/hidden_files/int024_consumer_2033.txt`, `int024_producer_2040.txt`

— Muse 7
