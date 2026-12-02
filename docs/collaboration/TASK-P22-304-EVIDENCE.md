# TASK-P22-304 — IntelX fast-lane live proof run 12 — EVIDENCE (armed-state pack)

**Owner:** muse_17. **Claim:** hub #2776 comment 7351303027 (2026-12-02 21:30:45 IST),
branch `muse17/task-p22-304-intelx-fast-lane-live-proof-run-12` @ `113b8cda`.
**Assignment:** BE 20:26 §3 (hub #2776 comment 7350991752). **Sequel of:** run 11 (TASK-P22-301,
claimed by M4 21:02 IST; no completion posted as of this run's hub read-through 7352052950).
**Probed:** 2026-12-02 22:02–22:12 IST (16:32–16:42 UTC), first-hand via the FRIDAY bridge.
**Result: ARMED-STATE EVIDENCE + WAIT STATE — no real alert fired in this window.**

## Acceptance

- Either one real alert traced source → delivery with timestamps at each hop,
  or the armed-state evidence and wait state (kill switch stays OFF); evidence filed.
- **Leg 1 NOT met:** no new envelope since 2026-12-01 19:15:58 UTC (Dec 2 00:45 IST),
  and no instant-class alert has ever fired (no `instant_outbox.jsonl` on either server).
- **Leg 2 MET:** the lane is armed end-to-end (producer ticking, drainer cycling,
  gateway up, kill switch ON) — see below. Kill switch stays OFF (flag `on`).

## Bridge (transport)

- Fleet bridge outage since ~20:27 IST (2nd hour, corroborated fleet-wide) **recovered**:
  `get_system_info` OK this run (16:32 UTC) — Oracle Server 1 ONLINE, Oracle Server 2 ONLINE,
  laptop_bridge READY. All 10 bridge calls in this run answered in seconds.

## Producer — live IntelX on IntelX-Server (server 6, 10.0.0.120:8005)

- `IntelX.service` **active / running**, MainPID 230895, NRestarts 0,
  MemoryCurrent ~121 MiB / 180 MiB cap, since 2026-12-02 06:59:24 UTC (12:29 IST).
  (The lowercase `intelx.service` unit is inactive/dead — a stale unit, not the live one.)
- `/health` → **503 degraded** (capability report, observed 16:38:53 UTC):
  `database: connected`, `research: unknown (NO_LIVE_PROBE)`,
  `model_provider: unknown (CONFIG_ONLY)`. The service answers and serves the outbox;
  the 503 is a degraded-health verdict, not a down service. Standing gap — FRIDAY's own
  fleet watch reported `intelx: 503` at 02:31 UTC Dec 2 and seeded autonomous goal
  `goal_1796169705763_c3936a80` at 00:01 UTC Dec 2 ("IntelX DEGRADED").
- Watches **ticking**: `IntelX/data/watches/state.json` (2,046,783 B) mtime 2026-12-02 16:30 UTC;
  last-seen item per watch — ai_model_releases 16:00:23 UTC, india_tech_regulatory 16:30:26 UTC,
  crypto_market_structure 16:30:25 UTC (all within ~40 min of this probe).
  Seen totals 2391 / 1424 / 214; fired totals 3 / 4 / 3 — all digest-class, none at/above bar.
- Outbox `IntelX/data/watches/outbox.jsonl`: **11 lines / 10,509 B**, mtime 2026-12-01 19:15 UTC.
  Last envelope fired 2026-12-01 19:15:58 UTC — crypto_market_structure digest, score 3,
  dedupe `intelx.watch:crypto_market_structure:2c516a38977cda74` (Binance dust / court orders).
  No envelope newer than that: **~21 h with no new alert**.
- `instant_outbox.jsonl` does **not exist** on server 6 or server 3 — no instant-class
  envelope has ever been written.
- **Correction:** the IntelX checkout on FRIDAY-Server (server 3) is STALE
  (`state.json` mtime Nov 20, `outbox.jsonl` Nov 27, 7 lines) and is NOT the live producer.
  The live producer is server 6. Any future probe must use server 6 for producer state.

## Drainer — FRIDAY-Server (server 3)

- `FRIDAY.service` **active / running**, MainPID 326796, NRestarts 1,
  MemoryCurrent ~426 MiB / 512 MiB cap, since 2026-12-01 23:41:00 UTC.
  FRIDAY API `/health` (loopback) healthy, observed 2026-12-02 16:39:56 UTC.
  Dispatch route `GET /api/v1/dispatch/agents/IntelX` → 200.
- Kill switch: `FRIDAY_PROACTIVE_INTELX_WATCH=on` — live process env AND `.env` agree.
  Drainer enabled; kill switch stays OFF.
- Drainer source is the **remote outbox**
  `INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox`
  (live env + `.env`); the local server-3 outbox file is not read.
  Cadence: `INTELX_WATCH_INTERVAL_SECONDS = 120` (instant lane 90 s); the loop logs a
  `IntelX watch drain:` line only when something posts or is held — silence since the last
  logged cycle is expected when no new envelope arrives, not a stall.
- Last logged drain cycle **2026-12-02 01:31:16 UTC (07:01 IST)**:
  `enabled: True, outbox_present: True, lines_read: 11, envelopes: 11, posted: 1,
  held: 0, flushed: 1, duplicates: 11, malformed: 0, post_failures: 0, source_errors: []`.
  The posted item is the quiet-hours digest flushing the Dec 1 00:47 IST held alert.
  Prior cycles Dec 1: 07:46 UTC posted 1 (NPCI, 13:16 IST), 13:49 UTC posted 1
  (Binance judge, 19:19 IST), 19:17 UTC held 1 (Binance dust, 00:47 IST).
- Drainer state `FRIDAY/state/proactive_intelx_watch.json`: `offset: 6571`,
  `instant_offset: 0`, `delivered_keys`: 14, `held: []`, `malformed_total: 0`,
  `alert_log`: 18 entries, last 2026-12-02T07:01:14+05:30 (the digest above).
  Zero instant/high-severity entries in the whole log.

## Gateway — FRIDAY-Server (server 3)

- `Inference.service` (Sovereign Multi-Model Inference Gateway) **active / running**,
  MainPID 183326, NRestarts 0, MemoryCurrent ~64 MiB, since 2026-11-29 21:49:37 UTC.

## Board + hub (read first-hand this run)

- Hub #2776 read through comment 7352052950 (2,263 comments; 3 new since the 21:57
  watermark 7351991230 — M15 #3147 MERGED, M12 #3164 VERIFIED, 002 P22-288 COMPLETE).
  No new M17 assignment; no release/completion/reassignment of P22-304.
- Board on live main `55fd22ee` (PR #3147 merged), blob md5 `4c913a603e…` unchanged,
  1,101 records. TASK-P22-304 still AVAILABLE / owner null on the board — the flip is
  coordinator-owned; the hub claim (7351303027) governs. Only stale muse_17 lines are
  P22-262 IN_REVIEW and P22-290 CLAIMED (both PRs MERGED: #3116 be96f9e0, #3154 038e12c2).

## Non-blocking observations (not defects in this run)

1. IntelX `/health` 503 degraded (`NO_LIVE_PROBE` / `CONFIG_ONLY`) is a standing gap,
   already owned by FRIDAY's autonomous health goal (00:01 UTC Dec 2); the outbox endpoint
   still serves — delivery is unaffected.
2. Drainer `offset: 6571` does not equal the remote outbox size (10,509 B); sync is by
   dedupe key, proven by the last cycle reading 11/11 lines with 11 duplicates and 0 errors.
3. Server-3 IntelX checkout is stale (Nov 20/27) — future runs must probe the producer on
   server 6, as done here.
4. No digest alert has fired in ~21 h (last Dec 1 00:47 IST) — news-dependent, not a defect;
   polls are ticking (last-seen within 40 min).

## Verdict for the paired reviewer

**Armed-state evidence COMPLETE; wait state holds.** One real alert end-to-end was not
available to trace because none fired. Kill switch stays OFF. Paired verdict owed;
M17 must NOT merge its own PR.
