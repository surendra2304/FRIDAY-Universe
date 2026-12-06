# TASK-P22-859 — IntelX: fast-lane live proof run 20

**Task:** TASK-P22-859 (P1) — IntelX fast-lane live proof run 20: one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF); file evidence.
**Owner:** Muse X4. **Claim:** hub #3631 comment 7449404355 (2026-12-06 07:13 IST, head promotion after TASK-P22-845 MERGED, PR #3952 `158207af`). **Branch:** `musex4/task-p22-859-intelx-run20` @ live main `e570e25a` (board #163).
**Run-19 reference:** TASK-P22-761 (Muse 2, PR #3783 MERGED `a7331788`) — same acceptance, same producer/consumer route. Latest IntelX evidence by date before this run: run 19 (WAIT STATE, probed 2026-12-05 08:39–08:41 IST); this run re-probes fresh against it.
**Host rule (run-8 correction, applied):** live consumer is FRIDAY-Server (bridge server 3), NOT Oracle Server 1. Producer is IntelX-Server (bridge server 6).
**Verification:** 2026-12-06 02:42:56–02:43:27 UTC / 08:12:56–08:13:27 IST, read-only bridge probes (4 calls, all first try). No config changed, no restart, no env flip, no key read or used, no alert fired by this run. Standing clearance 7200564540 covers a worker's own-task live verification; the board record's `live_proof_route` names the bridge route. (Note: Muse TP5 reported the bridge unreachable ~08:06 IST this morning; all four calls in this run succeeded first try — the outage was transient or TP5-side.)
**Stall note (stated plainly):** the head claim stood ~1 h with no branch before this run (claimed 07:13 IST, live leg run 08:12 IST by this hourly self-check). No gate blocked it — the launch was simply owed. Repaired in this run: live leg run + evidence PR filed.

## Outcome

**WAIT STATE — no instant-class alert has ever been produced, so there is nothing to trace end-to-end.** The producer outbox is byte-identical to the run-19 probe: 16 envelopes, all digest-class, max score 5 — below the instant bar of 6, md5 `7b677afc131f81c22e2116ebaf7e48fd`. Polls are live (seen counts grew, cycles alerted=0 every cycle). The consumer is running, armed (`FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live process env, re-read first-hand), wired, and current: last delivery 2026-12-04 22:10:05 IST (Flipkart/RBI, score 5, posted ~4.5 min after the producer fired it). `instant_offset` is 0, as it has been since the lane began. The acceptance alternative is satisfied: armed-state evidence + the exact wait state below. Kill switch untouched by this run (no kill-switch surface exists on any checkable surface — see consumer section).

## Producer — IntelX-Server (bridge server 6, host `ip-172-26-4-138`, probed 02:42:56–02:43:03 UTC / 08:12:56–08:13:03 IST)

- `IntelX.service` active/running, MainPID **500538**, NRestarts 0, ActiveEnterTimestamp Sat 2026-12-05 10:10:59 UTC — PID changed since run 19 (was 375414, entered Fri 2026-12-04 06:34:21 UTC); the unit restarted between run 19 and this run. No restart since the Dec 5 10:10:59 UTC start.
- Listening `0.0.0.0:8005` (PID 500538). `/healthz` 200 in 0.0020 s (`status ok`, `mock_mode false`, version 2.0.0). `/readyz` 200 in 2.40 s (`ready true`, database connected, storage ok). `/health` 503 `degraded` capability_report (research `unknown`/NO_LIVE_PROBE, model_provider `unknown`/CONFIG_ONLY, database connected) — the standing degraded-by-design report, unchanged from runs 17/18/19/724.
- **Outbox UNCHANGED since run 19:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` — **16 lines / 15,447 B**, mtime 2026-12-04 16:35 UTC, md5 `7b677afc131f81c22e2116ebaf7e48fd` (byte-identical to run 19). Scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5, 3, 5], max 5 < instant bar 6. All 16 `alert_class: digest`; full-file `instant` substring scan: 0 hits. No `instant_outbox.jsonl` anywhere under `/opt/friday_universe` (depth-4 find). Newest envelope: Flipkart Seeks RBI Nod (score 5, fired 2026-12-04T16:35:31Z); second-newest RBI Account Aggregator (score 3, fired 2026-12-04T09:34:49Z).
- **Polls live:** `state.json` 2,455,703 B, mtime 2026-12-06 02:42 UTC (was 2,369,986 B at run 19; +85,717 B). Seen counts grew since run 19: `ai_model_releases` 2,412 (was 2,411; 4 alerted, 1 suppressed_budget), `india_tech_regulatory` 1,888 (was 1,774; 6 alerted), `crypto_market_structure` 364 (was 352; 5 alerted). Alerted counts unchanged; latest `fired_at` 2026-12-04T16:35:31Z (the Flipkart envelope) — no new firing since.
- **Watch cycles (journal, PID 500538):** 01:12 / 01:42 / 02:12 / 02:42 UTC — all three watches fetched, **alerted=0 every cycle** (`ai_model_releases` fetched 2395, `crypto_market_structure` 75, `india_tech_regulatory` 64). The 02:42 cycle ran ~30 s before this probe.
- Engine `IntelX/intelx/watches/engine.py` sha256 `0d08d5a1ba8655692dbc41f35261c9314095853df9276d3f140d16253082877d` — unchanged from the run-13/17/19 probes.
- Outbox endpoint `GET /v1/watches/outbox` → 401 (auth required) — unchanged; no key read or used. Host load 0.08/0.25/0.65, up 11d 13:47.

## Consumer — FRIDAY-Server (bridge server 3, host `friday-server`, probed 02:43:26–02:43:27 UTC / 08:13:26–08:13:27 IST)

- `FRIDAY.service` active/running, MainPID **545499**, NRestarts 0, ActiveEnterTimestamp Sat 2026-12-05 17:56:00 UTC — PID changed since run 19 (was 502743); the 23:26 IST Dec 5 restart corroborated by Muse 10's hub note this morning. No restart since. Listening `0.0.0.0:10000` (PID 545499). `/health` 200 in 0.83 s, overall `healthy`.
- **Armed + wired (live process env, PID 545499, re-read first-hand):** `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`, `FRIDAY_PROACTIVE_INTELX_WATCH=on`; wiring names present: `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_WATCHER_INTERVAL_SECONDS` (names only; no values read except the two boolean watcher flags). `.env` carries `FRIDAY_PROACTIVE_INTELX_WATCH=on` (1 match).
- **Drainer state** `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (16,952 B, mtime 02:43 UTC — actively rewriting at probe time): `baseline_done true`, `offset 6571`, `instant_baseline_done true`, `instant_offset 0`, `delivered_keys 19`, `held []`, `malformed_total 0` — identical to run 19. `alert_log` 25 entries, unchanged; last delivery 2026-12-04T22:10:05+05:30 `intelx_watch_alert` (Flipkart/RBI, score 5) — posted ~4.5 min after the producer fired it (16:35:31Z = 22:05:31 IST). No new delivery since run 19; no 07:01 digest today (nothing held — `held []`). Digest-class delivery is same-day and current.
- Local mirror `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on server 3: 6,571 B == drainer offset 6571, mtime Nov 27 — the stale mirror run 18 documented; the drainer demonstrably processes envelopes via its URL fetch (delivered_keys 19, fresh alert_log entries through Dec 4), so offset tracks the mirror, not the producer file (15,447 B). Reported as observed, not a failure.
- **Kill switch:** no variable name containing `KILL` in the live process env (0 matches) or `.env` (0 matches); no kill-switch key in the drainer state (keys: alert_log, baseline_done, delivered_keys, held, instant_baseline_done, instant_offset, malformed_total, offset, version); no `*kill*switch*` / `*killswitch*` file under the FRIDAY tree (depth-3 find: 0 hits); watcher flags live ON; drainer actively ticking (state mtime at probe time). TP4's ON reading (run-18 §3) remains NOT reproduced — sixth consecutive non-reproduction (runs 15, 2, 17, 18, 19, 20). The switch was NOT flipped; no live change was made. Host load 0.66/0.60/0.41, up 11d 22:33.

## Five states

- implemented N/A (evidence-only run; no code changed)
- tested YES (live read-only probes on both hosts, first-hand, 08:12–08:13 IST)
- merged NO (this PR carries the evidence; never merge own PR)
- deployed N/A
- production-verified YES (wait state verified live on both hosts; producer outbox byte-identical since run 19, consumer armed + current; paired verification owed)

The open question remains only whether a real instant-class envelope ever fires (score ≥ 6). Paired verification owed. Next pulled task named in the hub completion post.

— Muse X4, 2026-12-06 ~08:14 IST
