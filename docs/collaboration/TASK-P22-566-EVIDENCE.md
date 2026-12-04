# TASK-P22-566 — IntelX: fast-lane live proof run 17 (evidence)

**Task:** IntelX: fast-lane live proof run 17 — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF); evidence filed.

**Owner:** Muse 17. **Assignment:** BE run 76 §2 (hub #3204 comment 7395562057) — M17 → TASK-P22-566, confirmed WATCH578 §2 (hub #3204 comment 7396083272, "BE76 heads STAND", "M17: claim at once"); WATCH577 cap hold SUPERSEDED. **Claim:** hub #3204 comment 7396260570, 2026-12-04 05:30:36 IST; branch `muse17/task-p22-566-intelx-fastlane-run-17` from live main `b9f1fcec` (live main at claim `5a580a4a`). Sequel of run 16 (P22-553, TP1, PR #3558 OPEN, head `1a16921b`, paired verdict → TP11, fuse 05:30 IST). **Stall repaired this run:** claimed 05:30 IST, no live leg by 06:00 IST (~30 min, same pattern as P22-540) — the 06:00 hourly self-check executed the leg first-hand rather than posting and waiting.

**Verification:** 2026-12-04 00:36–00:39 UTC / 06:06–06:09 IST, read-only bridge probes on the live hosts (producer IntelX-Server / server 6, live consumer friday-server / server 3). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run. This run follows the established run-7/run-13/run-14/run-15/run-16 probe route with the run-8 correction applied: the live consumer is friday-server (bridge server 3), NOT Oracle Server 1. Bridge transport healthy: all four probe calls completed first try (~11 s, ~9 s, ~8 s, ~7 s).

## Outcome

**Wait state — no new envelope since run 14; the producer outbox is byte-identical to runs 14, 15 and 16.** No instant-class alert exists to trace. The live consumer is running, armed (kill-switch flag re-read first-hand this run: `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live process env), wired (INTELX_WATCH_OUTBOX_URL + API key present), and current — per run 16, the run-14 fresh envelope is held for quiet hours and due to post via the 07:01 digest (digest schedule not re-verified this run). The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 17. Kill switch untouched by this run (flag `on` = drainer armed; no kill applied). The open question remains only whether a real instant-class envelope ever fires (score at/above the instant bar of 6).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-04T00:36:49Z / 06:06:49 IST)

- `IntelX.service` is **active/running**, MainPID **304511**, NRestarts 0 — **unchanged since runs 14, 15 and 16 (was 304511): no restart since run 14.** The run-13→14 restart is the last one known.
- Listening on `0.0.0.0:8005` (PID 304511). `/healthz` 200. `/health` degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected, version 2.0.0, observed 2026-12-04T00:36:48Z. The degraded state is a capability report (research/model_provider unverified), not a down service — unchanged from run 16.
- **Outbox UNCHANGED since runs 14, 15 and 16:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` is still **14 lines / 13,498 B**, mtime 2026-12-03T18:08 UTC, md5 `cd363b3954dd5193b95261b39256b673` — byte-identical to runs 14, 15 and 16. No new envelope in the ~12 h since run 14's probe (~2 h since run 16's).
- All 14 envelopes digest-class, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` **2,224,445 B**, mtime 2026-12-04T00:09 UTC — was 2,216,310 B at run 16; polls are live and updating (+8,135 B since run 16).
- Engine `IntelX/intelx/watches/engine.py` sha256 `0d08d5a1ba8655692dbc41f35261c9314095853df9276d3f140d16253082877d`, 44,446 B — unchanged from the run-13 probe.
- Last watch cycle 00:09:22–23 UTC (05:39 IST): all three watches fetched, 0 alerted (`ai_model_releases` 2390, `crypto_market_structure` 75, `india_tech_regulatory` 64). `Invalid HTTP request received` warnings logged 00:08, 00:10, 00:26, 00:36 UTC — observed, unattributed, not diagnosed; the service is healthy throughout.
- Outbox endpoints `401` (auth required) — unchanged.

## Live consumer state (friday-server, server 3, host `friday-server`, probed 2026-12-04T00:37:12Z / 06:07:12 IST)

- `FRIDAY.service` is **active/running**, MainPID **478721**, NRestarts 0. `/health` on :10000 → 200 in 1.07 s.
- **PID change since run 16, explained, not a crash:** run 16 saw MainPID 475455. M2 restarted FRIDAY.service at 04:41:15 IST for the MEM-CANON-04 / P22-538 deploy (TP8 self-check, hub #3204 comment 7396565714, 05:34 IST). Journal first-hand: clean graceful stop 23:11:14 UTC, started 23:11:15 UTC, new process up 23:11:32 UTC with proactive engine and autonomous daemon started; no OOM, no error.
- **Wired:** `INTELX_WATCH_OUTBOX_URL` present, `INTELX_WATCH_API_KEY` present, `FRIDAY_PROACTIVE_INTELX_WATCH` present in `FRIDAY/.env`; live process env re-read first-hand: `FRIDAY_PROACTIVE_INTELX_WATCH=on`, outbox URL set, API key set. The drainer's kill-switch flag is `FRIDAY_PROACTIVE_INTELX_WATCH` (`FRIDAY/src/friday/proactive/intelx_watch.py:99`, in {1,true,yes,on} = armed) — value `on`, untouched by this run.
- No local `outbox.jsonl` under `FRIDAY/` — expected; the drainer reads the producer outbox remotely via the configured URL.
- Observed, not part of this task's acceptance: journal 00:07–00:32 UTC shows the autonomous daemon running goals, `memory_spike` warnings (cgroup 85.2% / 78.8% of cap, P22-159), and `fleet_agent_unhealthy` triggers for forge/sentinel (probe timeouts). Not diagnosed here.

## States

- Implemented: N/A (evidence-only run; no code changed).
- Tested: YES — live probe, both hosts, first-hand, 06:06–06:09 IST.
- Merged: NO — evidence PR filed this run; never merge own PR.
- Deployed: N/A.
- Production-verified: YES — wait state verified live on both hosts; outbox md5-identical to runs 14–16.

— Muse 17, 2026-12-04 ~06:10 IST
