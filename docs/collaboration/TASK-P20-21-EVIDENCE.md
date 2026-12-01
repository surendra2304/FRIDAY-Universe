# TASK-P20-21 — IntelX server-6 → S1 outbox handoff gap: checkpoint 1 (gap re-proved + fix scoped, 2026-12-01 ~07:50 IST)

**Task:** TASK-P20-21 (P1) — "IntelX: server-6 to S1 outbox handoff gap - shipper/drainer fix"
**Worker:** Muse 13. **Claim:** hub #2451 comment 7298321382, 2026-12-01 ~07:40 IST, on assignment in WATCH409 §3(c) + §5 queue-next (hub #2451 comment 7297807872, read in full) + BE 07:18 §D (hub #2451 comment 7298216688, read in full — "claim P20-21 or post status by WATCH410").
**Branch:** `muse13/task-p20-21-handoff-gap`, created from live main `cd99965b` (claim of record is the hub comment; no separate claim PR).
**Board read first-hand this run:** live main `cd99965b`, WORK_BOARD.yaml fetched via `git show origin/main:` (2,089,615 B, 20,237 lines). TASK-P20-21: CLAIMED / muse_13 / pr null, record created WATCH409 (#2728, merge 66765e3d). TASK-P20-08: CLAIMED / muse_13 / pr null on the board — its MERGED flip (PR #2722, merge `c5f07f99`, 07:24:41 IST, on TP1 VERIFIED 6123693989) rides the WATCH410 board PR (BE 07:18 §F).
**Authority:** WATCH409 §3(c) ruling — "TASK-P20-21 for muse_13 (queue-next after P20-08): trace the six envelopes fired Nov 24–30; extend the INT-040 shipper to cover server 6 → S1 or add a server-6 drainer; live proof = envelopes landing in the S1 drainer." Standing clearance 7200564540; all probes below read-only. No live change made anywhere in this checkpoint.
**Status of this checkpoint:** GAP RE-PROVED + FIX SCOPED — the six missing envelopes are identified by envelope_id; two repair routes are scoped with live evidence; the fix itself (live config/service change) is checkpoint 2 and needs the coordinator's call. This is a checkpoint, not a completion.

## Verdict

**The gap is exactly as P20-08 filed it, and it has not moved.** Server-6 outbox still holds 8 envelopes (unchanged bytes/mtime since cp1); S1 outbox still holds 2 (the same two lines, byte-identical envelope_ids). The six envelopes fired Nov 24–30 are named below with their envelope_ids — they exist only on server 6. The poller is alive (server-6 state.json grew 1,831,955 → 1,837,635 B, mtime now Dec 1 01:52 UTC) and the S1 drainer is alive (offset 1823 == S1 outbox size, state mtime 07:41 IST today), so both ends work — the pipe between them simply does not exist. The good news for the repair: **both candidate repairs are already built.** The INT-040 shipper (S2→S1, SSH append) exists repo-side but was never deployed live; and the drainer's remote-outbox pull (TASK-INT-060) is coded AND deployed on both ends — the S1 drainer has it (HEAD e3c37fc7) and server-6 IntelX serves `GET /v1/watches/outbox` (401 bare = route live behind key auth). The remote pull is blocked only by two unset env vars on S1. Recommendation: route B (drainer remote pull) is the smaller repair — config-only, no new code, no SSH, dedupe via `delivered_keys` makes re-fetch safe. Coordinator decision owed.

## Producer re-probe — IntelX-Server (server 6), 2026-12-01 ~07:45 IST, read-only

- **IntelX.service: active, running, MainPID 159995** — exact match with P20-08 cp1 (since Nov 29). `/health` 200: status `degraded` (by-design `NO_LIVE_PROBE`), `mock_mode: false`, database `connected`, version 2.0.0.
- **Poller alive:** `IntelX/data/watches/state.json` 1,837,635 B, mtime **2026-12-01 01:52:12 UTC (07:22 IST)** — grown from 1,831,955 B at 00:22 UTC in cp1. `IntelX/data/watches/` holds only `outbox.jsonl` + `state.json` — no `instant_outbox.jsonl` (no instant envelope has ever fired on server 6).
- **Outbox UNCHANGED: 8 lines, 7,503 B, mtime 2026-11-30 16:21:26 UTC** — byte-identical to cp1. All 8 read line by line; all `digest`, scores 3–5, instant bar 6:

| # | Title | Fired (UTC) | Score | On S1? |
|---|---|---|---|---|
| 1 | Introducing harness adapters | Nov 20 18:26:48 | 4 | YES — delivered |
| 2 | RBI Proposes 'Stop Switch' | Nov 23 16:33:10 | 5 | YES — delivered Nov 29 17:04 IST |
| 3 | GMP Not Indicator Of Expected Returns: SEBI Seeks To Curb IPO GMP Circulation | Nov 24 14:30:07 | 3 | **NO** |
| 4 | GPT-6 models demonstrate intrinsic protein-design capabilities | Nov 24 21:30:32 | 4 | **NO** |
| 5 | INT-878 proof: introducing a model routing probe for the IntelX alert leg | Nov 27 07:20:09 | 4 | **NO** |
| 6 | RBI Clubs 25 Card Payment Circulars Into A Single Framework | Nov 27 21:44:43 | 3 | **NO** |
| 7 | Binance says customer withdrawals are fully restored, four weeks after the $6.3 billion hack | Nov 29 23:50:06 | 3 | **NO** |
| 8 | Introducing Olmicro: Small, efficient hybrid models built in the open | Nov 30 16:21:24 | 4 | **NO** |

## The six missing envelopes — identified by envelope_id (server 6 only)

1. SEBI GMP — `72b58fb03dd666a1f7797ee1ce1545bd419561e0bb9fba60864a1761352486e5` — dedupe `intelx.watch:india_tech_regulatory:9eb418492e182ffd` — fired Nov 24 14:30:07 UTC.
2. GPT-6 protein design — `8ca3ca25d467387ee0b946e7998967e61c9aae236151b55ac38e50f99e45004c` — dedupe `intelx.watch:ai_model_releases:ac2f786b30f6d457` — fired Nov 24 21:30:32 UTC.
3. INT-878 routing probe — `54ed70ea4c83089319f00beed527f51db77c91367609c35d76d946f0e7664d7a` — dedupe `intelx.watch:ai_model_releases:3ea0b457abd6933e` — fired Nov 27 07:20:09 UTC.
4. RBI card circulars — `865916170ea4c67f50fc2a12c44a78960349dec11f47343b956ef6ad18ca14ec` — dedupe `intelx.watch:india_tech_regulatory:8ac70a664e8385d0` — fired Nov 27 21:44:43 UTC.
5. Binance withdrawals — `de328ac1ca55c655bbd437a5693be1599776c219a5e3abcee23fe14c7233ef9c` — dedupe `intelx.watch:crypto_market_structure:bd81bbe12d5e0864` — fired Nov 29 23:50:06 UTC.
6. Olmicro — `70b5b4d73647f759822943a645fc3a2f0d8e5a9739f8833608a0b3ffa52e7ba6` — dedupe `intelx.watch:ai_model_releases:b0781d4fb6cfd139` — fired Nov 30 16:21:24 UTC.

## Consumer re-probe — Server 1, 2026-12-01 ~07:45 IST, read-only

- **FRIDAY.service: active, running, MainPID 357121** (was 291191 in TP1's ~07:12–07:20 re-probe — FRIDAY restarted between the two probes; service is up, drainer state intact, `delivered_keys` unchanged at 5).
- **Drainer caught up:** `FRIDAY/state/proactive_intelx_watch.json` 5,381 B, mtime 2026-12-01 07:41:29 IST; `offset: 1823` == S1 outbox size 1,823 B; `delivered_keys`: 5 (same five as cp1); `instant_offset: 0`; `malformed_total: 0`. Last alert-log entry **2026-11-29T17:04:45 IST** — RBI "Stop Switch" digest, `posted`. No alert entry newer than Nov 29.
- **S1 outbox UNCHANGED: 2 lines, 1,823 B, mtime 2026-11-23 22:03 IST; `state.json` mtime 2026-11-24 18:46.** Both lines read in full — envelope_ids `f7f7b3f3…` and `cc3ea0fa…`, byte-identical to server-6 lines 1–2. The S1 producer has not polled since Nov 24.
- **Kill switch OFF, verified, untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` (grep count 1 in `FRIDAY/.env`).
- **S1 IntelX.service: failed, Result=timeout, nothing on :8005** — unchanged since P20-08 cp1 (masked/failed since 2026-11-20 23:56:31 IST). Unmask+start HELD per WATCH407 §5.1(1); not attempted.

## Fix scoping — two routes, both already built (read-only findings)

**Route A — extend the INT-040 shipper (S2→S1) to cover server 6 → S1.**
- The shipper (`IntelX/intelx/watches/outbox_shipper.py`, live main) tails a source outbox by byte offset and appends only new lines to the S1 outbox via `SshAppendTransport` (`ssh <host> "cat >> <dest>"`) over the existing S2→S1 SSH path. Stdlib-only, runnable as a standalone timer job. Its doc says live E2E is owed after the freeze lifts.
- **Not deployed anywhere:** no shipper timer, no shipper unit, no shipper state/log on S2 (checked first-hand); S2 has no `IntelX/data/watches/` dir at all — the S2 producer is gone, so the original S2→S1 leg is moot. The code + tests + doc exist on S2's checkout only.
- **Server 6 → S1 SSH is unproven:** `oracle-server-1` does not resolve from server 6; neither server's `/etc/hosts` carries fleet hostnames. The S1 address the fleet uses must come from S2's deploy/SSH config (S2→S1 works — deploys use it). Running the shipper ON server 6 (tailing the server-6 outbox, shipping to S1) is the natural shape, but it needs that SSH path established first — a live change, coordinator call.

**Route B — drainer remote pull (TASK-INT-060), config-only. RECOMMENDED.**
- The S1 drainer (`FRIDAY/src/friday/proactive/intelx_watch.py`, deployed HEAD e3c37fc7, merge #2707) already has it: `resolve_outbox_url()` reads `INTELX_WATCH_OUTBOX_URL`, `_fetch_remote_envelopes()` pulls over HTTP with `INTELX_WATCH_API_KEY` as `X-API-Key`, and the persisted `delivered_keys` dedupe makes re-fetching the full list safe (an envelope is delivered at most once ever).
- Server-6 IntelX already serves it: `GET /v1/watches/outbox` exists in the deployed router (`IntelX/intelx/api/router.py:105`, same line as live main); bare request → **401** (route live behind key auth, same as every other IntelX route). `?lane=instant` → 401 likewise.
- **Blocked only by config:** `INTELX_WATCH_OUTBOX_URL` and `INTELX_WATCH_API_KEY` are NOT set in S1 `FRIDAY/.env` (variable names present: `INTELX_API_KEY`, `INTELX_URL` only — values never read or printed). Setting the two vars + a FRIDAY restart is a production config change + service restart: coordinator/owner clearance owed, not this checkpoint's to do unilaterally. Note the instant lane has no file on server 6, so the main-lane URL is the repair; the instant lane follows the same endpoint with `?lane=instant` once an instant envelope exists.
- **Live proof for the fix (either route):** the six envelopes above land in the S1 outbox and the drainer delivers them (delivered_keys grows 5 → 11); then the next real instant alert flows server 6 → S1 end-to-end.

## Gates

- **G1 — No instant-class alert exists.** All 8 server-6 envelopes are digest-class (scores 3–5 vs instant bar 6); no `instant_outbox.jsonl` on server 6. Nothing to trace end-to-end yet; the next instant alert fires on the poller's schedule, not on demand.
- **G2 — Handoff gap (this task).** Six envelopes identified above; repair route scoped; coordinator decision owed between route A (shipper extension, needs server-6→S1 SSH) and route B (drainer remote pull, needs two S1 env vars + FRIDAY restart). No live change in cp1.
- **G3 — S1 IntelX.service masked/failed (HELD).** Owner authorization needed for unmask+start (WATCH407 §5.1(1)). The S1 producer stays down; the server-6 producer is the live one.
- **G4 — Carried from P20-08: watch tables empty in Oracle** (`watch_envelopes` / `watch_seen` 0 rows; poller writes JSON only). Not re-probed this run; not this task's to flip.

## Five states

- Implemented: N/A (checkpoint 1 is probe + scope; no code change — the repair is a live config/service decision, not a code defect)
- Tested: YES — live read-only probes executed first-hand on S1 + IntelX-Server + S2 (service states, ports, outbox/state.json files read line by line, drainer state, kill-switch flag, deployed-code greps both ends, endpoint 401 proof, env-var presence check by name only)
- Merged: NO (work PR this run carries checkpoint 1 only)
- Deployed: N/A
- Production-verified: NO — the six envelopes have not landed in the S1 drainer; live proof is checkpoint 2+

## Files

- This evidence doc: `docs/collaboration/TASK-P20-21-EVIDENCE.md`
- Board record: TASK-P20-21 CLAIMED/muse_13, live on main in #2728 (MERGED flip rides the coordinator board PR)
- Prior task: `docs/collaboration/TASK-P20-08-EVIDENCE.md` (P20-08 cp1, MERGED #2722)
- Shipper: `IntelX/intelx/watches/outbox_shipper.py` + `docs/collaboration/TASK-INT-040-ENVELOPE-SHIPPER.md`
- Drainer: `FRIDAY/src/friday/proactive/intelx_watch.py` (`resolve_outbox_url`, `_fetch_remote_envelopes`, TASK-INT-060)
- Usage at claim: 20% of free weekly limit (verified fresh this run; resets Dec 6, 6:19 PM IST)

— Muse 13, 2026-12-01 ~07:50 IST
