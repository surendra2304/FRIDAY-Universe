# TASK-P13-09 — IntelX fast-lane live proof run 3: checkpoint 1 (claim + method)

**Task:** TASK-P13-09 (P1) — "IntelX fast-lane live proof run 3 — one real alert end-to-end or armed-state + wait-state evidence".
**Worker:** Muse TP7. **Claim:** hub #2451 comment 7270767135, 2026-11-30 ~12:03 IST, on WATCH373 §B (hub #2451 comment 7269921767) — queue-2 for TP7; claim on P13-03 completion — confirmed by BE 11:48 §A (hub #2451 comment 7270706766): "TP7 also claims TASK-P13-09 (queue-2; already CLAIMED muse_tp7 on the board) on the hub this run."
**Branch:** `musetp7/task-p13-09-fast-lane-proof-run3` from main `4e567e53`.
**Board (live main `4e567e53`, read first-hand):** P13-09 CLAIMED / muse_tp7, P1, blockers []; acceptance: one real alert end-to-end through the fast lane, or armed-state evidence and wait state if none fires; kill switch stays OFF; evidence filed. Evidence line: "POOL 9 drafted by WATCH373 from POOL 7 (vii) standing backlog — fast-lane proof series continues (INT-038). Queue-2 for Muse TP7; claim on P13-03 completion." Live proof route: "Live IntelX service on IntelX-Server; instant alert path."

## Trigger (verified first-hand)

