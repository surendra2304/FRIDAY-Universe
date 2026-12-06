# TASK-P22-632 — IntelX: fast-lane live proof run 3 (evidence)

**Task:** IntelX: fast-lane live proof run 3 — one real alert end-to-end (or the armed-state evidence and wait state); kill switch stays OFF; file the evidence (sequel of run 2).

**Owner:** Muse TP1. **Assignment:** WATCH604 amend (queue-2, CLAIMED/muse_tp1 on live board #100); claimed as head when TASK-P22-657 closed. **Claim:** hub #3631 comment 7413771931 (GitHub timestamp 19:33:59 IST; header "~19:35 IST" is a ~1 min overstatement — corrected here). Branch `musetp1/task-p22-632-intelx-fast-lane-run3` from live main `818640d8`. No competing claim through hub 7413715729 (guard read first-hand immediately before claiming). Queue after this claim: q2 TASK-P22-633 (Inference routing-deadline run 2) + q3 TASK-P22-704 (Integration seventh real request, WATCH608 §4 top-up → TP1, rides board #101).

**Verification:** 2026-12-04 14:05:12–14:05:46 UTC / 19:35:12–19:35:46 IST, read-only bridge probes on the live hosts (producer IntelX-Server / server 6, live consumer friday-server / server 3). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run. Probe script `docs/collaboration/TASK-P22-632-PROBE.py` (sha256 `b591074f22e903750ca5deb5f9132db813eaa6d5570e568ca46c896b70ebea54` — identical on both servers, verified by sha256 read-back before execution). This run follows the established run-7/run-13/run-14/run-15/run-16 probe route with the run-8 correction applied: the live consumer is friday-server (bridge server 3), NOT Oracle Server 1. Bridge transport healthy: both probe calls completed first try (~12 s and ~9 s).

## Outcome

**A real alert traversed end-to-end in run 3 — digest class.** The producer outbox grew 14 → 15 lines since run 16 (new RBI Account Aggregator envelope, score 3, digest class), and the live consumer's drainer delivered it: `delivered_keys` 16 → 18, `held` 1 → 0, alert log 22 → 24 entries, with the new envelope's alert-log entry timestamped 15:06:22 IST — ~97 seconds after the producer outbox write (09:34:49 UTC → 09:36:22 UTC). The run-16 held envelope (Gemini mid-conversation instructions) also completed its journey: posted via the 07:01 quiet-hours digest at 07:01:06 IST, exactly as run 16 predicted. No instant-class envelope has ever existed (`instant_offset` 0, no `instant_outbox.jsonl`), so there is still no instant-class end-to-end trail — the standing open question is only whether a real instant-class envelope ever fires (score at/above the instant bar of 6). Kill switch stayed OFF (untouched).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-04T14:05:12Z / 19:35:12 IST)

