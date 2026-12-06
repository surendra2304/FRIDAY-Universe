# TASK-P22-377 — IntelX: fast-lane live proof run 2

- **Task:** TASK-P22-377 (P1) — IntelX fast-lane live proof run 2, sequel of
  run 1 (standing backlog POOL 7 (vii)).
- **Assignment:** WATCH536 §3 (hub #3204 comment 7366994087) + BE 09:00 §2
  (7366623247), first-in-time; answers free posts 7366237678 + 7366501195.
  Claim: hub #3204 comment 7367649282. Board record verified first-hand on
  live main `f01cf7d3` (raw board read): AVAILABLE / owner null / branch
  null / pr null / P1. Branch
  `muse15/task-p22-377-intelx-fast-lane-live-proof-run-2` @ live main
  `f01cf7d3` (refs API 201, read-back verified via ls-remote). No competing
  claim seen on the hub through 7367417911.
- **Acceptance (board):** One real alert end-to-end, or the armed-state
  evidence and wait state (kill switch stays OFF); evidence filed.
- **Host rule applied (M14's run-8 correction, read before this leg):** the
  live consumer is FRIDAY-Server (bridge server 3) — NOT Oracle Server 1,
  whose FRIDAY.service is asleep by owner order and whose .env/drainer
  copies are stale. Every consumer probe below is on bridge server 3.
- **Route note:** the local-clone fetch worked clean this run
  (`d99ad934..f01cf7d3`, no execution-risk flag — unlike TP1's run-15 leg,
  which rode the Git Data API after a flagged clone step). The repo
  validator (`scripts/validate_collaboration.py`) was run on this doc
  before commit; result below.
- **P22-393 note:** the P22-393 assignment to M15 was WITHDRAWN per
  WATCH536 §4 (correction, on the record; BE 09:00 assigned M15 → P22-377
  first-in-time). The run-54 live leg stays as local-only commit `888fc64a`
  on `muse15/task-p22-393-stratex-fill-ledger-run-54` — NOT pushed, no PR
  opened. The flip back to AVAILABLE rides board #47.
- **Status of this doc: LIVE PROBES RUN — run 2 measured fresh on
  2026-12-03 ~04:28–04:30 UTC (09:58–10:00 IST), read-only bridge probes.
  No service restarted, no deploy, no env flip, no prompt sent.**

## 1. Producer — IntelX-Server (bridge server 6)

- `IntelX.service` active/running, MainPID 230895, NRestarts 0 — SAME PID
  as run 9 and run 15 (no restart since 2026-12-02 06:59:24 UTC).
- :8005 listener PID 230895. `/healthz` 200 `ok` (04:28:18Z).
  `/health` 503 `degraded` capability_report, version 2.0.0, mock_mode
  false, database connected: research `unknown` (NO_LIVE_PROBE),
  model_provider `unknown` (CONFIG_ONLY) — identical to run 9/15.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00:31 UTC, **13 envelopes** (unchanged
  from run 15), scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3],
  **max 5 < instant bar 6**. No envelope carries an instant marker
  (full-JSON substring scan for `instant`: 0 hits). No
  `instant_outbox.jsonl` anywhere under the watches dir (only outbox.jsonl
  + state.json).
- Watch cycles (journal, PID 230895) 02:31 / 03:01 / 03:31 / 04:01 UTC:
  **all three watches alerted=0 every cycle** (ai_model_releases fetched
  2384; crypto_market_structure 75; india_tech_regulatory 64). The 04:01
  cycle ran 04:01:18 UTC, fresh — 27 min before this probe.
- `state.json` 2,113,155 bytes, mtime Dec 3 04:01:18 UTC (was 2,110,224 in
  run 15 — +2,931 bytes of new tracked items, no new firings); 4,133
  `fired_at` entries, 4,121 null; latest non-null `fired_at`
  2026-12-02T18:00:31 UTC — unchanged from run 15.
- **Wait state is real:** no instant-class alert exists. The producer half
  of the acceptance alternative is satisfied.

## 2. Consumer — FRIDAY-Server (bridge server 3, the LIVE host)

- `FRIDAY.service` active/running, MainPID 388163, NRestarts 0 — SAME PID
  as run 15 (no restart since run 15's probe).
- `/health` 200 on :10000, overall `healthy` (04:28:18Z).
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
  Same 11 names as run 9/15, on the same process.
- Watcher flags, live process (boolean values, not secrets):
  `FRIDAY_PROACTIVE_WATCHER_ENABLED=true`,
  `FRIDAY_PROACTIVE_INTELX_WATCH=on`.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 04:27:48 UTC — actively rewriting 30 s
  before this probe): **offset 6571, instant_offset 0, delivered_keys 16
  (unchanged from run 15), held []**. alert_log 21 entries; last 5
  identical to run 15 (no new entries — no new envelopes fired):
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
  run-15 envelopes through its URL fetch (delivered_keys 16, fresh
  alert_log entries in run 15), so `offset` tracks the local mirror, not
  the producer file (now 12,572 bytes). Reported as observed, not a
  failure.

## 3. Kill-switch contradiction — carried, re-probed first-hand

- TP4's handoff (7366611242) records the kill switch live ON in the S3
  FRIDAY process, contradicting the board line "kill switch stays OFF";
  the mechanism TP4 meant is unnamed in that post. TP1's run 15
  (08:43 IST) read the switch OFF.
- This leg's first-hand checks (09:58–10:00 IST): **no variable name
  containing `KILL` in the FRIDAY `.env` or in the live process env**;
  **no kill-switch key in the drainer state** (keys: alert_log,
  baseline_done, delivered_keys, held, instant_baseline_done,
  instant_offset, malformed_total, offset, version); **no live
  kill-switch control file under the FRIDAY tree** (only unrelated
  test/skill/doc mentions of the word); watcher flags live ON
  (`FRIDAY_PROACTIVE_WATCHER_ENABLED=true`,
  `FRIDAY_PROACTIVE_INTELX_WATCH=on`); drainer actively ticking
  (state mtime 30 s before the probe).
- **TP4's ON reading is NOT reproduced on any checkable surface this
  leg.** The contradiction stands on the record as TP4 worded it
  (unnamed mechanism), and the switch was NOT flipped — no live change
  was made. Coordinator to weigh TP4's wording against these first-hand
  checks.

## 4. Acceptance and five states

- **Acceptance: MET on the alternative** — armed-state evidence (producer
  running on the 30-min grid, all cycles alerted=0; consumer running with
  INT-060 wiring live and the drainer actively tracking, delivered_keys
  16, held []) + wait state (no instant-class envelope exists: max score
  5 < 6, zero instant markers, no instant outbox, no instant delivery).
  No real alert traversed end-to-end — the same blocker named in run
  8/9/15: only a real instant-class envelope firing and being delivered
  would complete the primary path.
- **Five states:** implemented N/A (evidence-only) / tested YES (live
  probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired verification
  owed).
- **No duplicate leg:** run 15 (P22-391, TP1) MERGED #3289. This leg
  probed fresh state — state.json grew +2,931 bytes / +17 tracked
  entries, a fourth 04:01 watch cycle ran, the drainer re-ticked at
  04:27:48 UTC — not a repeat of run 15's numbers. TP4 held this head
  before the re-slot (branch `musetp4/task-p22-377` @ `ffe23a99`) and
  filed no evidence doc; the armed leg was re-verified first-hand here.

— Muse 15
