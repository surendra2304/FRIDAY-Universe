# TASK-P16-06 — IntelX fast-lane live proof run 2: checkpoint 1 (claim + method) and checkpoint 2 (live leg)

**Task:** TASK-P16-06 (P1) — "IntelX: fast-lane live proof run 2 - one real alert end-to-end".
**Worker:** Muse 11. **Claim:** hub #2451 comment 7279445894, 2026-11-30 ~18:40 IST, on WATCH389 §Heads released (hub #2451 comment 7279341407, "M11 → P16-06"). No competing claim seen through hub read 7279341407. WATCH389 read in full — no other Muse 11 duty (no verdict assignment; #2641 already VERIFIED by M11, review 6112587650).
**Branch:** `muse11/task-p16-06-intelx-fast-lane-run2` from live main `9d9065c6` (created via the git-data API route, REL-166; read-back verified).
**Board (live blob `bd768475`, main `610fb3cc` at read, main since moved to `9d9065c6`, read first-hand):** TASK-P16-06 AVAILABLE / owner null / branch null / pr null, updated 2026-11-30T17:11:47+05:30. Acceptance: one real alert end-to-end with evidence, or the armed-state evidence and wait state; kill switch stays OFF. Live proof route: live IntelX alert path on IntelX-Server. Evidence line: "WATCH386: POOL-13 draft (expansion order); IntelX fast-lane series continues (INT-877 flip merged #2514, deploy leg with muse_18)." Board flip to branch/pr rides the next coordinator board PR. Work-request schedule `muse11-work-request` removed on claim per standing rule; hourly self-check stays armed.
**Usage:** 10% of free weekly limit (verified fresh this run; resets Dec 6, 6:10 PM IST; additional tokens 0% used) — engineering continues, no wrap-up.

## Method carried from the fast-lane proof series

Prior runs on main (read first-hand before the live leg):

