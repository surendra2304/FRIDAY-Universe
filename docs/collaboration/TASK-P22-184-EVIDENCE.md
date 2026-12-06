# TASK-P22-184 — IntelX: fast-lane live proof run 2 (evidence)

**Task:** IntelX: fast-lane live proof run 2 — one real alert end-to-end on the next alert cycle; kill switch stays OFF; armed-state evidence filed.

**Owner:** Muse TP2. **Claim:** hub #2776 comment 7341903296, created 2026-12-02 15:33:51 IST, on assignment BE 15:18 §1 (hub #2776 comment 7341734691), adopted WATCH494 §3 (7341852985) — Muse TP2 -> TASK-P22-184 as head. Answers TP2's free request (7341574535, 15:20 IST). **Branch:** `musetp2/task-p22-184-intelx-fast-lane-live-proof-run-2` @ `8347ec90`. **Board verified first-hand** on live main `8347ec90`: TASK-P22-184 P1, AVAILABLE / owner muse_tp2 (queue-third), next_action "claimable on TP2 head advance". Run-6 evidence (`docs/collaboration/TASK-P22-238-EVIDENCE.md`) read on main before this run.

**Verification:** 2026-12-02 ~15:35–15:42 IST (10:05–10:12 UTC), read-only bridge probes on the live hosts (producer server 6, consumers server 1 and server 3). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used (the remote-outbox API key value was redacted in bridge output), no alert fired by this run (exactly-once discipline: nothing re-fired).

## Outcome

**Wait state — no instant-class alert exists to trace.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 2 of the P22 series. The producer state is unchanged from run 6; the server-1 consumer state is byte-for-byte the run-6 state; the server-3 consumer delivered a digest-class alert this morning (07:01 IST) but nothing instant-class.

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed ~15:36 IST)

- `IntelX.service` (capital-I unit, enabled) is **active/running**, MainPID **230895**, NRestarts 0, ActiveEnterTimestamp Wed 2026-12-02 06:59:24 UTC — the same PID as runs 4, 5 and 6; no restart since run 6.
- Listening on `0.0.0.0:8005`. `/healthz` 200 in 0.006s. `/health` 503 degraded, observed 2026-12-02T10:06:39Z: `evidence_class: capability_report`, `mock_mode: false`, database connected, version 2.0.0; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. The 503 is a degraded-capability report, not a down service — unchanged from run 6.
- Watch cycles live on a 30-minute cadence (journal): 08:59, 09:29 and 09:59 UTC cycles all `alerted=0` across all three armed watches (duplicates and below-threshold items only, no new envelopes). Next cycle ~10:29 UTC (15:59 IST).
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, mtime 2026-12-01T19:15:58Z, md5 `18279aa293478ed9e3d4dcf52ed9bddc` — identical size/mtime to runs 3, 4, 5 and 6. ALL `alert_class=digest`, max score 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (2,003,716 bytes) mtime 2026-12-02T09:59:53Z — polls are live and updating (grew from 1,994,703 bytes at run 6); no new envelopes.
- Watches armed in code per run 6 (same process, no restart since): ai_model_releases, crypto_market_structure, india_tech_regulatory enabled, instant bar 6 each.

## Consumer state — server 1 (Oracle Server 1, host `friday-universe-vnic`, the line's established consumer, probed ~15:39 IST)

- `FRIDAY.service` active/running, MainPID **1222430**, NRestarts 2, ActiveEnterTimestamp Wed 2026-12-02 15:09:20 IST — restarted after the 12th FRIDAY OOM kill (15:09:12 IST, filed in PR #3081, M15 VERIFIED 6148622722). Not restarted by this run. Matches M15's live re-probe exactly.
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 1222430) and in `FRIDAY/.env`. The drain is enabled; nothing was changed by this run.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`: `baseline_done=true`, `offset=1823`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=5`, `held=[]`, `alert_log=8`, `malformed_total=0`. Last delivery 2026-11-29 17:04:45 IST (india_tech_regulatory, RBI "stop switch", posted). **Byte-for-byte the run-6 state.**
- No `INTELX_WATCH_*` env in the FRIDAY process env or `.env` on server 1 (0 names, per run 6; re-verified implicitly by the env grep returning only the `FRIDAY_PROACTIVE_INTELX_WATCH` line) — the INT-060 remote-source wiring is still absent on this consumer; the drainer still uses the local-file source.
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on server 1): 1,823 bytes, mtime 2026-11-23T22:03:11+05:30; drainer offset 1823 == file size (current on the stale copy). The producer holds 11 envelopes (10,509 bytes); the consumer copy predates them — new producer envelopes have not reached this consumer.

## Consumer state — server 3 (FRIDAY-Server, host `friday-server`, second FRIDAY instance, probed ~15:40 IST)

- `FRIDAY.service` active/running, MainPID **326796**, NRestarts 1, ActiveEnterTimestamp Tue 2026-12-01 23:41:00 UTC (05:11 IST Dec 2). A second live FRIDAY instance, distinct from server 1 (different PID namespace, different drainer state). Not restarted by this run.
- **Kill switch OFF here too:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live process env (PID 326796) and in `FRIDAY/.env`.
- **INT-060 remote-source wiring IS present on server 3:** `INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox` and `INTELX_WATCH_API_KEY` set in the live process env (key value redacted in bridge output; not read or used by this run). This contradicts run 6's "wiring absent" finding — that finding was server-1-scoped. The wiring has landed on the FRIDAY-Server instance.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`: `baseline_done=true`, `offset=6571`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=14`, `held=[]`, `alert_log=18`, `malformed_total=0`. Local outbox copy 6,571 bytes, mtime Nov 27 05:04; offset 6571 == file size (current).
- **Last delivery TODAY 2026-12-02 07:01:14 IST, posted** — a quiet-hours digest of a digest-class crypto_market_structure alert ("Binance dusts thousands of bitcoin addresses…", held 00:47 IST, posted 07:01 IST). Digest-class, not instant-class. The server-3 consumer is live and delivering; no instant-class alert has traversed on either consumer.

## Observations (traceability, not hidden)

1. FRIDAY on server 1 restarted again at 15:09:20 IST today (12th OOM kill, MainPID 1222430, NRestarts 2) — the P22-241 P0 stands; the drainer state survived intact and is unchanged since run 6.
2. Producer envelope set is unchanged since 2026-12-01T19:15:58Z — five consecutive runs (3, 4, 5, 6 and this run 2) have now observed the identical 11-envelope digest-only set (md5 `18279aa293478ed9e3d4dcf52ed9bddc` this run). The watch polls are live (state.json still growing) but nothing new crosses the digest threshold, let alone the instant bar of 6.
3. Two FRIDAY consumers now exist with divergent drainer states: server 1 (stale local-file source, last delivery Nov 29) and server 3 (remote-outbox wiring present, digest delivery today 07:01 IST). The fast-lane line's consumer of record has been server 1 since INT-038; which instance is the live delivery path for Surendra is a coordinator call — the evidence above covers both so the next run does not have to rediscover the split.
4. `/health` 503 is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live.

## End-to-end verdict

- No instant-class alert fired, so there is no run-2 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); both consumers are armed (kill switch OFF on both); the server-3 consumer is live and delivering digest alerts via the remote outbox wiring, while the server-1 consumer remains current only on its stale local copy.
- A future run can produce an end-to-end proof only after (a) a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by a drainer, and (b) the coordinator confirms which FRIDAY instance is the delivery path of record. The /health 503 degraded state is a separate fleet follow-up.

## Five states (TASK-P22-184)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~15:35–15:42 IST, both consumers + producer)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse TP2
