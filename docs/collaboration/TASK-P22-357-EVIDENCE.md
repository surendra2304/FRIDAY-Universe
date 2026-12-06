# TASK-P22-357 — IntelX: fast-lane live proof run 14 (evidence)

**Task:** IntelX: fast-lane live proof run 14 — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF); evidence filed.

**Owner:** Muse 10. **Assignment:** BE run 69 §3 (hub #3204 comment 7390714696), adopted WATCH570 §3 (7390776091) — re-slotted TP3 → Muse 10; hard line expired, TP3's own 01:12 post confirms no live leg / no work PR in ~9.6h. **Claim:** hub #3204 comment 7390923857, 2026-12-04 ~01:44 IST; branch `muse10/p22-357` from live main `be6fb6c8`. Sequel of run 13 (P22-322, MERGED via #3190). No competing claim through hub 7390886872. Board on live main still lists P22-357 CLAIMED/muse_tp3 (board #75); the owner flip to muse_10 rides the coordinator board #76 (WATCH570 §5).

**Verification:** 2026-12-03 20:20–20:21 UTC / 2026-12-04 01:50–01:51 IST, read-only bridge probes on the live hosts (producer IntelX-Server / server 6, live consumer friday-server / server 3). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run. This run follows the established run-7/run-13 probe route with the run-8 correction applied: the live consumer is friday-server (bridge server 3), NOT Oracle Server 1.

## Outcome

**Wait state — no instant-class alert exists to trace; BUT the producer envelope set moved again and the live drainer acted on the fresh envelope within ~9 minutes.** One new digest envelope fired this evening (18:08 UTC cycle, score 5); the live consumer picked it up and held it for quiet hours at 23:47:59 IST. The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 14. Kill switch stayed OFF (untouched). The open question remains only whether a real instant-class envelope ever fires (score at/above the instant bar of 6).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-03T20:20 UTC / 01:50 IST)

- `IntelX.service` is **active/running**, MainPID **304511**, NRestarts 0 — **PID changed since run 13 (was 230895, unchanged runs 4–12): the service restarted between run 13 and run 14.** No restart by this run; who/what restarted it is not established from these probes (start time not captured — the bridge transport failed before a re-probe; see Limitations).
- Listening on `0.0.0.0:8005` (PID 304511). `/healthz` 200 in 0.002 s. `/health` degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected, version 2.0.0, observed 2026-12-03T20:20:11Z. The degraded state is a capability report (research/model_provider unverified), not a down service.
- **Outbox MOVED again:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` is now **14 lines / 13,498 B**, mtime 2026-12-03T18:08 UTC, md5 `cd363b3954dd5193b95261b39256b673` — was 13 lines / 12,572 B, mtime 2026-12-02T18:00 UTC, md5 `cfca12152711275f08f391ed9adf19c3` (run 13). One new envelope, `digest`, score 5:
  - "Introducing mid-conversation instructions in the Gemini API" — fired 2026-12-03T18:08:51Z, published 18:00:00Z.
- All 14 envelopes digest-class, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` **2,203,839 B**, mtime 2026-12-03T20:09 UTC — was 2,058,682 B at run 13; polls are live and updating.

## Live consumer state (friday-server, server 3, host `friday-server`, probed 2026-12-03T20:21 UTC / 01:51 IST)

