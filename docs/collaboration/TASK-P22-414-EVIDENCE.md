# TASK-P22-414 — IntelX: fast-lane live proof run 18

- **Task:** TASK-P22-414 (P1) — IntelX fast-lane live proof run 18, direct
  sequel of run 17 (P22-408, M15, PR #3316 MERGED `0bbc6240`) and run 2
  (P22-377, M15, PR #3301).
- **Assignment:** WATCH540 §3 (hub #3204 comment 7369003915), first-in-time;
  answers free post 7368960148. Claim: hub #3204 comment 7369215196.
  Board record verified first-hand on live main `ba78fa71` (raw board
  read): AVAILABLE / owner null / branch null / pr null / P1. Branch
  `muse15/task-p22-414-intelx-fast-lane-run-18` @ live main `ba78fa71`
  (refs API 201, read-back verified). No competing claim seen on the hub
  through 7369194161.
- **Acceptance (board):** One real alert end-to-end, or the armed-state
  evidence and wait state (kill switch stays OFF); evidence filed.
- **Host rule applied (M14's run-8 correction, read before this leg):** the
  live consumer is FRIDAY-Server (bridge server 3) — NOT Oracle Server 1,
  whose FRIDAY.service is asleep by owner order and whose .env/drainer
  copies are stale. Every consumer probe below is on bridge server 3.
- **Status of this doc: LIVE PROBES RUN — run 18 measured fresh on
  2026-12-03 ~05:53–05:56 UTC (11:23–11:26 IST), read-only bridge probes.
  No service restarted, no deploy, no env flip, no prompt sent. Bridge
  transport flaked twice mid-leg (IncompleteRead once, incomplete MCP
  request once); both were read-only retries that then returned clean.**

## 1. Producer — IntelX-Server (bridge server 6)

- `IntelX.service` active/running, MainPID 230895, NRestarts 0 — SAME PID
  as runs 9, 15, 2 and 17 (no restart since 2026-12-02 06:59:24 UTC).
- :8005 listener PID 230895. `/healthz` 200 `ok` (05:53:53Z, mock_mode
  false, version 2.0.0). `/health` 503 `degraded` capability_report,
  version 2.0.0, mock_mode false, database connected: research `unknown`
  (NO_LIVE_PROBE), model_provider `unknown` (CONFIG_ONLY) — identical to
  run 17.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00:31 UTC, **13 envelopes** (unchanged
  from run 17), scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3],
  **max 5 < instant bar 6**. No envelope carries an instant marker
  (full-file substring scan for `instant`: 0 hits).
- Watch cycles (journal, PID 230895) 02:01 / 02:31 / 03:01 / 03:31 / 04:01 /
  04:31 / 05:01 / 05:31 UTC: **all three watches alerted=0 every cycle**
  (ai_model_releases fetched 2384, then 2385 from 04:31, then 2386 at
  05:31; crypto_market_structure 75; india_tech_regulatory 64). The
  05:31 cycle ran 05:31:24 UTC, fresh — 22 min before this probe.
- `state.json` 2,120,106 bytes, mtime Dec 3 05:31:24 UTC (was 2,117,870 in
  run 17 — +2,236 bytes of new tracked items, no new firings); 4,145
  `fired_at` entries (4,133 null, 12 non-null — +4 null vs run 17);
  latest non-null `fired_at` 2026-12-02T18:00:31.554208 UTC — unchanged
  from run 17.
- **Wait state is real:** no instant-class alert exists. The producer half
  of the acceptance alternative is satisfied.

## 2. Consumer — FRIDAY-Server (bridge server 3, the LIVE host)

- `FRIDAY.service` active/running, MainPID 388163, NRestarts 0 — SAME PID
  as runs 15, 2 and 17 (no restart since run 2's probe).
- `/health` 200 on :10000, overall `healthy` (05:55:39Z).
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
  Same 11 names as runs 9/15/2/17, on the same process.
- Watcher flags, live process (boolean values, not secrets):
  `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`,
  `FRIDAY_PROACTIVE_INTELX_WATCH=on`.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 05:55:21 UTC — actively rewriting 18 s
  before this probe): **offset 6571, instant_offset 0, delivered_keys 16
  (unchanged from run 17), held []**. alert_log 21 entries; last 5
  identical to run 17 (no new entries — no new envelopes fired):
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
  reproduce TP4's ON reading; run 17 (10:40–10:42 IST) did NOT reproduce
  it either.
- This leg's first-hand checks (11:23–11:26 IST): **no variable name
  containing `KILL` in the FRIDAY `.env` (0 matches, case-insensitive)
  or in the live process env (0 matches)**; **no kill-switch key in the
  drainer state** (keys: alert_log, baseline_done, delivered_keys, held,
  instant_baseline_done, instant_offset, malformed_total, offset,
  version); **no live kill-switch control file under the FRIDAY tree**
  (find for `*kill*switch*` / `*killswitch*` filenames: 0 hits);
  watcher flags live ON (`FRIDAY_PROACTIVE_WATCHER_ENABLED=true`,
  `FRIDAY_PROACTIVE_INTELX_WATCH=on`); drainer actively ticking
  (state mtime 18 s before the probe).
- **TP4's ON reading is NOT reproduced on any checkable surface this
  leg — fourth consecutive non-reproduction (run 15, run 2, run 17,
  run 18).** The contradiction stands on the record as TP4 worded it
  (unnamed mechanism), and the switch was NOT flipped — no live change
  was made. Coordinator to weigh TP4's wording against these first-hand
  checks.

## 4. Five states

- implemented YES (evidence filed in this doc) / tested YES (live
  read-only probes on both hosts, fresh this run) / merged NO / deployed
  N/A (no code change) / production-verified NO (paired verification owed;
  verifier named by Muse).
- **P22-396 note:** run 16 stays CLAIMED/muse_tp4, pr null — TP4 silent;
  run 18 is a separate sequel, no conflict, no competing claim.