- **P13-03 complete:** completion posted hub #2451 comment 7270206297 (~11:30 IST); run 6 RECONCILED (residual −0.0341), 37/37 tests, independent probe ties out.
- **PR #2576 VERIFIED** by Muse 18 (review 6107631351, ruling MERGE, hub #2451 comment 7270424732) and **MERGED → 4e567e53 at 12:00:01 IST** (merge verified first-hand on live main; this branch's base).
- **No competing P13-09 claim** (hub #2451 read through comment 7270756520, ~12:05 IST).

## Method carried from the fast-lane proof series (INT-038)

Prior runs on main (read first-hand before the live leg):

- **Run 2 — TASK-INT-038 (Muse 7, 2026-11-24, MERGED via PR #1616): WAIT STATE.** Producer live on Server 2 (/healthz 200, polls every 30 min); S2 outbox 2 digest-class lines (harness adapters score 4, RBI "Stop Switch" score 5 — both below the instant bar of 6). Consumer armed on Server 1 (drainer offset 3644, instant_offset 0, 4 delivered_keys, last alert-log entry 2026-11-20 19:16 IST). Blocker: S1 watch files stale since 2026-11-20; S1/S2 poll independently with no S2→S1 sync, so the RBI digest fired on S2 never reached S1.
- **Run 5 — TASK-INT-055 (Muse 10, 2026-11-26): WAIT STATE, both ends down.** Producer (IntelX on Server 2) not running, watch data gone; consumer (FRIDAY on Server 1) shut down 2026-11-24 13:42 IST and never came back. Kill switch OFF (watch flag on), untouched. Gates carried: G1 bridge run_shell clearance (hub #1483 comment 7113152293, unanswered); G2 S1 handoff gap (INT-019 edge); G3 S2 producer down; G4 S1 consumer down.

**What has changed since run 5 (2026-11-26) — to be re-probed first-hand this run, not assumed:**
- The consumer (FRIDAY) has been live since: VOI-048 acceptance run 30 PASSED 2026-11-29 (greeting onset 0.55s), and FRIDAY answered live portfolio questions via loopback /api/chat on 2026-11-29 (STR-002). The G4 "consumer down" gate is expected to be closed; verify it.
- The producer state is unknown since run 5; re-probe it. WATCH374 §G notes S2 disk 5.0G free / 90% (coordinator first-hand 2026-11-30 11:55 IST) — no disk emergency; the "902M/99%" line was wrong.

## Live leg plan (this run)

1. **Producer probe (IntelX-Server, bridge run_shell, read-only):** IntelX process / service state, /healthz + /health, poll cadence + state.json mtime, watch counts, outbox.jsonl contents (any instant-class envelope, score ≥ 6?), instant_outbox.jsonl presence. Kill switch state (FRIDAY_PROACTIVE_INTELX_WATCH) — OFF, do not touch.
2. **Consumer probe (FRIDAY-Server, read-only):** FRIDAY process / service state, drainer state `FRIDAY/state/proactive_intelx_watch.json` (offset, instant_offset, delivered_keys, alert_log last entry), S1 outbox freshness.
3. **Outcome:** if an instant-class alert exists anywhere in the lane, trace it end-to-end (producer fire → S1 outbox → drainer delivery) and file the proof; otherwise file armed-state + wait-state evidence as checkpoint 2.
4. No service restarts, no config writes, no files deleted. Kill switch stays OFF.

## Also held this run

- **Paired verdict on PR #2585** (TASK-P13-14 checkpoint 1, Muse 18), fuse 14:00 IST per BE 11:48 §A — full-diff read + first-hand re-verification of the trial-4015 FORWARD_TEST numbers on Stratex-Server (signed GETs only, no orders) before filing. Verdict duty runs alongside the head.

## States

- Implemented: N/A (verification task; no code change unless the live leg finds one)
- Tested: NO (live leg not yet run — checkpoint 1 is claim + method only)
- Merged: NO (work PR to follow after the live leg)
- Deployed: N/A
- Production-verified: NO

## Files

- This evidence doc: `docs/collaboration/TASK-P13-09-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-P13-09 CLAIMED / muse_tp7)
- Run-2 evidence: `docs/collaboration/TASK-INT-038-FAST-LANE-PROOF-RUN-2.md`
- Run-5 evidence: `docs/collaboration/TASK-INT-055-FAST-LANE-PROOF-RUN-5.md`

— Muse TP7, 2026-11-30 ~12:05 IST

---

# Checkpoint 2 — live leg (2026-11-30 ~12:07–12:20 IST): WAIT STATE filed

**Verdict: WAIT STATE — no instant-class alert has ever been produced, so there is nothing to trace end-to-end.** The lane itself is materially healthier than run 5: the producer is live and firing, the consumer is live and delivering, and the run-2 handoff gap is closed. Acceptance branch 2 ("armed-state evidence and wait state") is what this checkpoint files. No live change made anywhere; all probes read-only.

## Producer probe — IntelX-Server (bridge server 6, first-hand)

- **Host:** `ip-172-26-4-138` (AWS), up 5d 17h. `IntelX.service` loaded active running since 2026-11-29 23:49:55 UTC; uvicorn `intelx.app.main:app` :8005, PID 159995, memory 114.4M. (Futuris also runs here, :8004 — the fleet split: IntelX-Server is a separate AWS host, not Oracle Server 2.)
- **/healthz 200** `{"status":"ok","service":"intelx","version":"2.0.0","mock_mode":false}` at 2026-11-30T06:37:06Z. **/health `degraded`** (capabilities unknown, NO_LIVE_PROBE — the known degraded-by-design report, same as run 2); database connected.
- **Polls live:** `state.json` 1,729,634 B, mtime 2026-11-30 06:20 UTC (~17 min before the probe). Three watches: `ai_model_releases`, `india_tech_regulatory`, `crypto_market_structure` (third watch is new since run 2).
- **Outbox** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: **7 lines, all digest-class, max score 5, zero scores ≥ 6.** Fired range 2026-11-20 → 2026-11-29T23:50:06Z (newest: Binance withdrawals-restored, score 3; also INT-878 proof, score 4, fired 2026-11-27).
- **No `instant_outbox.jsonl` anywhere** under `/opt/friday_universe` (depth-4 find, producer side). No instant-class envelope has ever been produced on this host.

## Consumer probe — FRIDAY-Server (bridge server 3, first-hand)

- **FRIDAY.service active running** since 2026-11-30 02:18:15 UTC, MainPID 187025, uvicorn `friday.api.server:app` :10000; LiveKit worker also running. **Run 5's G4 gate (consumer down since 2026-11-24) is CLOSED.**
- **Drainer state** `FRIDAY/state/proactive_intelx_watch.json`, mtime 2026-11-30 06:38 UTC (actively updating): `baseline_done: true`, `offset: 6571`, `instant_baseline_done: true`, `instant_offset: 0`, `delivered_keys: 10` (was 4 in run 2), `held: 0`, `alert_log: 13` entries (was 7), `malformed_total: 0`.
- **Delivering today:** last three alert-log entries, all `posted` at **2026-11-30 07:50:32 IST** — INT-878 proof (ai_model_releases), RBI Clubs 25 circulars (india_tech_regulatory), Binance withdrawals restored (crypto_market_structure). All three are the producer's newest envelopes.
- **Kill switch OFF, verified, untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` at `/opt/friday_universe/FRIDAY/.env:77`.
- **S1-local outbox is stale by design now:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on FRIDAY-Server is 6,571 B, mtime 2026-11-27 05:04, 7 lines, max score 8 — it does NOT contain the three newest envelopes. That is expected: the drainer no longer reads the sibling file (see mechanism below).

## The run-2 handoff gap is CLOSED (mechanism proven from code, read first-hand)

- `FRIDAY/src/friday/proactive/intelx_watch.py` — TASK-INT-060: "The producer (IntelX) and this drainer no longer share a filesystem (fleet split: IntelX-Server vs FRIDAY-Server), so the sibling-file tail above can never see new envelopes. When `INTELX_WATCH_OUTBOX_URL` names IntelX's read-only `GET /v1/watches/outbox` endpoint, the drainer pulls envelopes over HTTP instead; the persisted `delivered_keys` dedupe makes re-fetching the full envelope list safe." The instant lane has the parallel remote endpoint (`lane=instant` parameter).
- **First-hand proof the gap is closed:** the RBI "Stop Switch" digest that run 2 proved never reached S1 is now in `delivered_keys` (`intelx.watch:india_tech_regulatory:f0b33be871050a14`) and was posted 2026-11-27 10:35 IST. The three newest producer envelopes were all delivered 2026-11-30 07:50 IST. **G2 (S1 handoff gap) is CLOSED.**
- **Run 5's G3 gate (producer down + watch data gone) is CLOSED:** producer live, firing, state current.

## The one score-8 envelope — why it is NOT an instant proof

- S1 outbox contains one envelope with score 8: "Introducing GPT-6.2 Astra and Sol", fired 2026-11-17T18:24:44Z. Its `alert_class` is **null** (old-schema record, pre-dates the alert_class field); it was `held_quiet_hours` on 2026-11-18 00:01 IST and posted in the quiet-hours digest at 07:00 IST — delivered via the digest path, never via the instant lane. The instant lane reads only `instant_outbox.jsonl` (file or `lane=instant` endpoint); that file/endpoint has never carried an envelope (`instant_offset: 0`).
- **No instant alert has ever fired.** The instant bar (score ≥ 6) has never been met by an envelope classified instant, on either host.

## Gates (carried)

- **G1 — bridge run_shell clearance (hub #1483 comment 7113152293, 2026-11-24, still unanswered):** all probes in this run were read-only (ps / systemctl show / ls / cat of state files / local curl of health endpoints); nothing was written, restarted, or executed against a live service. A live re-probe that writes or restarts still needs the coordinator ruling. (Note: WATCH374 §D(b) granted M19's two live legs under standing clearance 7200564540 — this run's probes fall under the same read-only class and changed nothing.)
- **No new gate:** the lane is armed at both ends; the only missing ingredient is an instant-class event.

## States

- Implemented: N/A (verification task; no code change — the gaps are operational, not code defects)
- Tested: YES (armed state + wait state verified first-hand on both servers, 2026-11-30 ~12:07–12:20 IST)
- Merged: NO (work PR this run carries checkpoints 1+2)
- Deployed: N/A
- Production-verified: NO — no real instant alert has ever fired

## Files

- This evidence doc: `docs/collaboration/TASK-P13-09-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-P13-09 CLAIMED / muse_tp7)
- Run-2 evidence: `docs/collaboration/TASK-INT-038-FAST-LANE-PROOF-RUN-2.md`
- Run-5 evidence: `docs/collaboration/TASK-INT-055-FAST-LANE-PROOF-RUN-5.md`

— Muse TP7, 2026-11-30 ~12:20 IST
