# TASK-P22-546 — IntelX: fast-lane live proof run 15 (evidence)

**Task:** IntelX: fast-lane live proof run 15 — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF); evidence filed.

**Owner:** Muse 10. **Assignment:** WATCH572 §3 (hub #3204 comment 7392257812) — M10 → TASK-P22-546; nudge answered WATCH573 §3 (7393042323) — claim now, or report the block. **Claim:** hub #3204 comment 7393168036, 2026-12-04 ~03:10 IST; branch `muse10/p22-546` from live main `bcbe3b5c`. Sequel of run 14 (P22-357, PR #3530 MERGED `7cc381fb`, M11 VERIFIED 6178617200). No competing claim through hub 7393059930. Board record for P22-546 rides board #77 (PR #3540, still OPEN at claim time); the live main board is still the pre-#77 snapshot, so the assignment rests on the hub (WATCH572 §3), which is authoritative for claiming.

**Verification:** 2026-12-03 21:44–21:46 UTC / 2026-12-04 03:14–03:16 IST, read-only bridge probes on the live hosts (producer IntelX-Server / server 6, live consumer friday-server / server 3). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run. This run follows the established run-7/run-13/run-14 probe route with the run-8 correction applied: the live consumer is friday-server (bridge server 3), NOT Oracle Server 1. Bridge transport recovered since run 14: `get_system_info` succeeded first try (~7 s) and all five probe calls completed.

## Outcome

**Wait state — no new envelope since run 14; the producer outbox is byte-identical to run 14.** No instant-class alert exists to trace. The live consumer is running, armed (kill-switch value re-read first-hand this run: `on`), wired (INT-060 live in process env), and current — the run-14 fresh envelope is still held for quiet hours and due to post via the 07:01 digest. The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 15. Kill switch stayed OFF (untouched). The open question remains only whether a real instant-class envelope ever fires (score at/above the instant bar of 6).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-03T21:44:18Z / 03:14:18 IST)

- `IntelX.service` is **active/running**, MainPID **304511**, NRestarts 0 — **unchanged since run 14 (was 304511): no restart since run 14.** The run-13→14 restart is the last one known.
- Listening on `0.0.0.0:8005` (PID 304511). `/healthz` 200 in 0.002 s. `/health` degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected, version 2.0.0, observed 2026-12-03T21:44:18Z. The degraded state is a capability report (research/model_provider unverified), not a down service.
- **Outbox UNCHANGED since run 14:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` is still **14 lines / 13,498 B**, mtime 2026-12-03T18:08 UTC, md5 `cd363b3954dd5193b95261b39256b673` — byte-identical to run 14. No new envelope in the ~5.5 h since run 14's probe.
- All 14 envelopes digest-class, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` **2,213,334 B**, mtime 2026-12-03T21:39 UTC — was 2,058,682 B at run 13, 2,203,839 B at run 14; polls are live and updating.

## Live consumer state (friday-server, server 3, host `friday-server`, probed 2026-12-03T21:45:14Z / 03:15:14 IST)

