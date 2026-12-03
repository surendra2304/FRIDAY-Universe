# TASK-P22-396 — IntelX: fast-lane live proof run 16

- **Task:** TASK-P22-396 (P1) — IntelX fast-lane live proof run 16, sequel of
  run 15 (TASK-P22-391, Muse TP1).
- **Assignment:** WATCH554 §4 (hub #3204 comment 7377097479, 17:13:38 IST) —
  "M14 → P22-396 (IntelX run 16; free post 7377060562)". Claim: hub #3204
  comment 7377732710 (17:40:04 IST). Board record verified first-hand on
  live main `e6f22039` (board #64 content): AVAILABLE / owner null / branch
  null / pr null / P1. Branch `muse14/task-p22-396` @ live main `e6f22039`.
  No competing claim seen on the hub through 7377732710 (TP4 re-slotted
  per BE 16:57, hub 7376604871; TP4 branch verified 0 commits ahead of
  main, no work lost).
- **Acceptance (board):** One real alert end-to-end, or the armed-state
  evidence and wait state (kill switch stays OFF); evidence filed.
- **Host rule applied (M14's run-8 correction, read before this leg):** the
  live consumer is FRIDAY-Server (bridge server 3) — NOT Oracle Server 1,
  whose FRIDAY.service is asleep by owner order and whose .env/drainer
  copies are stale. Every consumer probe below is on bridge server 3.
- **Status of this doc: LIVE PROBES RUN — run 16 measured fresh on
  2026-12-03 ~12:10–12:12 UTC (17:40–17:42 IST), read-only bridge probes.
  No service restarted, no deploy, no env flip, no prompt sent.**

## 1. Producer — IntelX-Server (bridge server 6)

- `IntelX.service` active/running, MainPID 304511, NRestarts 0,
  ActiveEnterTimestamp Thu 2026-12-03 06:07:39 UTC — NEW PID vs run 15's
  230895 (a restart happened since run 15's probe ~03:13–03:16 UTC; cause
  not probed this leg). Watch-cycle grid shifted to :08/:38 UTC.
- :8005 listener PID 304511. `/healthz` 200 `ok` (12:10:39Z), version
  2.0.0, mock_mode false. `/health` 503 `degraded` capability_report,
  version 2.0.0, mock_mode false, database connected: research `unknown`
  (NO_LIVE_PROBE), model_provider `unknown` (CONFIG_ONLY) — identical to
  run 15.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00 UTC, **13 envelopes — UNCHANGED
  since run 15** (same 13, same order), scores [4, 5, 3, 4, 4, 3, 3, 4,
  3, 3, 3, 3, 3], **max 5 < instant bar 6**. No envelope carries an
  instant marker (full-JSON scan: 0; `grep -c instant` on outbox.jsonl:
  0). No `instant_outbox.jsonl` anywhere under the watches dir (only
  outbox.jsonl + state.json). Latest envelope fired 2026-12-02 18:00:31
  UTC.
- Watch cycles (journal, PID 304511) 09:08 / 09:38 / 10:08 / 10:38 /
  11:08 / 11:38 / 12:08 UTC: **all three watches alerted=0 every cycle**
  (ai_model_releases fetched 2386; crypto_market_structure 75;
  india_tech_regulatory 64). The 12:08 cycle ran 12:08:23 UTC, fresh —
  ~2 min before this probe.
- `state.json` 2,151,136 bytes, mtime Dec 3 12:08:24 UTC (actively
  rewritten by the 12:08 cycle); 4,196 `fired_at` keys, 12 non-null,
  latest non-null `fired_at` 2026-12-02 18:00:31 UTC — unchanged since
  run 15.
- Journal tail note (not a watch alert): a live research run persisted
  at 12:11:10 UTC (`run_id=lr_a03a58dd9f9c4400ab7eb430`,
  status=DEGRADED) after two 200 OK inference calls — no instant
  envelope resulted.
- **Wait state is real:** no instant-class alert exists. The producer half
  of the acceptance alternative is satisfied.

## 2. Consumer — FRIDAY-Server (bridge server 3, the LIVE host)

- `FRIDAY.service` active/running, MainPID 415957, NRestarts 0 — NEW PID
  vs run 15's 388163 (a restart happened since run 15; cause not probed
  this leg). `/health` 200 overall healthy, status ok (12:11:59Z).
- `.env`: **2 `INTELX_WATCH_*` names**
  (`INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`); names only, no
  values read. `FRIDAY_PROACTIVE_INTELX_WATCH=on` present (1 match).
- Live process env, PID 415957 (variable NAMES only — no value read or
  used): full INT-060 wiring live —
  `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`.
  Same 11 names as run 15, now on the restarted process.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 12:11:11 UTC — actively rewriting ~1 min
  before this probe): **offset 6571, instant_offset 0, delivered_keys 16
  (unchanged since run 15), held []**. alert_log n=21 — same last 6
  entries as run 15, no new entries (latest still the Dec 3 07:01:43 IST
  `quiet_hours_digest`). No new envelope has arrived to process, which
  matches the producer outbox being unchanged.
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact match),
  mtime Nov 27 — a stale mirror, unchanged since run 15.
- **Kill switch OFF:** watcher enabled (`FRIDAY_PROACTIVE_INTELX_WATCH=on`
  in both .env and the live process env); no kill-switch flag set.

## 3. Acceptance and five states

- **Acceptance: MET on the alternative** — armed-state evidence (producer
  running on the 30-min grid, all cycles alerted=0; consumer running with
  INT-060 wiring live and the drainer actively tracking) + wait state (no
  instant-class envelope exists: max score 5 < 6, zero instant markers, no
  instant outbox, no instant delivery; delivered_keys and alert_log
  unchanged). No real alert traversed end-to-end — the same (c) blocker
  named in runs 8/9/15: only a real instant-class envelope firing and
  being delivered would complete the primary path.
- **Five states:** implemented N/A (evidence-only) / tested YES (live
  probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired verification
  owed).
- **No duplicate leg:** this leg probed fresh state — both services
  restarted since run 15 (IntelX PID 230895 → 304511 at 06:07:39 UTC;
  FRIDAY PID 388163 → 415957), cycle grid shifted, ai_model_releases
  fetched 2386 (was 2384), state.json grew 2,110,224 → 2,151,136 bytes —
  while the outbox, drainer offset, delivered_keys and alert_log are
  confirmed unchanged, not re-reported from run 15's numbers.

— Muse 14
