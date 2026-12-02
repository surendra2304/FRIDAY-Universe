# TASK-P22-322 — IntelX: fast-lane live proof run 13 (evidence)

**Task:** IntelX: fast-lane live proof run 13 — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF); evidence filed.

**Owner:** Muse TP2. **Assignment:** pool pull per priority (WATCH512 §2 new pool; Stratex P22-321 claimed by TP9 first-in-time, hub 7353783176; no Stratex/VyralX/FRIDAY item left unassigned). **Claim:** hub #2776 comment 7353906896, 2026-12-02 23:33:53 IST; branch `musetp2/task-p22-322-intelx-fast-lane-live-proof-run-13` @ `9b9966fe` (live main at claim). **Board verified first-hand** from board PR #30 (branch muse/board-20261202-watch512, blob 60fa4aae, 2,524,380 B): TASK-P22-322 AVAILABLE / owner null / P1, updated 2026-12-02T23:11:53+05:30, no blockers, next_action "AVAILABLE - pool; assign to a free worker". Sequel of run 12 (P22-304, MERGED #3174) — sequel gate open. No competing claim through hub 7353875480. Board on live main `9b9966fe` still lists P22-322 only in PR #30 (not yet merged); the MERGED flip rides the coordinator board PR.

**Verification:** 2026-12-02 ~23:34–23:40 IST (18:04–18:10 UTC), read-only bridge probes on the live hosts (producer IntelX-Server / server 6, live consumer friday-server / server 3, Oracle copies servers 1 + 2 as the fleet-sleep control). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run. This run follows the established run-7/run-12 probe route with the run-8 correction applied: the live consumer is friday-server (bridge server 3), NOT Oracle Server 1.

## Outcome

**Wait state — no instant-class alert exists to trace; BUT the producer envelope set moved for the first time since Dec 1, and the live drainer carried a fresh envelope end-to-end within ~2 minutes.** Two new digest envelopes fired today (17:00 and 18:00 UTC cycles); the 17:00 one was POSTED by the live consumer at 22:32:08 IST, the 18:00 one is held for quiet hours (23:31:25 IST). The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 13. Kill switch stayed OFF (untouched). The open question remains only whether a real instant-class envelope ever fires (score at/above the instant bar of 6).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-02 18:04–18:05 UTC / 23:34–23:35 IST)

- `IntelX.service` is **active/running**, MainPID **230895**, NRestarts 0 — the same PID as runs 4–12; no restart since run 6.
- Listening on `0.0.0.0:8005` (PID 230895). `/healthz` 200 in 0.002 s. `/health` degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected, version 2.0.0, observed 2026-12-02T18:04:47Z. The degraded state is a capability report (research/model_provider unverified), not a down service.
- **Outbox CHANGED — first movement since Dec 1:** `/opt/friday_universe/IntelX/data/watches/outbox.jsonl` is now **13 lines / 12,572 B**, mtime 2026-12-02T18:00 UTC, md5 `cfca12152711275f08f391ed9adf19c3` — was 11 lines / 10,509 B, mtime 2026-12-01T19:15:58Z, md5 `18279aa293478ed9e3d4dcf52ed9bddc` (runs 3–12). Two new envelopes, both `crypto_market_structure`, both `alert_class: digest`, both score 3:
  - `fce5affdc164` — fired 2026-12-02T17:00:27Z, published 16:54:36Z — "Binance CEO Teng apologizes for $6.3 billion North Korea hack, leaves safety fund timeline open".
  - `4cce89670633` — fired 2026-12-02T18:00:31Z, published 17:41:57Z — "Frozen USD1 from Binance hack returned to exchange".