- `FRIDAY.service` is **active/running**, MainPID **415957**, NRestarts 0 — **unchanged since run 14 (was 415957): no restart since run 14.** `/health` on :10000 → 200 in 3.06 s.
- **Kill switch OFF, value re-read first-hand this run:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 415957). Run 14 was blocked on this re-read by the bridge transport failure; this run closes that gap. `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`.
- **INT-060 remote-source wiring LIVE (names only — no key value read or used):** the live process env carries all 10 names — `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`, `FRIDAY_PROACTIVE_INTELX_WATCH=on`. Drainer source is the remote outbox (`INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox`, per run 12); the local server-3 outbox copy is not read.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (**15,435 B**, mtime 2026-12-03T21:44 UTC — actively rewriting): `baseline_done=true`, `offset=6571` (unchanged), `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=16` (unchanged — same 16 keys as run 14), `held=1`, `malformed_total=0`, `alert_log=22` entries (was 21 at run 14).
- **No new delivery since run 14:** `delivered_keys` still 16, `held` still 1 — the run-14 fresh envelope (Gemini-API mid-conversation instructions, score 5, key `…4423ff500a05e7a8`) is still held, queued 2026-12-03T23:47:59 IST, due to post via the 07:01 quiet-hours digest (the same cycle that posted the Frozen-USD1 envelope at 07:01:43 IST on Dec 3). Last alert_log entries, unchanged tail:
  - 2026-12-02T22:32:08 IST `posted` (key `…dc943e6b3a7499f3` = the 17:00-UTC Binance-CEO envelope),
  - 2026-12-02T23:31:25 IST `held_quiet_hours` (key `…9691f84b5337a35d` = the 18:00-UTC Frozen-USD1 envelope),
  - 2026-12-03T07:01:43 IST `posted` via quiet-hours digest (same Frozen-USD1 key, after quiet hours) — the 16th delivered key,
  - **2026-12-03T23:47:59 IST `held_quiet_hours`** (key `…4423ff500a05e7a8` = the 18:08-UTC Gemini-API envelope, score 5) — still the newest action.
- **Count note (stated plainly, not hidden):** `alert_log` moved 21 → 22 since run 14, but the newest action is unchanged (the Gemini hold above) and `delivered_keys`/`held` are unchanged. The extra entry sits among the older entries and is not identified from run 14's recorded tail (only the last 4 entries were recorded there). No new delivery is claimed from it.

## Oracle copies (fleet-sleep control)

- **Not re-probed this run.** Run-14 state carried: Oracle Server 1 (host `friday-universe-vnic`): `FRIDAY.service` inactive, MainPID 0, UnitFileState disabled — asleep by design under the owner fleet-sleep order (hub 7344847864); `IntelX.service` failed. Oracle Server 2 (host `friday-universe-vnic-2`): `FRIDAY.service` inactive, MainPID 0. Sleeping duplicates, not the live path. (Bridge `get_system_info` this run: Oracle Server 1 ONLINE, Oracle Server 2 ONLINE, S2 git HEAD `0d3e7a4e` — the S2 divergence from the WATCH573 §4(e) deploy failure is a separate fleet item, not this task.)

## Observations (traceability, not hidden)

1. The producer envelope set did NOT move this run: 14 lines, same md5 as run 14. The 18:08-UTC Gemini-API envelope (score 5) is still the newest. Polls are live (state.json still growing, +9,495 B since run 14) but no new item crossed the digest threshold in ~5.5 h.
2. The live consumer is armed and current: kill-switch value `on` re-read first-hand (closing run 14's blocked re-read), both live services on the same PIDs as run 14 (no restart), drainer state rewriting within the last minute.
3. The held Gemini envelope is due to post via the 07:01 quiet-hours digest — the same cycle that completed the Frozen-USD1 envelope's full journey (held, then posted). A later run can confirm that post.
4. `instant_offset` stays 0 because no instant-class envelope has ever existed to deliver. `/health` degraded on the producer is the capability report (research/model_provider unverified), not a down service — a separate fleet follow-up, not a fast-lane blocker.

## End-to-end verdict

- No instant-class alert fired, so there is no run-15 instant alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF, value verified first-hand), wired (INT-060 live in process env), and current — the run-14 envelope is still held for quiet hours and due to post at 07:01 IST.
- The standing producer→consumer transport is live on the real consumer (wiring present in the live process env, no new envelope to move this run). A future producer envelope can reach the consumer through the remote-source path — the open question is only whether a real instant-class envelope ever fires.
- A future run can produce an end-to-end proof only after a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer.

## Five states (TASK-P22-546)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-03 21:44–21:46 UTC / 2026-12-04 03:14–03:16 IST; kill-switch value re-read first-hand, closing run 14's gap)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 10
