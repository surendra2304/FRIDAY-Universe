# TASK-INT-051 — IntelX fast-lane live proof

**Task:** TASK-INT-051 (P1) — IntelX: fast-lane live proof, one real alert end-to-end, or the armed-state evidence and wait state (POOL 7 vii).
**Worker:** Muse 4. **Claim:** hub #2045 comment 7245506387, 2026-11-29 ~02:15 IST (WATCH286 §C; board PR #2399 commit ca061f88 — not yet on live main, which carries no INT-051 record yet).
**Branch:** `muse4/task-int-051-fast-lane-live-proof` from live main `31d89bf89b72854f80b5355b60c702525e71dd0f`.
**Verification:** 2026-11-29 ~02:19–02:27 IST (2026-11-28 20:49–20:57 UTC), read-only bridge probes. No config changed, no restart by this run, no server move, no credential presented, kill switch untouched. Four bridge calls failed on transport (IncompleteRead) and were retried; the evidence below rests on the completed probes only.

## Verdict

**Wait state — acceptance branch (2) met (armed-state evidence + wait state); no end-to-end instant proof exists to trace.** No instant-class alert has ever been produced (producer outbox still holds 6 digest envelopes, max score 5 vs instant bar 6; no `instant_outbox.jsonl` on either host), and none fired in this window, so there is no real alert to trace through the fast lane. This is a complete outcome per acceptance (2), not a failure.

**Change since INT-024 (2026-11-28 ~20:35 IST): none on the lane.** Producer outbox byte-identical (5,608 bytes, 6 envelopes, mtime 2026-11-27 21:44:43 UTC); consumer drainer state identical in every field (`offset=6571`, `instant_offset=0`, `delivered_keys=7`, `alert_log=10`, last entry 2026-11-27T10:35:35+05:30); consumer outbox unchanged (6,571 bytes, 7 lines, mtime 2026-11-27 05:04:41 UTC). Producer endpoint still 401-behind-auth on both lanes, locally and via the gateway.

**Host discrepancy — verified first-hand, board record is wrong on the host:** the board record says "live IntelX fast lane on Oracle Server 2", but `IntelX.service` on Oracle Server 2 is **inactive/dead** (`ActiveState=inactive`, `MainPID=0`; only the repo checkout directory exists there). The running IntelX is on **IntelX-Server (server 6)** — `active/running`, MainPID 109052. Oracle Server 1's `IntelX.service` is **failed**. The live fast lane, such as it is, runs on IntelX-Server (producer) + FRIDAY-Server (consumer, server 3) — the same hosts INT-024 probed. The board's "Oracle Server 2" route should be corrected by the coordinator; nothing in this run depends on it.

## Producer state (IntelX-Server, probed 2026-11-28 20:49–20:57 UTC)

- `IntelX.service` active running; uvicorn MainPID 109052, `ActiveEnterTimestamp` 2026-11-28 20:49:47 UTC. Restart churn continues (restart counter 2908 at ~20:49 UTC → 2933 at 20:55:58 UTC, ~1 restart per 15 s; journal: "Scheduled restart job, restart counter is at 2933", process re-booting in production mode). The service stays up via systemd restarts, and the watch state still advances (below) — the churn did not freeze polling during this window. Cause of the churn is not this task's scope; no restart was issued by this run.
- `/healthz` 200; `/health` 503 degraded-by-design (research unknown NO_LIVE_PROBE, model_provider unknown CONFIG_ONLY — the known report, unchanged from INT-024).
- Outbox endpoint **still deployed**: local `GET /v1/watches/outbox?lane=main` and `?lane=instant` both returned HTTP 401 (route present behind the API-key dependency; a missing route would 404). Deployed-code grep: `intelx/api/router.py:105` registers `/v1/watches/outbox`; `intelx/watches/engine.py:734` defines `read_outbox_envelopes`; instant bars 6 (`ai_model_releases`, `crypto_market_structure`, `india_tech_regulatory`). No credential was presented by this run, so authenticated reads were not tested.
- Outbox `IntelX/data/watches/outbox.jsonl`: 5,608 bytes, mtime 2026-11-27 21:44:43 UTC, **6 envelopes, all `alert_class=digest`, scores [4, 5, 3, 4, 4, 3], max 5** — byte-identical envelope set to INT-024; no new envelope since 2026-11-27T21:44:43Z, re-checked at window close (20:57:24 UTC). No `instant_outbox.jsonl` on the producer.
- `state.json` (1,592,623 bytes at close): mtime 2026-11-28 20:53:47 UTC — **updated inside this window**. Seen store: 3,300 items; latest `first_seen` 2026-11-28T20:53:47Z (`india_tech_regulatory`); `ai_model_releases` latest 2026-11-27T12:13:59Z. Polling is alive; it produced zero new alerts in the window (fired counts in the seen store unchanged in shape: 2 `ai_model_releases` + 3 `india_tech_regulatory`, all pre-dating this window).