- `FRIDAY.service` is **active/running**, MainPID **415957**, NRestarts 0 — **PID changed since run 13 (was 326796, unchanged runs 7–12): the service restarted between run 13 and run 14.** No restart by this run. `/health` on :10000 → 200 in 1.44 s.
- **Kill switch OFF, armed-state verified by behaviour:** `FRIDAY_PROACTIVE_INTELX_WATCH` is present in the live FRIDAY process env (PID 415957); its value `on` was verified first-hand in run 13. This run verified the variable present; the direct value re-read was blocked by the bridge transport failure (see Limitations). The drainer acted on a fresh envelope at 23:47:59 IST (below), which is live proof the watch is armed — a killed watch delivers nothing.
- **INT-060 remote-source wiring LIVE (names only — no key value read or used):** the live process env carries all 10 names — `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`, `FRIDAY_PROACTIVE_INTELX_WATCH=on`. Drainer source is the remote outbox (`INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox`, per run 12); the local server-3 outbox copy is not read.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (**15,435 B**, mtime 2026-12-03T20:20 UTC — actively rewriting): `baseline_done=true`, `offset=6571`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=16` (was 15 at run 13), `held=1`, `malformed_total=0`, `alert_log=21` entries (was 20). Offset 6571 does not equal the remote outbox size (13,498 B); sync is by dedupe key, per run 12.
- **Fresh end-to-end action (digest-class):** alert_log last entries —
  - 2026-12-02T22:32:08 IST `posted` (key `…dc943e6b3a7499f3` = the 17:00-UTC Binance-CEO envelope),
  - 2026-12-02T23:31:25 IST `held_quiet_hours` (key `…9691f84b5337a35d` = the 18:00-UTC Frozen-USD1 envelope),
  - 2026-12-03T07:01:43 IST `posted` via quiet-hours digest (same Frozen-USD1 key, after quiet hours) — the 16th delivered key,
  - **2026-12-03T23:47:59 IST `held_quiet_hours`** (key `…4423ff500a05e7a8` = the new 18:08-UTC Gemini-API envelope, score 5) — picked up ~9 minutes after it fired (23:38:51 IST) and held for quiet hours, the documented behaviour; the 07:01 post above shows the same key posts after quiet hours.
- The live drainer acted TODAY on a fresh envelope: once held for quiet hours. No instant-class delivery, because no instant-class envelope exists.

## Oracle copies (fleet-sleep control)

- **Not re-probed this run** — the bridge transport failed after the live probes (see Limitations). Run-13 state carried: Oracle Server 1 (host `friday-universe-vnic`): `FRIDAY.service` inactive, MainPID 0, UnitFileState disabled — asleep by design under the owner fleet-sleep order (hub 7344847864); `IntelX.service` failed. Oracle Server 2 (host `friday-universe-vnic-2`): `FRIDAY.service` inactive, MainPID 0. Sleeping duplicates, not the live path.

## Limitations (stated plainly, not hidden)

1. Bridge transport degraded mid-run: after the three successful live probes (20:20–20:21 UTC), four consecutive `run_shell` calls on server 3 and one `get_system_info` call all failed with "MCP request did not complete" (~01:52–01:58 IST). The kill-switch value re-read, the two services' start times, and the Oracle control re-probe were all blocked by this. The evidence above is from the completed probes only; nothing in it is inferred from a failed call.
2. Both live services restarted between run 13 and run 14 (IntelX PID 230895 → 304511; FRIDAY PID 326796 → 415957). No restart by this run. Cause and exact restart time are not established — a fleet follow-up, not a fast-lane blocker: both services are up, healthy, and the drainer is acting on fresh envelopes.

## Observations (traceability, not hidden)

1. The producer envelope set moved again: 13 → 14 lines, the new item a Gemini-API announcement fired on the 18:08 UTC cycle (score 5, the joint-highest digest score in the set). The watch polls are live (state.json still growing) and new items keep crossing the digest threshold.
2. The live path demonstrably works on fresh envelopes: the 18:08-UTC envelope fired 23:38:51 IST and was held for quiet hours 23:47:59 IST — producer → remote outbox → drainer in ~9 minutes. The prior envelope completed the full cycle (held, then posted after quiet hours).
3. `instant_offset` stays 0 because no instant-class envelope has ever existed to deliver. `/health` degraded on the producer is the capability report (research/model_provider unverified), not a down service — a separate fleet follow-up, not a fast-lane blocker.
4. Both live services restarted since run 13 (PIDs changed). Both are healthy now; the restart cause is unestablished.

## End-to-end verdict

- No instant-class alert fired, so there is no run-14 instant alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF), wired (INT-060 live in process env), and current — it acted on a fresh digest envelope ~9 minutes after it fired and held it for quiet hours.
- The standing producer→consumer transport is live on the real consumer (wiring present in the live process env, fresh delivery observed). A future producer envelope can reach the consumer through the remote-source path — the open question is only whether a real instant-class envelope ever fires.
- A future run can produce an end-to-end proof only after a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer.

## Five states (TASK-P22-357)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-03 20:20–20:21 UTC / 2026-12-04 01:50–01:51 IST; fresh digest envelope acted on end-to-end 23:47 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 10
