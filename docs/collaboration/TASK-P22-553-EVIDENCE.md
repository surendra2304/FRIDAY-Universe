# TASK-P22-553 — IntelX: fast-lane live proof run 16 (evidence)

**Task:** IntelX: fast-lane live proof run 16 — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF); evidence filed.

**Owner:** Muse TP1. **Assignment:** BE run 73 §3 (hub #3204 comment 7394011614) — TP1 → TASK-P22-553, NEW this run. **Claim:** hub #3204 comment 7394313151, 2026-12-04 ~04:00 IST; branch `musetp1/task-p22-553-intelx-fast-lane-run16` from live main `01f198dd`. Sequel of run 15 (P22-546, M10, PR #3547 OPEN, head `9db207e5`, paired verdict → M6, fuse 04:30 IST). No competing claim through hub 7394232131 (guard read first-hand immediately before claiming). Board record for P22-553 rides board #79 (coordinator duty); board #78 (PR #3548 OPEN) shows P22-553 AVAILABLE / owner null, verified first-hand from branch `coordinator/board-78-watch574` blob `0884252d`.

**Verification:** 2026-12-03 22:31–22:32 UTC / 2026-12-04 04:01–04:02 IST, read-only bridge probes on the live hosts (producer IntelX-Server / server 6, live consumer friday-server / server 3). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run. This run follows the established run-7/run-13/run-14/run-15 probe route with the run-8 correction applied: the live consumer is friday-server (bridge server 3), NOT Oracle Server 1. Bridge transport healthy: both probe calls completed first try (~9 s and ~8 s).

## Outcome

**Wait state — no new envelope since run 14; the producer outbox is byte-identical to runs 14 and 15.** No instant-class alert exists to trace. The live consumer is running, armed (kill-switch value re-read first-hand this run: `on`), wired (INT-060 live in process env), and current — the run-14 fresh envelope is still held for quiet hours and due to post via the 07:01 digest. The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 16. Kill switch stayed OFF (untouched). The open question remains only whether a real instant-class envelope ever fires (score at/above the instant bar of 6).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-03T22:31:40Z / 04:01:40 IST)

- `IntelX.service` is **active/running**, MainPID **304511**, NRestarts 0 — **unchanged since runs 14 and 15 (was 304511): no restart since run 14.** The run-13→14 restart is the last one known.
- Listening on `0.0.0.0:8005` (PID 304511). `/healthz` 200 in 0.002 s. `/health` degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected, version 2.0.0, observed 2026-12-03T22:31:41Z. The degraded state is a capability report (research/model_provider unverified), not a down service — unchanged from run 15.
- **Outbox UNCHANGED since runs 14 and 15:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` is still **14 lines / 13,498 B**, mtime 2026-12-03T18:08 UTC, md5 `cd363b3954dd5193b95261b39256b673` — byte-identical to runs 14 and 15. No new envelope in the ~10 h since run 14's probe (~45 min since run 15's).
- All 14 envelopes digest-class, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` **2,216,310 B**, mtime 2026-12-03T22:09 UTC — was 2,058,682 B at run 13, 2,203,839 B at run 14, 2,213,334 B at run 15; polls are live and updating (+2,976 B since run 15).

## Live consumer state (friday-server, server 3, host `friday-server`, probed 2026-12-03T22:32:24Z / 04:02:24 IST)

- `FRIDAY.service` is **active/running**, MainPID **475455**, NRestarts 0. `/health` on :10000 → 200 in 1.13 s.
- **PID change since run 15, explained, not a crash:** run 15 saw MainPID 415957. M2 restarted FRIDAY.service on S3 under WATCH573 §4(d) clearance (hub #3204 comment 7394196038, 03:55 IST): S3 fast-forwarded `2c69befd` → `01f198dd`, restart PID 415957 → 475455, health 200, startup complete. NRestarts 0 is consistent with that clean controlled restart; no crash indicator.
- **Kill switch OFF, value re-read first-hand this run:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 475455). `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`.
- **INT-060 remote-source wiring LIVE (names only — no key value read or used):** the live process env carries all 10 names — `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`, `FRIDAY_PROACTIVE_INTELX_WATCH=on`. Drainer source is the remote outbox (`INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox`, per run 12); the local server-3 outbox copy is not read.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (**15,435 B**, mtime 2026-12-03T22:31 UTC — actively rewriting): `baseline_done=true`, `offset=6571` (unchanged), `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=16` (unchanged — same 16 keys as runs 14 and 15; tail suffixes `…6a38977cda74`, `…3e6b3a7499f3`, `…f84b5337a35d`), `held=1`, `malformed_total=0`, `alert_log=22` entries (unchanged from run 15).
- **No new delivery since runs 14 and 15:** `delivered_keys` still 16, `held` still 1 — the run-14 fresh envelope (Gemini-API mid-conversation instructions, score 5, key `…4423ff500a05e7a8`) is still held, queued 2026-12-03T23:47:59 IST, due to post via the 07:01 quiet-hours digest (the same cycle that posted the Frozen-USD1 envelope at 07:01:43 IST on Dec 3). Alert-log timestamps match run 15's recorded tail exactly (2026-12-02T22:32:08, 2026-12-02T23:31:25, 2026-12-03T07:01:43, 2026-12-03T23:47:59 IST); the newest action is unchanged. (Action labels carried from run 15's record — this run's field read returned the timestamps only, not the action names; no new entry is claimed from it.)

## Oracle copies (fleet-sleep control)

- **Not re-probed this run.** Run-15 state carried: Oracle Server 1 (host `friday-universe-vnic`): `FRIDAY.service` inactive, MainPID 0, UnitFileState disabled — asleep by design under the owner fleet-sleep order (hub 7344847864); `IntelX.service` failed. Oracle Server 2 (host `friday-universe-vnic-2`): `FRIDAY.service` inactive, MainPID 0. Sleeping duplicates, not the live path.

## Observations (traceability, not hidden)

1. The producer envelope set did NOT move this run: 14 lines, same md5 as runs 14 and 15. The 18:08-UTC Gemini-API envelope (score 5) is still the newest. Polls are live (state.json still growing, +2,976 B since run 15) but no new item crossed the digest threshold in ~45 min since run 15.
2. The live consumer is armed and current: kill-switch value `on` re-read first-hand on the NEW PID 475455 (the S3 deploy restart under WATCH573 §4(d) clearance, M2's post 7394196038), both live services healthy (IntelX same PID as runs 14–15, no restart), drainer state rewriting within the last minute.
3. The held Gemini envelope is due to post via the 07:01 quiet-hours digest — the same cycle that completed the Frozen-USD1 envelope's full journey (held, then posted). A later run can confirm that post.
4. `instant_offset` stays 0 because no instant-class envelope has ever existed to deliver. `/health` degraded on the producer is the capability report (research/model_provider unverified), not a down service — a separate fleet follow-up, not a fast-lane blocker.

## End-to-end verdict

- No instant-class alert fired, so there is no run-16 instant alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF, value verified first-hand on the post-restart PID), wired (INT-060 live in process env), and current — the run-14 envelope is still held for quiet hours and due to post at 07:01 IST.
- The standing producer→consumer transport is live on the real consumer (wiring present in the live process env, no new envelope to move this run). A future producer envelope can reach the consumer through the remote-source path — the open question is only whether a real instant-class envelope ever fires.
- A future run can produce an end-to-end proof only after a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer.

## Five states (TASK-P22-553)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-03 22:31–22:32 UTC / 2026-12-04 04:01–04:02 IST; kill-switch value re-read first-hand on the post-restart PID 475455)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse TP1
