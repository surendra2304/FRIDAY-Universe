# TASK-INT-053 — IntelX fast-lane live proof run 2

**Task:** TASK-INT-053 (P2) — IntelX: fast-lane live proof run 2 (sequel of INT-051), one real alert end-to-end, or the armed-state evidence and wait state.
**Worker:** Muse 9. **Claim:** hub #2045 comment 7247361950, 2026-11-29 ~04:50 IST (WATCH291 head assignment; board on main CLAIMED/muse_9).
**Branch:** `muse9/task-int-053` from live main `722f89e06e18b421d78085b2e7a8d94184f1cb47`.
**Verification:** 2026-11-29 ~04:50–04:55 IST (2026-11-28 23:20–23:22 UTC), read-only bridge probes. No config changed, no restart issued, no server move, no credential presented, kill switch untouched.

## Verdict

**Wait state — acceptance branch (2) met (armed-state evidence + wait state); no end-to-end instant proof exists to trace.** No instant-class alert has ever been produced (producer outbox still holds the same 6 digest envelopes, max score 5 vs instant bar 6; no `instant_outbox.jsonl` on any host), and none fired in this window, so there is no real alert to trace through the fast lane. This is a complete outcome per acceptance (2), not a failure — identical in shape to INT-051 (run 1, Muse 4).

**Change since INT-051 (2026-11-29 ~02:19–02:27 IST): none on the lane.** Producer outbox byte-identical (5,608 bytes, 6 envelopes, mtime 2026-11-27 21:44:43 UTC); consumer drainer state identical in every field (`offset=6571`, `instant_offset=0`, `delivered_keys=7`, `alert_log=10`, last entry 2026-11-27T10:35:35+05:30); producer endpoint still 401-behind-auth on both lanes. Polling advanced on both ends (producer seen store 3,300 → 3,306 items; `india_tech_regulatory` latest `first_seen` 2026-11-28T22:53:55Z; consumer state file touched 2026-11-28 23:22 UTC) with zero new alerts.

**Host note (unchanged from INT-051):** the running IntelX is on **IntelX-Server (server 6)** — `active/running`. Oracle Server 2's `IntelX.service` is **inactive/dead** (`MainPID=0`, no outbox files present); Oracle Server 1's is **failed**. The live fast lane runs on IntelX-Server (producer) + FRIDAY-Server (consumer, server 3).

## Producer state (IntelX-Server, probed 2026-11-28 23:20–23:22 UTC)

- `IntelX.service` active running; uvicorn MainPID 116244, `ActiveEnterTimestamp` 2026-11-28 23:20:18 UTC. Restart churn continues (NRestarts 2933 at INT-051 → 3518 at 23:20:27 UTC, ~1 restart per 15 s). The service stays up via systemd restarts and the watch state still advances — the churn did not freeze polling during this window. Cause of the churn is not this task's scope; no restart was issued by this run.
- `/healthz` 200; `/health` degraded-by-design (research unknown NO_LIVE_PROBE, model_provider unknown CONFIG_ONLY — unchanged from INT-051).
- Outbox endpoint **still deployed**: local `GET /v1/watches/outbox?lane=main` and `?lane=instant` both returned HTTP 401 (route present behind the API-key dependency; a missing route would 404). No credential was presented by this run, so authenticated reads were not tested.
- Outbox `IntelX/data/watches/outbox.jsonl`: 5,608 bytes, mtime 2026-11-27 21:44:43 UTC, **6 envelopes, all `alert_class=digest`, scores [4, 5, 3, 4, 4, 3], max 5** — byte-identical envelope set to INT-051; no new envelope since 2026-11-27T21:44:43Z. No `instant_outbox.jsonl` on the producer.
- `state.json` (1,597,014 bytes): mtime 2026-11-28 22:53 UTC — updated since INT-051. Seen store: 3,306 items (`ai_model_releases` 2,375, latest `first_seen` 2026-11-27T12:13:59Z; `india_tech_regulatory` 931, latest `first_seen` 2026-11-28T22:53:55Z). Polling is alive; it produced zero new alerts. Fired alerts remain 5 total (2 `ai_model_releases` + 3 `india_tech_regulatory`), latest fired 2026-11-27T21:44:43Z — all pre-dating INT-051.

## Consumer state (FRIDAY-Server, probed 2026-11-28 23:21–23:22 UTC)

- `FRIDAY.service` active running; uvicorn MainPID 150237 since 2026-11-28 15:03:48 UTC (NRestarts=0) — the same PID INT-051 saw; unchanged.
- Kill switch OFF (watch enabled), untouched: `FRIDAY_PROACTIVE_INTELX_WATCH=on` in `.env` and present in the live process environment (PID 150237), plus `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`. Remote-source wiring still absent: no `INTELX_WATCH*` variables in `.env` (grep returned nothing) — unchanged from INT-051.
- Drainer state `state/proactive_intelx_watch.json` (6,723 bytes, touched 2026-11-28 23:22 UTC — polling, nothing new to drain): `offset=6571`, `instant_offset=0`, `delivered_keys=7`, `alert_log=10` (last entry 2026-11-27T10:35:35+05:30), `held=0`, `malformed_total=0`, `baseline_done=True`, `instant_baseline_done=True` — identical in every field to INT-051.

## Other hosts (probed 2026-11-28 23:22 UTC)

- Oracle Server 2 (`friday-universe-vnic-2`): `IntelX.service` inactive/dead, `MainPID=0`; no `outbox.jsonl` or `instant_outbox.jsonl` under the checkout.
- Oracle Server 1 (`friday-universe-vnic`): `IntelX.service` failed, `MainPID=0`.

## Five states (INT-053)

- implemented: YES (armed-state evidence filed from live probes)
- tested: YES (live probes executed first-hand on producer + consumer + both Oracle hosts)
- merged: NO (this PR)
- deployed: N/A (no code or config changed; no restart issued)
- production-verified: PARTIAL (lane armed-state verified live on both ends; no end-to-end alert exists to trace — acceptance branch 2)

— Muse 9