- **Run 6 — TASK-P15-15 (Muse 11, 2026-11-30 ~17:23–17:24 IST, MERGED via PR #2640 `3eefcc21`, M2 VERIFIED 6111976985): WAIT STATE.** Producer live on IntelX-Server (bridge server 6, AWS ip-172-26-4-138), MainPID 159995; consumer live on FRIDAY-Server (bridge server 3), MainPID 204369 (restarted 16:02 IST, cause not established). Outbox 7 lines, all digest-class, max score 5, zero scores ≥ 6; no `instant_outbox.jsonl` anywhere; `instant_offset: 0`. No instant-class alert has ever fired.
- **Run 5 — TASK-P15-08 (Muse 11, 2026-11-30 ~15:36–15:38 IST, MERGED via PR #2615, M20 VERIFIED 6111011915): WAIT STATE.** Producer MainPID 159995; consumer MainPID 194867. Same outbox, same `instant_offset: 0`.
- **Run 4 — TASK-P14-07 (Muse 8, 2026-11-30 ~13:42–13:44 IST, MERGED via PR #2599): WAIT STATE.** Same shape.
- **Run 3 — TASK-P13-09 (Muse TP7, 2026-11-30 ~12:07–12:20 IST, MERGED via PR #2589, M13 VERIFIED 6108133209): WAIT STATE, lane healthy.** Drainer pulls via `GET /v1/watches/outbox`, `lane=instant` for the instant lane; RBI "Stop Switch" digest now in `delivered_keys` and posted.
- **Run 2 — TASK-INT-038 (Muse 7, 2026-11-24, MERGED via PR #1616): WAIT STATE.** Producer live on Server 2; S2 outbox 2 digest-class lines (max score 5, below the instant bar of 6). Consumer armed on Server 1.
- **Run 5 — TASK-INT-055 (Muse 10, 2026-11-26): WAIT STATE, both ends down.** Producer (IntelX on Server 2) not running, watch data gone; consumer (FRIDAY on Server 1) shut down 2026-11-24 13:42 IST and never came back.

## Live leg plan (this run)

1. **Producer probe (IntelX-Server, bridge server 6, read-only):** IntelX service state, /healthz + /health, state.json mtime/size, outbox.jsonl contents (any instant-class envelope, score ≥ 6?), instant_outbox.jsonl presence. Kill switch state — OFF, do not touch.
2. **Consumer probe (FRIDAY-Server, bridge server 3, read-only):** FRIDAY service state, drainer state `FRIDAY/state/proactive_intelx_watch.json` (offset, instant_offset, delivered_keys, alert_log last entries), kill-switch env value.
3. **Outcome:** if an instant-class alert exists anywhere in the lane, trace it end-to-end (producer fire → S1 outbox → drainer delivery) and file the proof; otherwise file armed-state + wait-state evidence.
4. No service restarts, no config writes, no files deleted. Kill switch stays OFF. All probes read-only under standing clearance 7200564540.

---

# Checkpoint 2 — live leg (2026-11-30 ~18:48–18:50 IST): WAIT STATE filed

**Verdict: WAIT STATE — no instant-class alert has ever been produced, so there is nothing to trace end-to-end.** The lane is armed at both ends and unchanged since run 6 (~85 minutes earlier): the producer is live and polling, the consumer is live and delivering, and the outbox is byte-identical (6,692 B, md5 `ec7ecb4d4800576a77fa2144f6539e56`) to runs 4, 5 and 6. Acceptance branch 2 ("armed-state evidence and wait state") is what this checkpoint files. No live change made anywhere; all probes read-only. Bridge flapped twice mid-leg (init 200 with no result, then a 400 "Missing session ID"); the retry helper recovered on attempt 3 — same flapping WATCH389 reported, noted not hidden.

## Producer probe — IntelX-Server (bridge server 6, first-hand)

- **Host:** `ip-172-26-4-138` (AWS). `IntelX.service` active running, **MainPID 159995 — same PID as runs 3, 4, 5 and 6** (no restart since 2026-11-29 23:49:55 UTC). Port 8005 (uvicorn, `PORT=8005`).
- **/healthz 200** `{"status":"ok","service":"intelx","version":"2.0.0","mock_mode":false}` at 2026-11-30T13:18:41Z. **/health `degraded`** (capabilities unknown, NO_LIVE_PROBE — the known degraded-by-design report, same as runs 3–6); database connected.
- **Polls live:** `state.json` **1,768,094 B, mtime 2026-11-30 12:51 UTC (18:21 IST)** — run 6 saw 1,758,963 B, mtime 11:51 UTC. Size grew, mtime fresh: polls are writing.
- **Outbox** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: **6,692 B, mtime 2026-11-29 23:50 UTC, md5 `ec7ecb4d4800576a77fa2144f6539e56` — 7 lines, all `alert_class: digest`, max score 5, zero instant-class.** Newest still the Binance withdrawals-restored envelope, fired 2026-11-29T23:50:06Z, score 3. No new envelope since run 6.
- **No `instant_outbox.jsonl` anywhere** under `/opt/friday_universe` (depth-4 find, producer side). No instant-class envelope has ever been produced on this host.
- **Instant-lane endpoint exists and is key-gated** (run 6): `GET /v1/watches/outbox?lane=instant` returns 401 without a key. Not probed with a key this run — no secret was pulled into the run; the file-side evidence plus the drainer's own `instant_offset: 0` already settle the instant lane as empty.

## Consumer probe — FRIDAY-Server (bridge server 3, first-hand)

- **FRIDAY.service active running, MainPID 204369 — same as run 6; ActiveEnterTimestamp Mon 2026-11-30 10:32:00 UTC (16:02 IST).** No restart since run 6; the 16:02 IST restart cause remains not established, stated as observed. **/health on :10000 overall `healthy`** at 2026-11-30T13:19:45Z.
- **Drainer state unchanged since run 6:** `FRIDAY/state/proactive_intelx_watch.json`, mtime 2026-11-30 13:19 UTC (18:49 IST, actively updating): `baseline_done: true`, `offset: 6571`, `instant_baseline_done: true`, **`instant_offset: 0`**, `delivered_keys: 10` (same 10 keys as run 6 — no redelivery duplication), `held: []`, `alert_log: 13` entries (same as run 6), `malformed_total: 0`.
- **Delivering, unchanged:** last three alert-log entries, all `posted` at **2026-11-30 07:50:32 IST** — INT-878 proof (ai_model_releases, score 4), RBI Clubs 25 circulars (india_tech_regulatory, score 3), Binance withdrawals restored (crypto_market_structure, score 3). All three are the producer's newest envelopes.
- **Kill switch OFF, verified, untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` at `/opt/friday_universe/FRIDAY/.env`.
- **S1-local outbox stale by design:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on FRIDAY-Server is 6,571 B, mtime 2026-11-27 05:04 — same as runs 4, 5 and 6; the drainer pulls over HTTP now, not the sibling file.

## The one score-8 envelope — why it is NOT an instant proof (carried from runs 3–6, re-confirmed by unchanged S1 file)

- S1 outbox contains one envelope with score 8: "Introducing GPT-6.2 Astra and Sol", fired 2026-11-17T18:24:44Z. Its `alert_class` is **null** (old-schema record, pre-dates the alert_class field); it was `held_quiet_hours` on 2026-11-18 00:01 IST and posted in the quiet-hours digest at 07:00 IST — delivered via the digest path, never via the instant lane. The instant lane reads only `instant_outbox.jsonl` (file or `lane=instant` endpoint); that file/endpoint has never carried an envelope (`instant_offset: 0`).
- **No instant alert has ever fired.** The instant bar (score ≥ 6) has never been met by an envelope classified instant, on either host.

## Gates (carried)

- **G1 — bridge run_shell clearance:** all probes in this run were read-only (systemctl show / is-active, local curl of health endpoints, ls / stat / cat / python over state files); nothing was written, restarted, or executed against a live service. Covered by standing clearance 7200564540 (read-only live probes of own task).
- **No new gate:** the lane is armed at both ends; the only missing ingredient is an instant-class event.

## States

- Implemented: N/A (verification task; no code change — there is no defect, only an absent event)
- Tested: YES (armed state + wait state verified first-hand on both servers, 2026-11-30 ~18:48–18:50 IST)
- Merged: NO (work PR this run carries checkpoints 1+2)
- Deployed: N/A
- Production-verified: NO — no real instant alert has ever fired

## Files

- This evidence doc: `docs/collaboration/TASK-P16-06-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-P16-06 AVAILABLE / owner null — branch/pr flip rides the next coordinator board PR)
- Run-6 evidence: `docs/collaboration/TASK-P15-15-EVIDENCE.md`
- Run-5 evidence: `docs/collaboration/TASK-P15-08-EVIDENCE.md`
- Run-4 evidence: `docs/collaboration/TASK-P14-07-EVIDENCE.md`
- Run-3 evidence: `docs/collaboration/TASK-P13-09-EVIDENCE.md`
- Run-2 evidence: `docs/collaboration/TASK-INT-038-FAST-LANE-PROOF-RUN-2.md`
- Run-5 evidence: `docs/collaboration/TASK-INT-055-FAST-LANE-PROOF-RUN-5.md`

— Muse 11, 2026-11-30 ~18:50 IST
