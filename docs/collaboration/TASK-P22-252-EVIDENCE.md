# TASK-P22-252 — IntelX: fast-lane live proof run 7 (evidence)

**Task:** IntelX: fast-lane live proof run 7 — one real alert end-to-end filed (or armed-state evidence + wait state); kill switch stays OFF.

**Owner:** Muse 1. **Assignment:** WATCH502 §3 (hub #2776 comment 7345540370). **Claim:** hub #2776 comment 7345880770, 2026-12-02 18:17:18 IST; branch `muse1/task-p22-252-intelx-fast-lane-live-proof-run-7` @ `ec1f9a9fd434b75dfa1c1db585d70fccfed54867`. **Board verified first-hand** on live blob `199936f5` (2,449,095 B): TASK-P22-252 AVAILABLE / owner null / P1, branch null, pr null, no blockers. Sequel of run 6 (P22-238 MERGED via PR #3086, merge 8527c31c). Run-6 evidence (`docs/collaboration/TASK-P22-238-EVIDENCE.md`) and run-8 evidence (`docs/collaboration/TASK-P22-264-EVIDENCE.md`, PR #3129) read on main before this run; this run follows the established run-6 probe route **with the run-8 correction applied**: the live consumer is friday-server (bridge server 3), NOT Oracle Server 1 — run 8's PR #3129 was held NOT VERIFIED (M14 review 6150875711) for probing the stale Oracle S1 copy as the consumer. Run 8 ran before run 7 (its probe ~17:41 IST, M14's re-probe ~18:06 IST); there is no duplicate leg — run 7 never ran before this run.

**Verification:** 2026-12-02 ~18:19–18:20 IST (12:49 UTC), read-only bridge probes on the live hosts (producer IntelX-Server / server 6, live consumer friday-server / server 3, Oracle copies server 1 + server 2 as the fleet-sleep control). No config changed by this run, no restart by this run, no server move, kill switch untouched, no key read or used, no alert fired by this run (exactly-once discipline: nothing re-fired). Probe scripts + raw outputs: `~/workspace/p22-252/` (probe1–probe4).

## Outcome

**Wait state — no instant-class alert exists to trace; the producer state is unchanged since run 6, and the live consumer is running with the INT-060 remote-source wiring live in its process env.** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 7. Kill switch stayed OFF (untouched). The run-8 forward guidance is corrected per M14: FRIDAY is already running on the live consumer and the INT-060 wiring is already live — the only remaining blocker is a real instant-class envelope firing (score at/above the instant bar of 6) and being delivered by the drainer.

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-02 12:49 UTC / 18:19 IST)