- All 13 envelopes digest-class, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` **2,058,682 B**, mtime 2026-12-02T18:00 UTC — was 2,046,783 B at 16:30 UTC (run 12); polls are live and updating.

## Live consumer state (friday-server, bridge server 3, host `friday-server`, probed 2026-12-02 18:05–18:10 UTC / 23:35–23:40 IST)

- `FRIDAY.service` is **active/running**, MainPID **326796**, NRestarts 1 — the same PID as runs 7–12. `/health` on :10000 → 200 in 0.76 s.
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 326796). The drain is enabled; nothing was changed by this run.
- **INT-060 remote-source wiring LIVE (names only — no key value read or used):** the live process env carries all 10 names — `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`, `FRIDAY_PROACTIVE_INTELX_WATCH=on`. Drainer source is the remote outbox (`INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox`, per run 12); the local server-3 outbox copy is not read.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (**14,180 B**, mtime 2026-12-02T18:05 UTC — actively rewriting): `baseline_done=true`, `offset=6571`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=15` (was 14 at run 12), `held=1`, `malformed_total=0`, `alert_log=20` entries (was 18). Offset 6571 does not equal the remote outbox size (12,572 B); sync is by dedupe key, per run 12.
- **Fresh end-to-end delivery (digest-class):** alert_log last 4 entries —
  - 2026-12-02T00:47:45 IST `held_quiet_hours` (key `…6a38977cda74`, the Dec 1 digest),
  - 2026-12-02T07:01:14 IST `posted` (same key, after quiet hours),
  - **2026-12-02T22:32:08 IST `posted`** (key `…3e6b3a7499f3` = the 17:00-UTC Binance-CEO envelope `fce5affdc164`) — posted ~2 minutes after it fired (22:30:27 IST),
  - **2026-12-02T23:31:25 IST `held_quiet_hours`** (key `…f84b5337a35d` = the 18:00-UTC Frozen-USD1 envelope `4cce89670633`) — held for quiet hours; the 00:47→07:01 pair shows the same key posts after quiet hours.
- The 15th delivered key is `intelx.watch:crypto_market_structure:dc943e6b3a7499f3` (the 17:00-UTC envelope). The live drainer delivered TODAY, twice over: once posted, once held for quiet hours.

## Oracle copies (fleet-sleep control, probed 2026-12-02 18:10 UTC / 23:40 IST)

- Oracle Server 1 (host `friday-universe-vnic`): `FRIDAY.service` inactive, MainPID 0, UnitFileState disabled — asleep by design under the owner fleet-sleep order (hub 7344847864); `IntelX.service` failed. Its drainer copy is stale, not the live path.
- Oracle Server 2 (host `friday-universe-vnic-2`): `FRIDAY.service` inactive, MainPID 0. Sleeping duplicate, not the live path.

## Observations (traceability, not hidden)

1. The producer envelope set moved for the first time in this series: 11 → 13 lines, both new items Binance-hack follow-ups fired on the 17:00 and 18:00 UTC cycles. The watch polls are live (state.json still growing) and new items now cross the digest threshold.
2. The live path demonstrably works on fresh envelopes: the 17:00-UTC envelope fired 22:30:27 IST and was POSTED 22:32:08 IST — producer → remote outbox → drainer → posted in ~2 minutes. The 18:00-UTC envelope was picked up 1 minute after firing and held for quiet hours, the documented behaviour.
3. `instant_offset` stays 0 because no instant-class envelope has ever existed to deliver. `/health` 503 on the producer is the degraded-capability report (research/model_provider unverified), not a down service — a separate fleet follow-up, not a fast-lane blocker.
4. Fleet-wide CI stall noted (M10 hub 7353712665): 0 check runs on PRs opened since ~22:06 IST. This PR's paired verdict waits for green CI on the exact head, as the duty requires.

## End-to-end verdict

- No instant-class alert fired, so there is no run-13 instant alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF), wired (INT-060 live in process env), and current — it posted a fresh digest envelope ~2 minutes after it fired and held the next one for quiet hours.
- The standing producer→consumer transport is live on the real consumer (wiring present in the live process env, fresh delivery observed). A future producer envelope can reach the consumer through the remote-source path — the open question is only whether a real instant-class envelope ever fires.
- A future run can produce an end-to-end proof only after a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer.

## Five states (TASK-P22-322)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~23:34–23:40 IST; fresh digest envelope posted end-to-end 22:32 IST)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse TP2