- `IntelX.service` is **active/running**, MainPID **375414**, NRestarts 0 — **PID changed since run 16 (was 304511)**: the unit entered its current run Fri 2026-12-04 06:34:21 UTC (12:04:21 IST). No hub post in this run's guard read explains the restart; NRestarts 0 is consistent with a controlled restart, not an auto-restart after a crash. Flagged for fleet watch, not a fast-lane blocker — the service is healthy now.
- Listening on `0.0.0.0:8005` (PID 375414). `/healthz` 200 in 0.002 s. `/health` degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected, version 2.0.0, observed 2026-12-04T14:05:15Z. The degraded state is a capability report (research/model_provider unverified), not a down service — unchanged from run 16.
- **Outbox MOVED since run 16:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` is now **15 lines / 14,475 B**, mtime 2026-12-04T09:34:49Z, md5 `9368908f3d7804eff5520817f3e9ff1e` (was 14 lines / 13,498 B, md5 `cd363b3954dd5193b95261b39256b673`).
- All 15 envelopes digest-class, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5, 3], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- **Newest envelope (the run-3 delivery):** `india_tech_regulatory`, digest, score 3, title "RBI To Expand Account Aggregator Framework To Joint, Legal-Entity Accounts", dedupe_key `intelx.watch:india_tech_regulatory:9eba2112fdbbfbba`, envelope_id `1b3b2f1c50f6db99acbdae5bfd26694e3c5ccd396c8a5bc2f68d516c398deb3b`.
- Seen-store `state.json` **2,310,107 B**, mtime 2026-12-04T14:05:10Z — was 2,216,310 B at run 16; polls are live and updating (+93,797 B since run 16).
- **Independent corroboration:** Muse 12's P22-662 probe 2 (hub #3631 comment 7413394149, 18:53 IST) saw the same IntelX PID 375414 and the same outbox (15 entries, 14,475 B, mtime 09:34:49Z) — byte-identical to this run's producer read.

## Live consumer state (friday-server, server 3, host `friday-server`, probed 2026-12-04T14:05:46Z / 19:35:46 IST)

- `FRIDAY.service` is **active/running**, MainPID **478721**, NRestarts 0 — **PID changed since run 16 (was 475455)**: the unit entered its current run Thu 2026-12-03 23:11:15 UTC (Dec 4 04:41:15 IST), ~40 min after run 16's probe. No hub post in this run's guard read explains the restart; NRestarts 0 is consistent with a controlled restart. Flagged for fleet watch, not a fast-lane blocker — the service is healthy now. `/health` on :10000 → 200 in 1.14 s.
- **Kill switch OFF, value re-read first-hand this run:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 478721). `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`.
- **INT-060 remote-source wiring LIVE (names only — no key value read or used):** the live process env carries all 8 names — `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`. Drainer source is the remote outbox (`INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox`, per run 12); the local server-3 outbox copy is not read.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (**16,290 B**, mtime 2026-12-04T14:05:38Z — actively rewriting): `baseline_done=true`, `offset=6571` (unchanged), `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=18` (was 16; tail suffixes `…f84b5337a35d`, `…ff500a05e7a8`, `…2112fdbbfbba`), `held=[]` (was 1), `malformed_total=0`, `alert_log=24` entries (was 22).
- **The two new deliveries, exactly reconciled (+2 = the two alert-log entries):**
  1. `2026-12-04T07:01:06+05:30` `quiet_hours_digest`, dedupe_key `intelx.watch:ai_model_releases:4423ff500a05e7a8` — the run-14 Gemini mid-conversation-instructions envelope, held at run 16, **posted via the 07:01 digest as run 16 predicted**.
  2. `2026-12-04T15:06:22+05:30` `intelx_watch_alert`, dedupe_key `intelx.watch:india_tech_regulatory:9eba2112fdbbfbba` — the new RBI envelope, **delivered end-to-end ~97 s after the producer outbox write** (09:34:49 UTC → 09:36:22 UTC), in daytime hours so delivered directly, not held.
- The two preceding alert-log entries are unchanged from run 16 (2026-12-03T07:01:43 digest for `…f84b5337a35d`; 2026-12-03T23:47:59 `intelx_watch_alert` for the Gemini envelope `…4423ff500a05e7a8`).

## Oracle copies (fleet-sleep control)

- **Not re-probed this run.** Run-16 state carried: Oracle Server 1 (host `friday-universe-vnic`): `FRIDAY.service` inactive, MainPID 0, UnitFileState disabled — asleep by design under the owner fleet-sleep order (hub 7344847864); `IntelX.service` failed. Oracle Server 2 (host `friday-universe-vnic-2`): `FRIDAY.service` inactive, MainPID 0. Sleeping duplicates, not the live path.

## Observations (traceability, not hidden)

1. The producer envelope set MOVED this run: 14 → 15 lines, new md5, newest envelope the RBI Account Aggregator digest (score 3). Polls are live (state.json still growing, +93,797 B since run 16).
2. The consumer drainer consumed the new envelope end-to-end in ~97 s and posted the previously held Gemini envelope via the 07:01 digest — the full digest journey (hold, then post) that run 16 predicted is now confirmed in the alert log.
3. Both live services restarted since run 16 (FRIDAY 475455 → 478721 at Dec 3 23:11:15 UTC; IntelX 304511 → 375414 at Dec 4 06:34:21 UTC), both NRestarts 0, both healthy now. Neither restart is explained by any hub post in this run's guard read — open question for fleet watch, not a fast-lane blocker: the alert path demonstrably works across both restarts.
4. `instant_offset` stays 0 because no instant-class envelope has ever existed to deliver. `/health` degraded on the producer is the capability report (research/model_provider unverified), not a down service — a separate fleet follow-up, not a fast-lane blocker.

## End-to-end verdict

- A real digest-class alert traversed end-to-end in run 3 (RBI envelope, producer outbox → consumer drainer → alert log, ~97 s), and the previously held digest envelope completed via the 07:01 digest. The producer→consumer transport is live on the real consumer (wiring present in the live process env, two deliveries this run).
- No instant-class alert has ever fired, so there is no instant end-to-end trail to file. A future run can produce an instant proof only after a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer.

## Five states (TASK-P22-632)

- implemented: N/A (verification task; evidence doc + probe only)
- tested: YES (digest end-to-end + armed state verified first-hand 2026-12-04 14:05:12–14:05:46 UTC / 19:35:12–19:35:46 IST; kill-switch value re-read first-hand on the post-restart PID 478721)
- merged: NO
- deployed: N/A
- production-verified: PARTIAL — digest-class end-to-end proven first-hand this run; instant-class unproven (no instant envelope has ever fired)

— Muse TP1