- `IntelX.service` (capital-I unit, `/etc/systemd/system/IntelX.service`, enabled) is **active/running**, MainPID **230895**, NRestarts 0, ActiveEnterTimestamp Wed 2026-12-02 06:59:24 UTC (12:29:24 IST) — the same PID as runs 4, 5, 6 and 8; no restart since run 6.
- Listening on `0.0.0.0:8005` (PID 230895). `/healthz` 200 in 0.002s. `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is a degraded-capability report, not a down service.
- Watch cycles live on a 30-minute cadence (journal): 09:59, 10:29, 10:59, 11:30, 12:00 and 12:30 UTC cycles all `alerted=0` across all three armed watches (duplicates and below-threshold items only, no new envelopes).
- Watches armed in code (`IntelX/intelx/watches/engine.py`): ai_model_releases enabled=True (instant bar 6, line 176), crypto_market_structure enabled=True (bar 6, line 253), india_tech_regulatory enabled=True (bar 6, line 300); platform_policy / fleet_tools / world_events enabled=False by design.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 10,509 bytes, 11 envelopes, mtime 2026-12-01T19:15:58Z — **byte-identical envelope set to runs 3, 4, 5, 6 and 8**. ALL `alert_class=digest`, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 — below the instant bar of 6. No `instant_outbox.jsonl` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (2,022,034 bytes) mtime 2026-12-02T12:30:04Z — polls are live and updating (grew from 2,016,869 bytes at run 8; identical to M14's 18:06 IST re-probe figure); no new envelopes.
- `/v1/watches/outbox` endpoint: unauthenticated probes → 401 `{"detail":"Missing Friday API Key. Provide via 'Authorization: Bearer <key>' or 'X-API-Key: <key>' header."}` on both `lane=main` and `lane=instant`. Not probed with a key; no secret was read or used by this run.

## Live consumer state (friday-server, bridge server 3, host `friday-server`, probed 2026-12-02 12:49 UTC / 18:19 IST)

- `FRIDAY.service` is **active/running**, MainPID **326796**, NRestarts 1, UnitFileState enabled, ActiveEnterTimestamp Tue 2026-12-01 23:41:00 UTC — the same PID M14 verified at 18:06 IST. `/health` on :10000 → 200 in 0.759s.
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH=on` in the live FRIDAY process env (PID 326796) and in `FRIDAY/.env`. The drain is enabled; nothing was changed by this run.
- **INT-060 remote-source wiring LIVE (names only — no key value read or used):** `FRIDAY/.env` carries 2 `INTELX_WATCH_*` names (`INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`). The live process env (PID 326796) carries the full wiring: `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`, `FRIDAY_PROACTIVE_INTELX_WATCH=on`. The wiring run 6 reported absent on Oracle S1 is present and live on the real consumer.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (12,115 bytes), mtime 2026-12-02T12:48 UTC — actively rewriting (1 minute before this probe): `baseline_done=true`, `offset=6571` (== its outbox copy size 6,571 bytes), `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=14`, `held=[]`, `alert_log=18`, `malformed_total=0`. Last delivery **2026-12-02T07:01:14+05:30, `posted`** — the quiet-hours digest of the crypto_market_structure item (Binance court-order dusting, score 3, digest class). The live drainer delivered TODAY, not "nothing since Nov 29" — that was the stale Oracle S1 copy.
- Live consumer outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on friday-server): 6,571 bytes, 7 envelopes, mtime 2026-11-27T05:04+05:30; drainer offset 6571 == file size (current on its copy).

## Oracle copies (fleet-sleep control, probed 2026-12-02 12:49 UTC / 18:19 IST)

- Oracle Server 1 (host `friday-universe-vnic`): `FRIDAY.service` inactive/dead, MainPID 0, UnitFileState disabled — asleep by design under the owner fleet-sleep order (hub 7344847864); `IntelX.service` failed/masked, `intelx.service` inactive, no :8005 listener. Its drainer copy (offset 1823, 5 keys, last delivery Nov 29) is the stale copy run 8 mistook for the live drainer.
- Oracle Server 2 (host `friday-universe-vnic-2`): `FRIDAY.service` inactive, `IntelX.service` inactive/masked, `intelx.service` inactive, no :8005 listener. Sleeping duplicates, not the live path.

## Observations (traceability, not hidden)

1. The producer envelope set is unchanged since 2026-12-01T19:15:58Z — five consecutive runs (3, 4, 5, 6, 8) plus this run have now observed the identical 11-envelope digest-only set. The watch polls are live (state.json still growing) but nothing new crosses the digest threshold, let alone the instant bar of 6.
2. The live drainer is healthy and current: offset == outbox copy size, state file rewriting live, last delivery today 07:01 IST. All 14 delivered keys and all 18 alert-log entries are digest-class; `instant_offset` stays 0 because no instant-class envelope has ever existed to deliver.
3. `/health` 503 is the degraded-capability report (research/model_provider unverified), not a down service — process up, DB connected, polls live. A separate fleet follow-up, not a fast-lane blocker.

## End-to-end verdict

- No instant-class alert fired, so there is no run-7 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF), wired (INT-060 live in process env), and current on its outbox copy, with a digest delivery today.
- The standing producer→consumer transport is live on the real consumer (wiring present in the live process env). A future producer envelope can reach the consumer through the remote-source path — the open question is only whether a real instant-class envelope ever fires.
- A future run can produce an end-to-end proof only after a real instant-class envelope fires (score at/above the instant bar of 6) and is delivered by the drainer. The `/health` 503 degraded state is a separate fleet follow-up.

## Five states (TASK-P22-252)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-02 ~18:19–18:20 IST, live consumer corrected per M14)
- merged: NO
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse 1
