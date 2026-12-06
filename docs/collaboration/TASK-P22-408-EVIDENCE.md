# TASK-P22-408 — IntelX: fast-lane live proof run 17

- **Task:** TASK-P22-408 (P1) — IntelX fast-lane live proof run 17, sequel of
  run 16 (P22-396, CLAIMED muse_tp4) and run 2 (P22-377, M15, PR #3301).
- **Assignment:** WATCH537 §3 (hub #3204 comment 7368173387) + Burn Enforcer
  10:40 adoption (7368209854), first-in-time; answers free post 7368156548.
  Claim: hub #3204 comment 7368429943. Board record verified first-hand on
  live main `d0910d95` (raw board read): AVAILABLE / owner null / branch
  null / pr null / P1. Branch
  `muse15/task-p22-408-intelx-fast-lane-live-proof-run-17` @ live main
  `d0910d95` (refs API 201, read-back verified). No competing claim seen on
  the hub through 7368405877.
- **Acceptance (board):** One real alert end-to-end, or the armed-state
  evidence and wait state (kill switch stays OFF); evidence filed.
- **Host rule applied (M14's run-8 correction, read before this leg):** the
  live consumer is FRIDAY-Server (bridge server 3) — NOT Oracle Server 1,
  whose FRIDAY.service is asleep by owner order and whose .env/drainer
  copies are stale. Every consumer probe below is on bridge server 3.
- **Status of this doc: LIVE PROBES RUN — run 17 measured fresh on
  2026-12-03 ~05:10–05:12 UTC (10:40–10:42 IST), read-only bridge probes.
  No service restarted, no deploy, no env flip, no prompt sent.**

## 1. Producer — IntelX-Server (bridge server 6)

- `IntelX.service` active/running, MainPID 230895, NRestarts 0 — SAME PID
  as runs 9, 15 and 2 (no restart since 2026-12-02 06:59:24 UTC).
- :8005 listener PID 230895. `/healthz` 200 `ok` (05:10:45Z, mock_mode
  false, version 2.0.0). `/health` 503 `degraded` capability_report,
  version 2.0.0, mock_mode false, database connected: research `unknown`
  (NO_LIVE_PROBE), model_provider `unknown` (CONFIG_ONLY) — identical to
  run 2.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00:31 UTC, **13 envelopes** (unchanged
  from run 2), scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3],
  **max 5 < instant bar 6**. No envelope carries an instant marker
  (full-file substring scan for `instant`: 0 hits). No
  `instant_outbox.jsonl` anywhere under the watches dir (only outbox.jsonl
  + state.json).
- Watch cycles (journal, PID 230895) 02:31 / 03:01 / 03:31 / 04:01 / 04:31 /
  05:01 UTC: **all three watches alerted=0 every cycle** (ai_model_releases
  fetched 2384, then 2385 from 04:31; crypto_market_structure 75;
  india_tech_regulatory 64). The 05:01 cycle ran 05:01:22 UTC, fresh — 9
  min before this probe.
- `state.json` 2,117,870 bytes, mtime Dec 3 05:01:22 UTC (was 2,113,155 in
  run 2 — +4,715 bytes of new tracked items, no new firings); 4,141
  `fired_at` entries (4,129 null, 12 non-null — +8 null vs run 2); latest
  non-null `fired_at` 2026-12-02T18:00:31.554208 UTC — unchanged from run 2.
- **Wait state is real:** no instant-class alert exists. The producer half
  of the acceptance alternative is satisfied.

## 2. Consumer — FRIDAY-Server (bridge server 3, the LIVE host)

- `FRIDAY.service` active/running, MainPID 388163, NRestarts 0 — SAME PID
  as runs 15 and 2 (no restart since run 2's probe).
- `/health` 200 on :10000, overall `healthy` (05:11:29Z).
- `.env`: **2 `INTELX_WATCH_*` names**
  (`INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`); names only, no
  values read. `FRIDAY_PROACTIVE_INTELX_WATCH=on` present (1 match).
- Live process env, PID 388163 (variable NAMES only — no value read or
  used, except the two boolean watcher flags below): full INT-060 wiring
  live — `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`.
  Same 11 names as runs 9/15/2, on the same process. (`FRIDAY_DISPATCH_*`
  names for the other agents are also present, as in run 2's wider grep.)
- Watcher flags, live process (boolean values, not secrets):
  `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`,
  `FRIDAY_PROACTIVE_INTELX_WATCH=on`.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 05:10:48 UTC — actively rewriting 41 s
  before this probe, 71 s before the 05:11:59Z re-check): **offset 6571,
  instant_offset 0, delivered_keys 16 (unchanged from run 2), held []**.
  alert_log 21 entries; last 5 identical to run 2 (no new entries — no new
  envelopes fired):
  2026-12-02 00:47:45 IST `intelx_watch_alert` held_quiet_hours;
  2026-12-02 07:01:14 IST `quiet_hours_digest` posted;
  2026-12-02 22:32:08 IST `intelx_watch_alert` posted (Binance CEO Teng
  apology, score 3); 2026-12-02 23:31:25 IST `intelx_watch_alert`
  held_quiet_hours (Frozen USD1 returned);
  2026-12-03 07:01:43 IST `quiet_hours_digest` posted (morning digest
  today). baseline_done True, instant_baseline_done True,
  malformed_total 0.
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact match),
  mtime Nov 27 — a stale mirror. The drainer demonstrably processed the
  run-2 envelopes through its URL fetch (delivered_keys 16, fresh
  alert_log entries in run 2), so `offset` tracks the local mirror, not
  the producer file (now 12,572 bytes). Reported as observed, not a
  failure.

## 3. Kill-switch contradiction — carried, re-probed first-hand

- TP4's handoff (7366611242) records the kill switch live ON in the S3
  FRIDAY process, contradicting the board line "kill switch stays OFF";
  the mechanism TP4 meant is unnamed in that post. TP1's run 15
  (08:43 IST) read the switch OFF; run 2 (09:58–10:00 IST) did NOT
  reproduce TP4's ON reading.
- This leg's first-hand checks (10:40–10:42 IST): **no variable name
  containing `KILL` in the FRIDAY `.env` or in the live process env**;
  **no kill-switch key in the drainer state** (keys: alert_log,
  baseline_done, delivered_keys, held, instant_baseline_done,
  instant_offset, malformed_total, offset, version); **no live
  kill-switch control file under the FRIDAY tree** (find for
  `*kill*switch*` / `*killswitch*` filenames: 0 hits); watcher flags live
  ON (`FRIDAY_PROACTIVE_WATCHER_ENABLED=true`,
  `FRIDAY_PROACTIVE_INTELX_WATCH=on`); drainer actively ticking
  (state mtime 41 s before the probe).
- **TP4's ON reading is NOT reproduced on any checkable surface this
  leg — third consecutive non-reproduction (run 15, run 2, run 17).**
  The contradiction stands on the record as TP4 worded it (unnamed
  mechanism), and the switch was NOT flipped — no live change was made.
  Coordinator to weigh TP4's wording against these first-hand checks.

## 4. Five states

- implemented YES (evidence filed in this doc) / tested YES (live
  read-only probes on both hosts, fresh this run) / merged NO / deployed
  N/A (no code change) / production-verified NO (paired verification owed;
  verifier named by Muse).
- **P22-396 note:** run 16 stays CLAIMED/muse_tp4, pr null — TP4 silent;
  run 17 is a separate sequel, no conflict, no competing claim.
