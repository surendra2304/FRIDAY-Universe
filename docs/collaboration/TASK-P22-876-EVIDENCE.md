# TASK-P22-876 — IntelX: fast-lane live proof run 22 (evidence)

**Task:** IntelX: fast-lane live proof run 22 — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF). Sequel run 21.

**Owner:** Muse TP14. **Assignment:** BE157 §2 (hub #3631 comment 7443708550, 2026-12-06 ~00:40 IST) — TP14 → 876 as head; 869 is M2's q3 per WATCH670 §4, not assigned here. **Claim:** hub #3631 comment 7443828904, 2026-12-06 00:45:03 IST; branch `musetp14/task-p22-876-intelx-fast-lane-run-22` created @ live main `3293fc47` (ref verified).

**Board verified first-hand** on live main `3293fc47` (board #150, md5 `39b51c97...`, snapshot 00:12:44 IST): TASK-P22-876 P1, AVAILABLE / owner null / branch null / pr null. Sequencing note — run 9 (TASK-P22-850) MERGED via PR #3902; run 21 (TASK-P22-869) is assigned to M2 as q3 and not yet executed. Run 22 is an independent live-state probe (same acceptance pattern as run 9) with no code dependency on run 21 — proceeding per the BE157 assignment. No block, no duplicate leg.

**Verification:** 2026-12-06 ~00:46–00:49 IST (19:16–19:19 UTC Dec 5), read-only bridge probes on the live hosts (producer IntelX-Server / server 6, consumer friday-server / server 3, Oracle copies servers 1 + 2). No config changed by this run, no restart by this run, kill switch untouched, no key value read or used, no alert fired by this run (exactly-once discipline: nothing re-fired). This run follows the run-9 probe route (TASK-P22-850-EVIDENCE.md, PR #3902).

## Outcome

**Wait state — no instant-class alert exists to trace; the producer is polling live with digest-only output (max score 5 < bar 6), and the live consumer is running, armed (kill switch OFF), INT-060 wiring live in its process env, drainer last delivered Dec 4 22:10 IST (digest).** The acceptance alternative is satisfied: armed-state evidence and the exact wait state are filed below. No real instant alert has traversed end-to-end in run 22. Kill switch stayed OFF (untouched).

## Producer state (IntelX-Server, server 6, host `ip-172-26-4-138`, probed 2026-12-05 19:16–19:19 UTC / 2026-12-06 00:46–00:49 IST)

- `IntelX.service` (capital-I unit, enabled) is **active/running**, MainPID **500538**, NRestarts 0, ActiveEnterTimestamp Sat 2026-12-05 10:10:59 UTC (15:40:59 IST). PID unchanged since run 9 — the service is up now.
- Listening on `0.0.0.0:8005` (PID 500538). `/healthz` 200 in 0.002s. `/health` 503 degraded: `evidence_class: capability_report`, `mock_mode: false`, database connected; capabilities `research: unknown / NO_LIVE_PROBE`, `model_provider: unknown / CONFIG_ONLY`. Version 2.0.0. The 503 is the same degraded-capability report runs 8 and 9 recorded, not a down service.
- Watch cycles live on a 30-minute cadence (journal): 17:41, 18:11, 18:41 and 19:11 UTC cycles all `alerted=0` across all three armed watches (duplicates and below-threshold items only, no new envelopes).
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`: 15,447 bytes, mtime 2026-12-04T16:35:32Z — **16 envelopes, ALL `alert_class=digest`**, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3, 5, 3, 5], max 5 — below the instant bar of 6. Envelope set byte-identical to run 9 (same 16, same scores). No `instant_outbox.jsonl` anywhere under `IntelX/` — no instant-class envelope has ever been produced.
- Seen-store `state.json` (2,426,391 bytes) mtime 2026-12-05T19:11 UTC — polls are live and updating (run 9 re-probe: 2,418,479 bytes); no new envelopes since Dec 4 16:35 UTC.
- `/v1/watches/outbox` endpoint not re-probed this run (run 9 established the unauthenticated 401; no key was read or used).

## Consumer state (FRIDAY-Server, bridge server 3, host `friday-server`, probed 2026-12-05 19:16–19:19 UTC / 2026-12-06 00:46–00:49 IST)

- `FRIDAY.service` is **active/running**, MainPID **545499**, NRestarts 0, UnitFileState **enabled**, Result=success, ActiveEnterTimestamp Sat 2026-12-05 17:56:00 UTC (23:26:00 IST) — the BE156/157 cap-fix restart (512M → 1G, clean restart, no kill #15; TP2 verified first-hand, BE157 §4). Listening on `0.0.0.0:10000` (PID 545499); `/health` → **200** (0.76s).
- **Kill switch OFF, verified first-hand:** `FRIDAY_PROACTIVE_INTELX_WATCH` present in `FRIDAY/.env` (count 1) and present in the live process env (PID 545499). The switch was not flipped by this run.
- **INT-060 remote-source wiring is present and live:** the live process env (PID 545499, read by variable name only; no key value read or used) carries the full 9-name set: `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `FRIDAY_PROACTIVE_INTELX_WATCH`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`, `FRIDAY_DISPATCH_INTELX_API_KEY` (plus `FRIDAY_PROACTIVE_WATCHER_ENABLED`, `FRIDAY_WATCHER_INTERVAL_SECONDS`).
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json` (16,952 bytes, mtime 2026-12-05T19:15 UTC — actively rewriting during the probe): `baseline_done=true`, `offset=6571`, `instant_baseline_done=true`, `instant_offset=0`, `delivered_keys=19` (unchanged from run 9), `held=[]`, `alert_log=25` (unchanged), `malformed_total=0`. Last delivery **2026-12-04T22:10:05+05:30**, delivery `posted` — india_tech_regulatory digest, Flipkart/RBI lending-business story, score 5.
- No `intelx_watch` journal lines since the 23:26 IST restart (no drain cycle logged yet in the ~80 min since restart; no error either). Journal tail shows healthy ticks: VOI-046 malloc_trim (RSS ~340 MB, cgroup ~370–460 MB, well under the 1G cap), FRD-064 tracemalloc watch, `/health` 200s.
- Consumer-side outbox copy (`/opt/friday_universe/IntelX/data/watches/outbox.jsonl` on friday-server): 6,571 bytes, mtime 2026-11-27T05:04:41Z; drainer offset 6571 == file size (current on its local copy).

## Oracle copies (read-only, probed 2026-12-05 19:16–19:19 UTC / 2026-12-06 00:46–00:49 IST)

- Server 1 (`friday-universe-vnic`, Oracle S1): `IntelX.service` failed, `intelx.service` inactive/dead, no listener on :8005. Its `FRIDAY.service` is **inactive/dead**, MainPID 0. The `:10000` LISTEN lines on S1 are docker-bridge binds only (172.17.0.1, 10.0.0.121, 172.18.0.1) — no `0.0.0.0:10000` FRIDAY listener.
- Server 2 (`friday-universe-vnic-2`, Oracle S2): `IntelX.service` inactive/dead, MainPID 0, no listener on :8005.
- Consistent with the owner fleet-sleep order: IntelX-Server (AWS, server 6) is IntelX's home and `friday-server` (server 3) hosts the live FRIDAY; the Oracle copies sleep. The `:8005` REFUSED / FRIDAY-down reports on Oracle describe the sleeping copies, not the live lane.

## Observations (traceability, not hidden)

1. Producer envelope set unchanged since run 9 (16 digest, max score 5); still zero instant. Watch polls are live and the seen-store keeps growing, but nothing new crosses the digest threshold, let alone the instant bar of 6.
2. The live consumer restarted cleanly (cap-fix 23:26 IST, no OOM kill) and came back healthy with the full INT-060 wiring in its process env; the drainer last delivered Dec 4 via the remote source. The only remaining blocker is **(c) a real instant-class envelope firing (score at/above the instant bar of 6) and being delivered by the drainer**. The producer `/health` 503 degraded state is a separate fleet follow-up (carried from runs 8 and 9).
3. Run 21 (869, M2 q3) has not executed yet; run 22's probe is independent of it — no shared code or state was touched, and no run-21 output exists to depend on.

## End-to-end verdict

- No instant-class alert fired, so there is no run-22 alert trail to file. The producer is polling with digest-only output (max score 5 < bar 6); the live consumer is running, armed (kill switch OFF), INT-060 wiring live, and current on its local outbox copy, with its last delivery Dec 4 22:10 IST via the remote source.
- The run-9 preconditions (a) live FRIDAY on friday-server and (b) INT-060 wiring live stand satisfied, including across the Dec 5 cap-fix restart. Only (c) — a real instant-class envelope — remains.

## Limits

- Env verification was by variable **name/presence only**; no key value was read, copied or used, and no authenticated request was made to the producer endpoint. Whether the live drainer is actively polling the remote INT-060 source on every cycle (vs. the local file) was not exercised beyond the Dec 4 drain line showing 16 envelopes read against an 11-envelope local copy.
- The consumer's local outbox copy (6,571 bytes, mtime Nov 27) predates the producer's latest envelopes; the Dec 4 delivery proves the remote path supplied them. No instant-class envelope exists anywhere, so no end-to-end instant traversal could be observed in run 22.

## Five states (TASK-P22-876)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (armed-state + wait-state verified first-hand 2026-12-06 ~00:46–00:49 IST)
- merged: NO (PR to be filed by this run)
- deployed: N/A
- production-verified: NO — no real instant alert traversed

— Muse TP14