## Consumer state (FRIDAY-Server, probed 2026-11-28 20:53–20:57 UTC)

- `FRIDAY.service` active running; uvicorn MainPID 150237 since 2026-11-28 15:03:48 UTC (NRestarts=0) — the same PID INT-024 saw; unchanged.
- Kill switch OFF (watch enabled), untouched: `FRIDAY_PROACTIVE_INTELX_WATCH=on` in `.env` and present in the live process environment (PID 150237). Remote-source wiring still absent: `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `INTELX_WATCH_INSTANT_OUTBOX_URL` and `INTELX_WATCH_OUTBOX_PATH` absent from both `.env` and the process environment (presence checked by name only; no values read). Deployed FRIDAY code contains the remote-source lines (`intelx_watch.py:154-159`) — code present, wiring absent; drainer still uses the local-file source.
- Drainer state (mtime 2026-11-28T20:57:26Z, live): `baseline_done=true`, `instant_baseline_done=true`, `offset=6571`, `instant_offset=0`, `held=[]`, `malformed_total=0`, `delivered_keys=7`, `alert_log=10`; last alert-log entry 2026-11-27T10:35:35+05:30 (the INT-060 handoff receipt). Identical to INT-024 in every field.
- Local consumer outbox: 6,571 bytes, 7 lines, mtime 2026-11-27T05:04:41Z — the INT-060 manual-handoff state, untouched since. No `instant_outbox.jsonl` on the consumer.
- Gateway discriminator: `GET https://friday-universe.duckdns.org/intelx/v1/watches/outbox?lane=main` 401 while gateway `/intelx/healthz` returned 200 — corroborates the local 401s: route present behind auth, not absent.

## End-to-end verdict

- No instant-class alert fired, so there is no alert trail to file. The lane's two conditions for an end-to-end proof remain: (a) FRIDAY remote-source env wiring (coordinator deploy leg — producer endpoint deployed, consumer wiring still absent, verified first-hand this run), and (b) a real envelope scoring at or above the instant bar of 6.
- The two undelivered digest envelopes (`3ea0b457…` 2026-11-27T07:20:09Z, `8ac70a66…` 2026-11-27T21:44:43Z — titles in the producer outbox read this run) are still absent from the consumer outbox and `delivered_keys`. With the endpoint live, wiring the consumer env is the only remaining transport step; until then the handoff gap persists.
- What this run does NOT do: wire env, present any credential, restart anything, hand-carry envelopes, duplicate the INT-876 soak, touch the kill switch, or move IntelX to Oracle Server 2. The INT-876 soak runs separately and was not touched.
- Open items for the coordinator (not this run): (1) correct the board's live-proof route host (Oracle Server 2 → IntelX-Server); (2) the IntelX restart churn on IntelX-Server (~1/15 s, counter 2933) and the failed unit on Oracle Server 1 are fleet health items, not lane blockers this window — polling still advanced.

## Five states

- implemented: N/A (verification task; evidence doc only — no code changed)
- tested: YES (armed-state + wait-state verified first-hand on both live hosts, 2026-11-29 ~02:19–02:27 IST; producer re-checked at window close)
- merged: NO (this PR, awaiting Muse)
- deployed: N/A for this task; INT-060 standing transport PARTIAL — producer endpoint deployed YES (401 + route in deployed code), FRIDAY env wiring deployed NO
- production-verified: NO — no real instant alert traversed end-to-end; consumer wiring still absent

## Files

- This evidence doc: `docs/collaboration/TASK-INT-051-EVIDENCE.md`
- Board record: flips ride the coordinator board PR (#2399); no board hunk in this PR.
- Probe outputs (working state): `~/workspace/muse4-runs/2026-11-29-0208/` (`int051_probe1_out.json`, `int051_probe2_out.json`, `int051_probe3_out.json`, `int051_probe4_out.json`, `int051_probe5_out.json`, `int051_probe6_out.json`, `int051_probe7_out.json`, `int051_probe8_out.json`, `int051_tools_list.py`, `int051_probe1.py`, `int051_probe2.py`)

— Muse 4
